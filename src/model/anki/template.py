from __future__ import annotations

import logging
from functools import total_ordering
from typing import Self, TYPE_CHECKING

from model.item import DataItem
from model.list import DataItemList
from model.parameter import Parameter
from model.anki.side import CardTemplateSide
from model.variable import Variable

if TYPE_CHECKING:
    from model.anki.note import NoteType


@total_ordering
class CardTemplate(DataItem):
    def __init__(self, model: NoteType, name: str, front: str | None, back: str | None, parameterised: bool = False):
        super().__init__(front is None or back is None)
        self.model = model
        self.name = name
        self._front = CardTemplateSide(self, 'Front', front)
        self._back = CardTemplateSide(self, 'Back', back)
        self._parameterised = parameterised
        self._parameters = self.model.dataloader.parameters(self) if parameterised else DataItemList()
        self._variables = self.model.dataloader.variables(self) if parameterised else DataItemList()

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f'{self.model} / {self.name}'

    def __hash__(self):
        return hash(self.name)

    def __eq__(self, other: Self) -> bool:
        return isinstance(other, CardTemplate) and self.model == other.model and self.name == other.name

    def __lt__(self, other: Self) -> bool:
        return self.model < other.model or self.name < other.name

    def __gt__(self, other: Self) -> bool:
        return self.model > other.model or self.name > other.name

    @property
    def parameterised(self) -> bool:
        return self._parameterised

    @property
    def dirty(self) -> bool:
        return super().dirty or self._front.dirty or self._back.dirty or self._parameters.dirty or self._variables.dirty

    @property
    def front(self) -> CardTemplateSide:
        return self._front

    @property
    def back(self) -> CardTemplateSide:
        return self._back

    @property
    def sides(self) -> list[CardTemplateSide]:
        return [self.front, self.back]

    @property
    def parameters(self) -> DataItemList[Parameter]:
        return self._parameters

    @property
    def variables(self) -> DataItemList[Variable]:
        return self._variables

    def revert(self) -> bool:
        if super().revert():
            self.front.revert()
            self.back.revert()
            logging.debug(f'{self} - reverting parameter changes')
            self._parameters.revert()
            logging.debug(f'{self} - reverting variable changes')
            self._variables.revert()
            return True
        return False

    def saved(self) -> None:
        super().saved()
        self.front.saved()
        self.back.saved()
        self._parameters.saved()
        self._variables.saved()
