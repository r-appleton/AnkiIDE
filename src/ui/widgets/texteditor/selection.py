from PySide6.QtGui import QTextCursor, QTextCharFormat
from PySide6.QtWidgets import QTextEdit, QPlainTextEdit

from ui.widgets.multi_editor_tab.highlight_role import HighlightRole


class EditorSelection:
    def __init__(self, editor: QPlainTextEdit, start: int, end: int):
        self._editor = editor
        self._cursor = self._editor.textCursor()
        self._cursor.setPosition(start, QTextCursor.MoveMode.MoveAnchor)
        self._cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)

    @property
    def start(self) -> int:
        return self._cursor.anchor()

    @property
    def end(self) -> int:
        return self._cursor.position()

    def highlight(self, role: HighlightRole) -> None:
        fmt = QTextCharFormat()
        fmt.setBackground(role.background)
        fmt.setForeground(role.foreground)

        selection = QTextEdit.ExtraSelection()
        selection.cursor = self._cursor
        selection.format = fmt

        extra_selections = self._editor.extraSelections()
        extra_selections.append(selection)
        self._editor.setExtraSelections(extra_selections)

    def remove_selected_text(self) -> None:
        self._cursor.removeSelectedText()
        self._editor.setTextCursor(self._cursor)

    def replace_selected_text(self, text: str) -> None:
        self._cursor.removeSelectedText()
        self._cursor.insertText(text)
        self._editor.setTextCursor(self._cursor)
