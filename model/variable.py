from dataclasses import dataclass
from typing import Self

from model.diffs import Diffs
from model.editable import Editable


@dataclass
class VariableValue:
    name: str
    value: str

    def __str__(self) -> str:
        return f'{self.name}:{self.value}'


class Variable(Editable[VariableValue]):
    def __init__(self, name: str, value: str, new: bool = False):
        super().__init__(VariableValue(name, value), new)

    def __str__(self) -> str:
        return str(self._current_contents)

    def __eq__(self, other) -> bool:
        return isinstance(other, Variable) and self._current_contents == other._current_contents

    def __lt__(self, other: Self) -> bool:
        return self.name < other.name

    def __gt__(self, other: Self) -> bool:
        return self.name > other.name

    @property
    def name(self) -> str:
        return self._current_contents.name

    @property
    def value(self) -> str:
        return self._current_contents.value

    @value.setter
    def value(self, value: str) -> None:
        self._current_contents.value = value

    def diffs(self) -> Diffs:
        if self._deleted:
            # with deleted items want to show the whole item deleted in the diffs mode
            return Diffs(self._original_contents.value, '')
        elif self.dirty:
            return Diffs(self._original_contents.value, self._current_contents.value)
        else:
            return Diffs('', '')
