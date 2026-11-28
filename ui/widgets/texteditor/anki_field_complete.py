from __future__ import annotations

import re
from enum import Enum
from typing import TYPE_CHECKING, cast

from PyQt6.QtCore import QModelIndex
from PySide6.QtCore import Qt, QObject, QEvent, QItemSelectionModel, QSize
from PySide6.QtGui import QTextCursor, QKeyEvent, QStandardItemModel, QStandardItem, QPainter, QPalette
from PySide6.QtWidgets import QCompleter, QStyledItemDelegate, QWidget, QStyleOptionViewItem, QStyle

from model.parameter import Parameter
from model.settings import Settings
from model.side import CardTemplateSide

if TYPE_CHECKING:
    from ui.widgets.texteditor.editor import TextEditor

ANKI_SPECIAL_FIELDS = ['Card', 'CardFlag', 'Deck', 'FrontSide', 'Subdeck', 'Tags', 'Type']
ANKI_SPECIAL_PREFIXES = ('hint', 'type', 'cloze', 'text', 'furigana')
# TBD (feature): remove '/' and implement auto-close of field condition (ie. add {{/name}} automatically)
ANKI_FIELD_CONDITION = {'#': 'not empty', '^': 'empty', '/': 'end'}
ROLE_SEPARATOR = Qt.ItemDataRole.UserRole + 10
ROLE_PARAMETER = ROLE_SEPARATOR + 1
ROLE_SPECIAL_FIELD = ROLE_PARAMETER + 1
ROLE_SPECIAL_PREFIX = ROLE_SPECIAL_FIELD + 1
ROLE_FIELD_CONDITION = ROLE_SPECIAL_PREFIX + 1


class CompletionMode(Enum):
    NONE = ['', ''],
    PARAMETER = 'parameter',
    PARAMETER_MAPPING = 'mapping',
    ANKI_FIELD = ['{{', '}}']

    def __init__(self, markers: str | list[str]):
        self._markers = markers

    def start_marker(self) -> str:
        if isinstance(self._markers, str):
            return getattr(Settings.instance, self._markers + '_start_marker')
        else:
            return self._markers[0]

    def end_marker(self) -> str:
        if isinstance(self._markers, str):
            return getattr(Settings.instance, self._markers + '_end_marker')
        else:
            return self._markers[1]


class AnkiFieldCompleterDelegate(QStyledItemDelegate):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

    def sizeHint(self, option: QStyleOptionViewItem, index: QModelIndex) -> QSize:
        if index.data(ROLE_SEPARATOR):
            return QSize(option.rect.width(), 9)  # compact 9px divider height
        size = super().sizeHint(option, index)
        if index.data(ROLE_PARAMETER):
            prefix_w = option.fontMetrics.horizontalAdvance('$')
            size.setWidth(size.width() + prefix_w)
        return size

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        painter.setBackground(Settings.instance.autocomplete_background)

        if index.data(ROLE_SEPARATOR):
            painter.save()
            painter.setPen(Settings.instance.autocomplete_foreground)
            y = option.rect.center().y()
            painter.drawLine(option.rect.left() + 6, y, option.rect.right() - 6, y)
            painter.restore()
        elif index.data(ROLE_PARAMETER):
            opt = QStyleOptionViewItem(option)
            self.initStyleOption(opt, index)
            self._paint(painter, opt, '$', opt.text)
        elif index.data(ROLE_SPECIAL_FIELD):
            opt = QStyleOptionViewItem(option)
            self.initStyleOption(opt, index)
            opt.palette.setColor(QPalette.ColorRole.Text, Settings.instance.autocomplete_alt_foreground)
            super().paint(painter, opt, index)
        elif index.data(ROLE_SPECIAL_PREFIX):
            opt = QStyleOptionViewItem(option)
            self.initStyleOption(opt, index)
            opt.palette.setColor(QPalette.ColorRole.Text, Settings.instance.autocomplete_alt_foreground)
            super().paint(painter, opt, index)
        elif index.data(ROLE_FIELD_CONDITION):
            opt = QStyleOptionViewItem(option)
            self.initStyleOption(opt, index)
            text = opt.text
            self._paint(painter, opt, text, ' ' + ANKI_FIELD_CONDITION[text])
        else:
            super().paint(painter, option, index)

    @staticmethod
    def _paint(painter: QPainter, opt: QStyleOptionViewItem, s1: str, s2: str) -> None:
        opt.text = ''  # let the style paint the selection/hover background only

        style = opt.widget.style() if opt.widget else None
        if style:
            style.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, opt.widget)

        painter.save()
        text_rect = opt.rect.adjusted(6, 0, -6, 0)

        # draw subtle condition char
        painter.setPen(Settings.instance.autocomplete_foreground)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, s1)

        # draw the actual field name right after the prefix
        prefix_w = opt.fontMetrics.horizontalAdvance(s1)
        name_rect = text_rect.adjusted(prefix_w, 0, 0, 0)
        is_selected = bool(opt.state & QStyle.StateFlag.State_Selected)
        painter.setPen(opt.palette.highlightedText().color() if is_selected else opt.palette.text().color())
        painter.drawText(name_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, s2)

        painter.restore()


