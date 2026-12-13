from __future__ import annotations

from typing import Self, TYPE_CHECKING

from model.text import EditableText
from model.language import Language

if TYPE_CHECKING:
    from model.anki.note import NoteType


class Styling(EditableText):
    def __init__(self, model: NoteType, contents: str | None = None):
        super().__init__(Language.CSS, contents)
        self.model = model

    def __str__(self) -> str:
        return f'{self.model}/styling'

    def __repr__(self) -> str:
        return f'{self.model}/styling'

    def __hash__(self):
        return hash(str(self))

    def __eq__(self, other: Self) -> bool:
        return isinstance(other, Styling) and self.model == other.model

    def __lt__(self, other: Self) -> bool:
        return str(self) < str(other)

    def __gt__(self, other: Self) -> bool:
        return str(self) > str(other)
