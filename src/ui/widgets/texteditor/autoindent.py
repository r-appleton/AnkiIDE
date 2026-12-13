from __future__ import annotations

import re
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent, QTextCursor

from model.language import Language
from model.settings import Settings

if TYPE_CHECKING:
    from ui.widgets.texteditor.editor import TextEditor


class AutoIndent:
    def __init__(self, editor: TextEditor):
        self._editor = editor
        self._auto_brackets = {'{': '}', '(': ')', '[': ']'}

    def editor_key_event(self, event: QKeyEvent) -> bool:
        if Settings.instance.editor_autoindent and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            return self._autoindent()
        return False

    def _autoindent(self) -> bool:
        editor_tab_indent = ' ' * Settings.instance.editor_tab_indent

        # capture the current block's layout state before moving down
        cursor = self._editor.textCursor()
        current_line = cursor.block().text()
        col = cursor.positionInBlock()

        if self._editor.data is not None and self._editor.data.language == Language.HTML:
            # check if cursor sits directly between >< (e.g., <div>|</div>)
            if 0 < col < len(current_line) and current_line[col - 1] == '>' and current_line[col] == '<':
                indent = re.match(r'^\s*', current_line).group(0)
                cursor.beginEditBlock()
                cursor.insertText(f'\n{indent}    \n{indent}')
                cursor.movePosition(QTextCursor.MoveOperation.Up)
                cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
                cursor.endEditBlock()
                self._editor.setTextCursor(cursor)
                return True

        # extract whatever indentation (spaces/tabs) exists on the current line
        leading_whitespace = ''
        for char in current_line:
            if char.isspace():
                leading_whitespace += char
            else:
                break

        # check if the cursor is splitting an open brace block (e.g., `{` followed by `}`)
        is_between_braces = False
        if 0 < col <= len(current_line):
            char_before = current_line[col - 1]
            # if there are characters ahead on the line, grab the next index
            char_after = current_line[col] if col < len(current_line) else ''
            for left_bracket, right_bracket in self._auto_brackets.items():
                if char_before == left_bracket and char_after == right_bracket:
                    is_between_braces = True
                    break

        if is_between_braces:
            # standard IDE clean format: add a new indented line, then place closing bracket on its own line below
            indent_step = editor_tab_indent
            cursor.beginEditBlock()
            cursor.insertText('\n' + leading_whitespace + indent_step)

            # Mark current track coordinates so we can loop the focus back up later
            return_position = cursor.position()

            cursor.insertText('\n' + leading_whitespace)
            cursor.setPosition(return_position)
            cursor.endEditBlock()
            self._editor.setTextCursor(cursor)
            return True
        else:
            # if it's a normal line or has a simple opening brace, hit enter and copy forward the existing indents
            line_ends_with_bracket = False
            for left_bracket, right_bracket in self._auto_brackets.items():
                if current_line.strip().endswith(right_bracket):
                    line_ends_with_bracket = True
                    break

            indent_step = editor_tab_indent if line_ends_with_bracket else ''
            cursor.insertText('\n' + leading_whitespace + indent_step)
            self._editor.setTextCursor(cursor)
            return True
