from PySide6.QtGui import QTextCursor, Qt, QKeyEvent
from PySide6.QtWidgets import QPlainTextEdit

from model.settings import Settings

"""auto closes brackets"""


class AutoClose:
    def __init__(self, editor: QPlainTextEdit):
        self._editor = editor
        self._auto_brackets = {'{': '}', '(': ')', '[': ']', '"': '"', "'": "'"}

    def editor_key_event(self, event: QKeyEvent) -> bool:
        if Settings.instance.editor_autoclose:
            if event.text() in self._auto_brackets:
                return self._autoclose(event.text())
            elif event.text() in self._auto_brackets.values() and not self._editor.textCursor().hasSelection():
                # handle skipping past an automatically generated closing character if typed manually
                return self._skip(event.text())
            elif event.key() == Qt.Key.Key_Backspace and not self._editor.textCursor().hasSelection():
                # handle backspacing a bracket pair cleanly
                return self._backspace()

        return False

    def _autoclose(self, text: str) -> bool:
        cursor = self._editor.textCursor()
        closing_char = self._auto_brackets[text]

        # if the user selected text, wrap the selected text with brackets
        if cursor.hasSelection():
            start = cursor.selectionStart()
            end = cursor.selectionEnd()

            cursor.beginEditBlock()
            cursor.setPosition(end)
            cursor.insertText(closing_char)
            cursor.setPosition(start)
            cursor.insertText(text)
            cursor.endEditBlock()

            # restore cursor selection wrapper
            cursor.setPosition(start + 1)
            cursor.setPosition(end + 1, QTextCursor.MoveMode.KeepAnchor)
            self._editor.setTextCursor(cursor)
        else:
            # insert both standard opening and closing tags, then step backward
            cursor.insertText(text + closing_char)
            cursor.movePosition(QTextCursor.MoveOperation.Left)
            self._editor.setTextCursor(cursor)
        return True

    def _skip(self, text: str) -> bool:
        cursor = self._editor.textCursor()
        # check if the character right in front of the cursor matches what we typed
        cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
        if cursor.selectedText() == text:
            # step past it instead of duplicating it
            cursor.clearSelection()
            self._editor.setTextCursor(cursor)
            return True

        # reset selection anchor state if it didn't match
        cursor.setPosition(cursor.position() - 1)
        return False

    def _backspace(self) -> bool:
        cursor = self._editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.KeepAnchor)
        left_char = cursor.selectedText()
        cursor.setPosition(cursor.position() + 1)  # step back right

        if left_char in self._auto_brackets:
            cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
            right_char = cursor.selectedText()
            cursor.setPosition(cursor.position() - 1)  # step back left

            # if the character to the left and right match a pair, wipe out both
            if right_char == self._auto_brackets[left_char]:
                cursor.beginEditBlock()
                cursor.movePosition(QTextCursor.MoveOperation.Left)
                cursor.deleteChar()  # removes opening character
                cursor.deleteChar()  # removes closing character
                cursor.endEditBlock()
                self._editor.setTextCursor(cursor)
                return True

        return False
