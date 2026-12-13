from model.files.include import Include
from model.anki.side import CardTemplateSide
from ui.widgets.multi_editor_tab.highlight_role import HighlightRole
from ui.widgets.texteditor.editor import TextEditor


class Highlight:
    def __init__(self, text: str | Include, role: HighlightRole | None = None):
        self._text = text
        if role is None:
            self._role = HighlightRole.INCLUDE if isinstance(text, Include) else HighlightRole.TEXT
        else:
            self._role = role

    @property
    def text(self) -> str:
        return self._text

    @property
    def valid(self) -> bool:
        return self.text is not None and self.text != ''

    def refresh(self, editor: TextEditor) -> None:
        if editor is not None:
            if isinstance(self._text, str):
                editor.highlight(self._text, self._role)
            else:
                # for common blocks we need to account for indents and multiple instances of the block
                text = editor.toPlainText()
                start, end = CardTemplateSide.get_block_position(text, self._text, 0)
                while start != -1 and end != -1:
                    editor.highlight(text[start:end], self._role)
                    start, end = CardTemplateSide.get_block_position(text, self._text, end)
