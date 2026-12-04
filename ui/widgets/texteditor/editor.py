from PySide6.QtCore import QSignalBlocker, Signal
from PySide6.QtGui import QResizeEvent, QKeyEvent
from PySide6.QtWidgets import QPlainTextEdit, QFrame, QWidget

from model.datamodel import Datamodel
from model.language import Language
from model.settings import Settings
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.multi_editor_tab.highlight_role import HighlightRole
from ui.widgets.texteditor.autoclose import AutoClose
from ui.widgets.texteditor.autoindent import AutoIndent
from ui.widgets.texteditor.anki_field_complete import AnkiFieldComplete
from ui.widgets.texteditor.hover_tooltips import HoverTooltips
from ui.widgets.texteditor.line_highlighter import LineHighlighter
from ui.widgets.texteditor.line_numbers import LineNumbers
from ui.widgets.texteditor.autocomplete import AutoComplete
from ui.widgets.texteditor.lsp.manager import LspManager
from ui.model.mode import ViewMode
from ui.widgets.texteditor.selection import EditorSelection
from ui.functions import monospaced_font
from ui.widgets.texteditor.syntax import SyntaxHighlighter


class TextEditor(Editor, QPlainTextEdit):
    mode_changed = Signal()
    # data_item_changed is required for action state management, line numbering and syntax highlighting
    data_item_changed = Signal(Editor)

    def __init__(self, mode: ViewMode, parent: QWidget | None = None):
        Editor.__init__(self, mode)
        QPlainTextEdit.__init__(self, parent)
        self.setFont(monospaced_font())
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setReadOnly(mode == ViewMode.DIFFS)
        self._mode = mode
        self._data = None
        self._datastore = Datamodel.instance.datastore(None)
        self._editing = False
        self._auto_indent = AutoIndent(self)
        self._auto_close = AutoClose(self)
        self._auto_complete = AutoComplete(self)
        self._anki_complete = AnkiFieldComplete(self)
        self._hover_tooltips = HoverTooltips(self)
        self._line_numbering = LineNumbers(self)
        self._line_highlighter = LineHighlighter(self)
        self._syntax = SyntaxHighlighter(self)
        self._set_colours()

        # avoid showing hover tooltips on top of an active autocomplete popup
        self._hover_tooltips.hover_tooltip_requested.connect(lambda b: self._auto_complete.popup().hide())
        self.textChanged.connect(self._text_changed)
        Settings.settings_changed_signal(self).connect(self._set_colours)
        Settings.settings_changed_signal(self).connect(self._register_with_lsp)

    def highlight(self, text: str, role: HighlightRole = HighlightRole.TEXT) -> None:
        if text != '':
            selection = self.select_text(text)
            while selection is not None:
                selection.highlight(role)
                selection = self.select_text(text, selection.end)

    def clear_highlights(self) -> None:
        if self.extraSelections():
            self.setExtraSelections([])
            # emit cursor position changed to keep current line highlighted
            self.cursorPositionChanged.emit()

    def select(self, start: int, end: int) -> EditorSelection:
        return EditorSelection(self, start, end)

    def select_text(self, text: str, start: int = 0) -> EditorSelection | None:
        if text != '':
            start = self.toPlainText().find(text, start)
            if start != -1:
                return self.select(start, start + len(text))
        return None

    def keyPressEvent(self, event: QKeyEvent) -> None:
        popup = self._auto_complete.popup()

        if self._auto_close.editor_key_event(event):
            if popup and popup.isVisible():
                popup.hide()
            # nb. if it was a { that was typed we may now need to do anki field completion
            self._anki_complete.autocomplete(event)
            return

        if self._auto_indent.editor_key_event(event):
            return

        if self._anki_complete.editor_key_event(event):
            return

        if self._auto_complete.editor_key_event(event):
            return

        # let all standard typing keys fall back to standard processing rules
        super().keyPressEvent(event)

        # trigger an autocomplete evaluation when key tokens are struck
        if self._anki_complete.autocomplete(event):
            return
        self._auto_complete.autocomplete(event)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        # keeps the line number side numbering gutter pinned structurally to the left margin wall
        self._line_numbering.resize_to_editor()

    def _mode_set(self) -> None:
        self.setReadOnly(self._mode == ViewMode.DIFFS)
        with QSignalBlocker(self):
            self._refresh()

        # this is to force a recalculation of space for line numbers
        self.blockCountChanged.emit(self.blockCount())

    def _data_set(self) -> None:
        with QSignalBlocker(self):
            self._refresh()

        if self._data is not None:
            # auto complete, line numbering, hover tooltips use lsp, so ensure file is registered in the lsp manager
            self._register_with_lsp()

        # this is to force a recalculation of space for line numbers
        self.blockCountChanged.emit(self.blockCount())

    def _data_edited(self) -> None:
        # the displayed data was changed outside of the editor, eg. by undoing all changes
        if not self._editing:
            with QSignalBlocker(self):
                self._refresh()

    def _refresh(self) -> None:
        if self._data is None:
            self.clear()
            self.setEnabled(False)
        else:
            self.setPlainText(self._mode.editor_content(self._data))
            self.setEnabled(self._mode.editor_enabled(self._data))

    def _text_changed(self) -> None:
        if self._data is not None:
            if not self.isReadOnly():
                self._editing = True
                with self._datastore.collector as collector:
                    if self._data.replace_all(self.toPlainText()):
                        collector.was_edited(self._data)
                self._editing = False
                self._update_lsp_buffer()

    def _register_with_lsp(self) -> None:
        # ignore if lsp not needed
        if LspManager.is_lsp_required() and self._data:
            filename = LspManager.lsp_name(self._data)
            if not LspManager.instance.is_registered(filename):
                # register this buffer into the background server's global scope mapping
                LspManager.instance.register_buffer(filename, self._data.language, self.toPlainText())
            elif self._data.language == Language.JAVASCRIPT:
                # this is done to force a rebuild of the dummy global symbol file
                LspManager.instance.update_buffer(filename, self._data.language, self.toPlainText())

    def _update_lsp_buffer(self) -> None:
        if self._data is not None:
            filename = LspManager.lsp_name(self._data)
            LspManager.instance.update_buffer(filename, self._data.language, self.toPlainText())

    def _set_colours(self) -> None:
        if not Settings.instance.editor_syntax_highlighting:
            self._syntax.style = None
            self.setStyleSheet(f"""
                QPlainTextEdit {{
                    color: {Settings.instance.editor_foreground.name()};
                    background-color: {Settings.instance.editor_background.name()};
                    selection-background-color: {Settings.instance.text_selection_background.name()};
                    selection-color: {Settings.instance.text_selection_foreground.name()};
                }}
            """)
        else:
            self.setStyleSheet('')
            self._syntax.style = Settings.instance.editor_syntax_highlight_style
        self._syntax.rehighlight()