class AnkiFieldComplete(QCompleter):
    def __init__(self, editor: TextEditor):
        super().__init__(editor)
        self._editor = editor
        self._completion_mode = CompletionMode.NONE
        self.popup().setItemDelegate(AnkiFieldCompleterDelegate(parent=self.popup()))

        # setup standard UI completer framework
        self.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self._set_colours()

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
        if Settings.instance.anki_field_complete:
            if self._editor.data is not None and isinstance(self._editor.data, CardTemplateSide):
                if self.popup().isVisible():
                    # TBD (feature): reshow the popup with new list if Enter or Return just selected a special field
                    #  prefix or field condition
                    if event.key() in (Qt.Key.Key_Enter, Qt.Key.Key_Return, Qt.Key.Key_Tab, Qt.Key.Key_Escape,
                                       Qt.Key.Key_Backtab, Qt.Key.Key_Left, Qt.Key.Key_Right):
                        # pass the key event to the QCompleter popup
                        event.ignore()
                        # consume the event so a newline/tab isn't typed
                        return True
        return False

    def autocomplete(self, event: QKeyEvent) -> bool:
        """Evaluates {{...}} context and opens the popup if inside a field or parameter definiton.
        Returns True if popup context is active (so LSP completer should not run)."""
        if Settings.instance.anki_field_complete:
            if self._editor.data is not None and isinstance(self._editor.data, CardTemplateSide):
                # nb. CardTemplateSide content is always HTML, so no need to check language
                if self._is_triggered():
                    self._on_completions_ready()
                    return True
                else:
                    char = event.text()
                    for m in (CompletionMode.PARAMETER, CompletionMode.PARAMETER_MAPPING, CompletionMode.ANKI_FIELD):
                        if m.end_marker().startswith(char) and self.popup().isVisible():
                            self.popup().hide()
                            return True
        return False

    def _is_triggered(self) -> bool:
        """Return ANKI_FIELD if the cursor is inside an unclosed {{...}} block (with optional closing }} after the
        cursor) and any prefix before ':' if one of the valid Anki special field types.
        Return PARAMETER if the cursor is inside of parameter start and (optional) end markers (or mapping markers)
        """
        self._completion_mode = CompletionMode.NONE
        tc = self._editor.textCursor()
        before_cursor = tc.block().text()[: tc.positionInBlock()]

        # check start and end markers for parameters and parameter mappings
        param_pos = -1
        param_text_start = -1
        for mode in (CompletionMode.PARAMETER, CompletionMode.PARAMETER_MAPPING):
            start_esc = re.escape(mode.start_marker())
            end_esc = re.escape(mode.end_marker())
            # match the last param start marker not followed by end marker (or another start marker)
            param_pattern = rf'{start_esc}(?:(?!{start_esc}|{end_esc}).)*$'
            param_match = re.search(param_pattern, before_cursor)
            if param_match and param_match.start() > param_pos:
                self._completion_mode = mode
                param_pos = param_match.start()
                param_text_start = param_pos + len(Settings.instance.parameter_start_marker)

        # check standard Anki field markers
        anki_pos = -1
        # match the last '{{' on the current line that has no '}' or '{' after it
        anki_match = re.search(r"\{\{([^{}]*)$", before_cursor)
        if anki_match:
            # ignore if this '{{' is actually part of an active param marker (e.g. '${{', '@{{', 'var{{')
            overlaps = param_pos != -1 and param_pos <= anki_pos < param_text_start
            if not overlaps:
                inside = anki_match.group(1)

                # if a colon is present (e.g. {{cloze:Text}} or {{hint:cloze:Text}}),
                # ensure all filter segments before the field name are valid special types
                if ':' in inside:
                    *filters, _field_prefix = inside.split(':')
                    if all(f.strip() in ANKI_SPECIAL_PREFIXES for f in filters):
                        self._completion_mode = CompletionMode.ANKI_FIELD
                else:
                    self._completion_mode = CompletionMode.ANKI_FIELD

        return self._completion_mode != CompletionMode.NONE

    def _on_completions_ready(self) -> None:
        # update dropdown list elements dynamically
        self.setModel(self._build_popup_model())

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
        cr.setWidth(self.popup().sizeHintForColumn(0) + self.popup().verticalScrollBar().sizeHint().width() + 16)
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

        # if the completion is not a special field prefix or condition step past closing marker, adding it if required
        added = 0
        if not completion.endswith(':') and completion not in ANKI_FIELD_CONDITION.keys():
            end_marker = self._completion_mode.end_marker()
            for i in range(0, len(end_marker)):
                added += 1
                if self._editor.document().characterAt(tc.position() + i) != end_marker[i]:
                    completion = completion + end_marker[i]

        tc.insertText(completion)
        if added > 0:
            tc.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.MoveAnchor, added)
        tc.endEditBlock()
        self._editor.setTextCursor(tc)

    def _get_current_word_prefix(self) -> str:
        """Extracts the partial identifier immediately to the left of the cursor."""
        tc = self._editor.textCursor()
        block_text = tc.block().text()[:tc.positionInBlock()]

        # walk backwards through valid identifier characters only (stops at '{' or ':')
        i = len(block_text)
        while i > 0 and block_text[i - 1] not in ['{', ':']:
            i -= 1

        if self._completion_mode == CompletionMode.ANKI_FIELD:
            # ignore any field condition char
            for condition in ANKI_FIELD_CONDITION.keys():
                if block_text[i:].startswith(condition):
                    i += 1
                    break

        return block_text[i:]

    def _build_popup_model(self) -> QStandardItemModel:
        model = QStandardItemModel()
        side = cast(CardTemplateSide, self._editor.data)

        if self._completion_mode in (CompletionMode.PARAMETER, CompletionMode.PARAMETER_MAPPING):
            if len(side.template.parameters):
                names = []

                def _add_param_names(p: Parameter) -> None:
                    if p.name not in names:
                        names.append(p.name)
                    for child in p.children:
                        _add_param_names(child)

                for param in side.template.parameters:
                    _add_param_names(param)

                for name in sorted(names):
                    item = QStandardItem(name)
                    item.setData(True, ROLE_PARAMETER)
                    model.appendRow(item)
        else:
            if len(side.template.model.fields):
                for name in sorted(side.template.model.fields):
                    model.appendRow(QStandardItem(name))

            # special field prefixes and field conditions cannot exist after a field condition
            # (and special fields make no sense after a field condition)
            tc = self._editor.textCursor()
            if self._editor.document().characterAt(tc.position() - 1) not in ANKI_FIELD_CONDITION.keys():
                self._addseparator(model)
                for name in sorted(ANKI_SPECIAL_FIELDS):
                    item = QStandardItem(name)
                    item.setData(True, ROLE_SPECIAL_FIELD)
                    model.appendRow(item)

                self._addseparator(model)
                for prefix in sorted(ANKI_SPECIAL_PREFIXES):
                    item = QStandardItem(prefix + ':')
                    item.setData(True, ROLE_SPECIAL_PREFIX)
                    model.appendRow(item)

                self._addseparator(model)
                for condition in ANKI_FIELD_CONDITION.keys():
                    item = QStandardItem(condition)
                    item.setData(True, ROLE_FIELD_CONDITION)
                    model.appendRow(item)

        return model

    @staticmethod
    def _addseparator(model: QStandardItemModel) -> None:
        sep = QStandardItem()
        sep.setFlags(Qt.ItemFlag.NoItemFlags)  # cannot be clicked or selected with arrow keys
        sep.setData(True, ROLE_SEPARATOR)
        model.appendRow(sep)

    def _set_colours(self) -> None:
        self.popup().setStyleSheet(f"""
            QListView {{
                background-color: {Settings.instance.autocomplete_background.name()};
                color: {Settings.instance.autocomplete_foreground.name()};
            }}
        """)
