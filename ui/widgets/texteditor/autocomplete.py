from __future__ import annotations

import re
from typing import TYPE_CHECKING

from PySide6.QtCore import QTimer, QObject, QEvent, Slot, QStringListModel, QItemSelectionModel
from PySide6.QtGui import QKeyEvent, QTextCursor, Qt
from PySide6.QtWidgets import QCompleter

from model.language import Language
from model.settings import Settings
from ui.widgets.texteditor.lsp.manager import LspManager

if TYPE_CHECKING:
    from ui.widgets.texteditor.editor import TextEditor

VOID_HTML_TAGS = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source',
                  'track', 'wbr'}


# TBD (feature): add a QCompleter popup menu for general HTML tag, attribute, CSS property, and JS completions
# TBD (feature): auto complete Anki field conditions, ie. add closing tag if '#' or '^' used)

class AutoComplete(QCompleter):
    def __init__(self, editor: TextEditor):
        super().__init__(editor)
        self._editor = editor

        # setup standard UI completer framework
        self.setWidget(editor)
        self.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self._set_colours()

        # connect event for receiving completions
        LspManager.instance.completions_ready.connect(self._on_completions_ready)
        Settings.settings_changed_signal(editor).connect(self._set_colours)

    def eventFilter(self, obj: QObject, event: QKeyEvent) -> bool:
        """overriden to ensure that Return inserts current popup selection and not a newline"""
        if obj is self.popup() and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Enter, Qt.Key.Key_Return, Qt.Key.Key_Tab):
                index = self.popup().currentIndex()
                if index.isValid():
                    self._insert_completion(index.data())
                self.popup().hide()
                # stop Qt from forwarding Return to the editor
                return True
            elif event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Left, Qt.Key.Key_Right):
                self.popup().hide()
                return True
        return super().eventFilter(obj, event)

    def editor_key_event(self, event: QKeyEvent) -> bool:
        if Settings.instance.editor_autocomplete:
            if self._editor.data is not None and self.popup().isVisible():
                if event.key() in (Qt.Key.Key_Enter, Qt.Key.Key_Return, Qt.Key.Key_Tab, Qt.Key.Key_Escape,
                                   Qt.Key.Key_Backtab):
                    # pass the key event to the QCompleter popup
                    event.ignore()
                    # consume the event so a newline/tab isn't typed
                    return True
        return False

    def autocomplete(self, event: QKeyEvent) -> bool:
        if Settings.instance.editor_autocomplete:
            # trigger an autocomplete evaluation when key tokens are struck
            if self._editor.data is not None:
                char = event.text()
                if self._editor.data.language == Language.HTML and char == '>':
                    # > closes a tab, hence no suggestion should remain visible
                    if self.popup().isVisible():
                        self.popup().hide()
                    self._auto_close_html_tag()
                    return True
                else:
                    trigger = char if char in self._editor.data.language.triggers else None
                    if char.isalnum() or trigger is not None:
                        QTimer.singleShot(50, lambda t=trigger: self._request_lsp_completions(t))
                        return True
        return False

    @Slot(list)
    def _on_completions_ready(self, filename: str, labels: list[str]) -> None:
        if not labels:
            self.popup().hide()
            return

        # check lables are for this buffer
        if self._editor.data is None or LspManager.lsp_name(self._editor.data) != filename:
            self.popup().hide()
            return

        # update dropdown list elements dynamically
        self.setModel(QStringListModel(labels, self))

        # tell QCompleter what prefix to filter by
        self.setCompletionPrefix(self._get_current_word_prefix())

        # hide the popup if no items match the typed letters
        if self.completionCount() == 0:
            self.popup().hide()
            return

        # ensure this completer is bound to the editor before showing its popup
        if self.widget() is not self._editor:
            self.setWidget(self._editor)

        # highlight the first matching item and position the popup
        self.popup().setCurrentIndex(self.completionModel().index(0, 0))
        cr = self._editor.cursorRect()
        cr.setWidth(self.popup().sizeHintForColumn(0) + self.popup().verticalScrollBar().sizeHint().width() + 20)
        self.complete(cr)

        # force selection of row 0
        first_index = self.completionModel().index(0, 0)
        if first_index.isValid():
            self.popup().setCurrentIndex(first_index)
            self.popup().selectionModel().select(first_index, QItemSelectionModel.SelectionFlag.ClearAndSelect)

    def _insert_completion(self, completion: str) -> None:
        tc = self._editor.textCursor()
        tc.beginEditBlock()
        tc.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.KeepAnchor, len(self.completionPrefix()))
        tc.removeSelectedText()

        # if completing an HTML closing tag like "/div", append ">" unless already present
        if self._editor.data is not None and self._editor.data.language == Language.HTML and completion.startswith('/'):
            if not completion.endswith('>'):
                # check the character immediately after the cursor so we don't produce </div>>
                if self._editor.document().characterAt(tc.position()) != '>':
                    completion = f'{completion}>'

        tc.insertText(completion)
        tc.endEditBlock()
        self._editor.setTextCursor(tc)

    def _get_current_word_prefix(self) -> str:
        """Extracts the partial identifier immediately to the left of the cursor."""
        tc = self._editor.textCursor()
        block_text = tc.block().text()[:tc.positionInBlock()]

        # walk backwards through valid identifier characters only (stops at '.')
        i = len(block_text)
        while i > 0 and (block_text[i - 1].isalnum() or block_text[i - 1] in ('_', '-')):
            i -= 1

        # in HTML, if the character right before the word is '/' preceded by '<' (e.g. '</' or '</di'),
        # include the leading '/' in the prefix so it matches LSP items like '/div' and replaces '/' cleanly.
        if self._editor.data is not None and self._editor.data.language == Language.HTML:
            if i >= 2 and block_text[i - 1] == '/' and block_text[i - 2] == '<':
                i -= 1

        return block_text[i:]

    def _auto_close_html_tag(self) -> None:
        cursor = self._editor.textCursor()
        block_text = cursor.block().text()
        pos_in_block = cursor.positionInBlock()
        text_before_cursor = block_text[:pos_in_block]

        # match an opening tag at the end of text_before_cursor, e.g. <div class='box'>
        # ignores closing tags (</div>), comments (<!--), doctypes (<!DOCTYPE), and self-closing (<br/>)
        match = re.search(r'<([a-zA-Z][a-zA-Z0-9:-]*)(?:\s[^<>]*?)?>$', text_before_cursor)
        if not match:
            return

        # skip self-closing tags like <div />
        if text_before_cursor.endswith('/>'):
            return

        tag_name = match.group(1)
        if tag_name.lower() in VOID_HTML_TAGS:
            return

        # insert closing tag and move cursor back between the tags: <div>|</div>
        closing_tag = f'</{tag_name}>'
        cursor.beginEditBlock()
        cursor.insertText(closing_tag)
        cursor.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.MoveAnchor, len(closing_tag))
        cursor.endEditBlock()
        self._editor.setTextCursor(cursor)

    def _request_lsp_completions(self, trigger: str = None) -> None:
        if trigger is not None:
            # prevent stale items being shown
            self.popup().hide()
        if self._editor.data is not None:
            tc = self._editor.textCursor()
            filename = LspManager.lsp_name(self._editor.data)
            LspManager.instance.request_completions(filename, self._editor.data.language, tc.blockNumber(),
                                                    tc.positionInBlock(), trigger)

    def _set_colours(self) -> None:
        self.popup().setStyleSheet(f"""
            QListView {{
                background-color: {Settings.instance.autocomplete_background.name()};
                color: {Settings.instance.autocomplete_foreground.name()};
            }}
        """)
