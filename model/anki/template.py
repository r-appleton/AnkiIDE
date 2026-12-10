from __future__ import annotations

import logging
from functools import total_ordering
from typing import Self, TYPE_CHECKING

from model.parameter import Parameter
from model.anki.side import CardTemplateSide
from model.variable import Variable

if TYPE_CHECKING:
    from model.anki.note import NoteType


@total_ordering
class CardTemplate:
    def __init__(self, model: NoteType, name: str, front: str | None, back: str | None, parameterised: bool = False):
        self.model = model
        self.name = name
        self._front = CardTemplateSide(self, 'Front', front)
        self._back = CardTemplateSide(self, 'Back', back)
        self._parameterised = parameterised
        self._parameters = self.model.dataloader.parameters(self) if parameterised else []
        self._variables = self.model.dataloader.variables(self) if parameterised else []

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
    def new(self) -> bool:
        return self._front.new or self._back.new

    @property
    def dirty(self) -> bool:
        if self._front.dirty or self._back.dirty:
            return True

        for param in self._parameters:
            if param.dirty:
                return True

        for variable in self._variables:
            if variable.dirty:
                return True
        return False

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
    def parameters(self) -> list[Parameter]:
        return self._parameters

    @property
    def variables(self) -> list[Variable]:
        return self._variables

    def revert(self) -> bool:
        if self.dirty:
            self.front.revert()
            self.back.revert()
            logging.debug(f'{self} - reverting parameter changes')
            for param in self._parameters[:]:
                if param.new:
                    self._parameters.remove(param)
                else:
                    param.revert()
            logging.debug(f'{self} - reverting variable changes')
            for variable in self._variables[:]:
                if variable.new:
                    self._variables.remove(variable)
                else:
                    variable.revert()
            return True
        return False

    def saved(self) -> None:
        self.front.saved()
        self.back.saved()
        for param in self._parameters:
            param.saved()
        for variable in self._variables:
            variable.saved()
