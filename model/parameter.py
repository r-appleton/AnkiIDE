from dataclasses import dataclass
from typing import Self

from model.diffs import Diffs
from model.editable import Editable


@dataclass
class ParameterValue:
    name: str
    value: str
    mapping: str

    def __str__(self) -> str:
        return f'{self.name}:{self.value}:{self.mapping}'


class Parameter(Editable[ParameterValue]):
    def __init__(self, parent: Self | None, name: str, value: str, mapping: str | None = None, new: bool = False):
        super().__init__(ParameterValue(name, value, value if mapping is None else mapping), new)
        self._parent = parent
        self.children = []
        if parent is not None:
            self._parent.children.append(self)

    def __str__(self) -> str:
        return str(self._current_contents)

    def __eq__(self, other) -> bool:
        if isinstance(other, Parameter) and self._current_contents == other._current_contents:
            return self.children == other.children
        return False

    @property
    def dirty(self) -> bool:
        if super().dirty:
            return True

        for child in self.children:
            if child.dirty:
                return True
        return False

    @property
    def parent(self) -> Self:
        return self._parent

    @property
    def name(self) -> str:
        return self._current_contents.name

    @name.setter
    def name(self, value: str) -> None:
        self._current_contents.name = value

    @property
    def value(self) -> str:
        return self._current_contents.value

    @value.setter
    def value(self, value: str) -> None:
        self._current_contents.value = value

    @property
    def mapping(self) -> str:
        return self._current_contents.mapping

    @mapping.setter
    def mapping(self, value: str) -> None:
        self._current_contents.mapping = value

    def diff(self, propname: str) -> Diffs:
        if self._deleted:
            # with deleted items want to show the whole item deleted in the diffs mode
            return Diffs(getattr(self._original_contents, propname), '')
        else:
            return Diffs(getattr(self._original_contents, propname), getattr(self._current_contents, propname))

    def json_value(self) -> str | list[str]:
        if self.value != self.mapping:
            return [self.value, self.mapping]
        else:
            return self.value

    def find(self, parent: str) -> list[Self]:
        params = []
        if not self.deleted:
            if self.name == parent:
                params.append(self)
            else:
                for child in self.children:
                    params.extend(child.find(parent))
        return params

    def expand(self) -> list[list[Self]]:
        if self.deleted:
            return []
        elif len(self.children) == 0:
            return [[self]]
        else:
            sets = []
            for child in self.children:
                for s in child.expand():
                    s.insert(0, self)
                    sets.append(s)
            return sets

    def revert(self) -> bool:
        if self.dirty:
            super().revert()
            for child in self.children:
                child.revert()
            return True
        return False

    def saved(self) -> None:
        super().saved()
        for child in self.children:
            child.saved()
