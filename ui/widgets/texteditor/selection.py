from enum import Enum

from PySide6.QtGui import QTextCursor, QTextCharFormat, QColor
from PySide6.QtWidgets import QTextEdit, QPlainTextEdit

from model.settings import Settings


class HighlightRole(Enum):
    FILTER = 'filter'
    INCLUDE = 'include'
    TEXT = 'text'
    LINE = 'line'

    def __init__(self, name):
        self._name = name

    @property
    def background(self) -> QColor:
        return getattr(Settings.instance, self._name + '_selection_background')

    @property
    def foreground(self) -> QColor:
        return getattr(Settings.instance, self._name + '_selection_foreground')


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
