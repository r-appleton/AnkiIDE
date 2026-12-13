from PySide6.QtGui import QTextFormat, QTextCharFormat
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit

from model.settings import Settings
from ui.widgets.multi_editor_tab.highlight_role import HighlightRole

"""Applies a highlight background color behind only the active cursor line."""


class LineHighlighter:
    def __init__(self, editor: QPlainTextEdit):
        self._editor = editor
        self._highlight_current_line()

        self._editor.cursorPositionChanged.connect(self._highlight_current_line)
        # ... in case line numbering setting was toggled
        Settings.settings_changed_signal(self._editor).connect(self._highlight_current_line)

    def _highlight_current_line(self):
        if not self._editor.isReadOnly() and Settings.instance.editor_line_highlights:
            extra_selections = self._editor.extraSelections()

            # remove existing line highlight (only line highlights have full line width property set)
            # nb. the id of the selection does not match that appended to the collection
            for selection in extra_selections:
                if selection.format.property(QTextFormat.Property.FullWidthSelection):
                    extra_selections.remove(selection)

            # create new line highlight
            fmt = QTextCharFormat()
            fmt.setBackground(HighlightRole.LINE.background)
            fmt.setForeground(HighlightRole.LINE.foreground)
            fmt.setProperty(QTextFormat.Property.FullWidthSelection, True)

            selection = QTextEdit.ExtraSelection()
            selection.format = fmt
            selection.cursor = self._editor.textCursor()
            selection.cursor.clearSelection()

            extra_selections.append(selection)
            self._editor.setExtraSelections(extra_selections)
