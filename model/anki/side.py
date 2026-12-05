from __future__ import annotations

from typing import TYPE_CHECKING, Self

from model.text import EditableText
from model.files.include import Include
from model.language import Language

if TYPE_CHECKING:
    from model.anki.template import CardTemplate


class CardTemplateSide(EditableText):
    def __init__(self, template: CardTemplate, name: str, contents: str | None = None):
        super().__init__(Language.HTML, contents)
        self.template = template
        self.name = name

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return self.fullname()

    def __hash__(self):
        return hash(self.name)

    def __eq__(self, other: Self) -> bool:
        return isinstance(other, CardTemplateSide) and self.template == other.template and self.name == other.name

    def __lt__(self, other: Self) -> bool:
        return self.template < other.template or self.name < other.name

    def __gt__(self, other: Self) -> bool:
        return self.template > other.template or self.name > other.name

    def fullname(self) -> str:
        return f'{self.template.model.name} / {self.template.name} / {self.name}'

    def contains(self, include: Include) -> bool:
        # checks if this side uses the included block
        start, end = CardTemplateSide.get_block_position(self._current_contents, include)
        return start != -1 and end != -1

    def contained(self, include: Include) -> bool:
        # checks if the original of this side uses the included block
        start, end = CardTemplateSide.get_block_position(self._original_contents, include)
        return start != -1 and end != -1

    def update(self, include: Include) -> bool:
        start, end = CardTemplateSide.get_block_position(self._current_contents, include)

        if start == -1 and end == -1:
            return False
        elif start == -1:
            raise RuntimeError(f'{self.fullname()}\n{include.start_marker} not found.')
        elif end == -1:
            raise RuntimeError(f'{self.fullname()}\n{include.end_marker} not found.')
        elif end < start:
            # existing injected block, validate marker positions
            raise RuntimeError(f'{self.fullname()}\n{include.end_marker} occurs before {include.start_marker}.')
        else:
            # update block content
            indent = 0
            if start > 0:
                newline = self._current_contents.rfind('\n', 0, start)
                if newline > -1:
                    indent = start - newline - 1
            block = include.shared_block(indent).strip()
            contents = self._current_contents[:start] + block + self._current_contents[end:]
            changed = contents != self._current_contents
            if changed:
                self._current_contents = contents
                return True

    @staticmethod
    def get_block_position(text: str, include: Include, offset: int = 0) -> tuple[int, int]:
        start = text.find(include.start_marker, offset)
        end = text.find(include.end_marker, start if start != -1 else 0)
        if end != -1:
            end += len(include.end_marker)
        return start, end
