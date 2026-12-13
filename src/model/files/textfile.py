from typing import Self

from model.text import EditableText
from model.language import Language


class TextFile(EditableText):
    def __init__(self, filename: str, contents: str | None = None):
        super().__init__(self._filetype(filename), contents)
        self.filename = filename

    def __str__(self) -> str:
        return self.filename

    def __repr__(self) -> str:
        return self.filename

    def __hash__(self):
        return hash(self.filename)

    def __eq__(self, other: Self) -> bool:
        return isinstance(other, TextFile) and self.filename == other.filename

    def __lt__(self, other: Self) -> bool:
        return self.filename < other.filename

    def __gt__(self, other: Self) -> bool:
        return self.filename > other.filename

    @staticmethod
    def _filetype(filename: str) -> Language:
        mappings = {
            '.css': Language.CSS,
            '.js': Language.JAVASCRIPT,
            '.htm': Language.HTML,
            '.html': Language.HTML,
            '.svg': Language.HTML,
            '.scss': Language.CSS
        }
        for ext, lang in mappings.items():
            if filename.endswith(ext):
                return lang
        return Language.TEXT
