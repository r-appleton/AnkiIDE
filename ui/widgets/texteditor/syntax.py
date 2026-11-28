from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont
from pygments.lexers import get_lexer_by_name
from pygments.styles import get_style_by_name
from pygments.util import ClassNotFound

from model.language import Language
from model.settings import Settings
from model.text import EditableText
from ui.widgets.multi_editor_tab.editor import Editor

if TYPE_CHECKING:
    from ui.widgets.texteditor.editor import TextEditor


class SyntaxHighlighter(QSyntaxHighlighter):
    def __init__(self, editor: TextEditor):
        super().__init__(editor.document())
        self._editor = editor
        self._style = Settings.instance.editor_syntax_highlight_style
        self._pygments_style = get_style_by_name(self._style)
        self._language = None
        self._lexer = None
        self._format_cache = {}
        self._set_lexer()
        self._editor.data_item_changed.connect(self._data_item_changed)

    @property
    def style(self) -> str:
        return self._style

    @style.setter
    def style(self, name: str | None) -> None:
        self._style = name
        if name is not None:
            self._pygments_style = get_style_by_name(name)

    def highlightBlock(self, text: str) -> None:
        """Overrides Qt's hook to dynamically parse and color blocks of code."""
        if not Settings.instance.editor_syntax_highlighting or not text:
            return

        # pygments analyzes text holistically. We run the lexer over the current string layout block.
        # enforcing a trailing newline ensures token states match multiline expectations properly.
        tokens = self._lexer.get_tokens_unprocessed(text + '\n')

        for start_index, token_type, token_value in tokens:
            # guard against edge-case tokens that might map outside the structural length of the current line block
            token_length = len(token_value)
            if start_index >= len(text):
                continue

            # truncate length formatting if it breaches the raw block boundaries
            if start_index + token_length > len(text):
                token_length = len(text) - start_index

            fmt = self._get_format(token_type)
            self.setFormat(start_index, token_length, fmt)

    def _data_item_changed(self, editor: Editor) -> None:
        if self._editor == editor:
            self._set_lexer()

    def _get_format(self, token_type) -> QTextCharFormat:
        """Converts a Pygments token type into a native PySide6 QTextCharFormat."""
        if token_type in self._format_cache:
            return self._format_cache[token_type]

        fmt = QTextCharFormat()

        # crawl up the token inheritance chain to find stylistic matches inside the Pygments theme
        style_details = None
        while token_type and not style_details:
            style_details = self._pygments_style.style_for_token(token_type)
            token_type = token_type.parent

        if style_details:
            # map Foreground Text Color
            if style_details['color']:
                fmt.setForeground(QColor(f"#{style_details['color']}"))

            # map Background Highlight Color
            if style_details['bgcolor']:
                fmt.setBackground(QColor(f"#{style_details['bgcolor']}"))

            # map Weights and Styles
            if style_details['bold']:
                fmt.setFontWeight(QFont.Weight.Bold)
            if style_details['italic']:
                fmt.setFontItalic(True)
            if style_details['underline']:
                fmt.setFontUnderline(True)

        # cache the format structure to keep re-renders ultra-fast
        self._format_cache[token_type] = fmt
        return fmt

    def _set_lexer(self) -> None:
        # fetch the corresponding Pygments Lexer
        try:
            data = self._editor.data
            self._lexer = get_lexer_by_name(Language.TEXT.name if data is None else data.language.name)
        except ClassNotFound:
            # Fallback to plain text if the language string isn't recognized
            self._lexer = get_lexer_by_name('text')

        # reset cache mapping from Pygments tokens to Qt text formatting structures
        self._format_cache = {}
        # force refresh of the highlighting (eg. language of data may have changed)
        self.rehighlight()
