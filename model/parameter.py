from dataclasses import dataclass
from typing import Self

from model.diffs import Diffs
from model.editable import Editable
from model.list import DataItemList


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
        self.children = DataItemList[Parameter]()
        if parent is not None:
            self._parent.children.append(self)

    def __str__(self) -> str:
        return str(self._current_contents)

    def __eq__(self, other: Self) -> bool:
        if isinstance(other, Parameter) and self._current_contents == other._current_contents:
            return self.children == other.children
        return False

    def __lt__(self, other: Self) -> bool:
        return self.name < other.name

    def __gt__(self, other: Self) -> bool:
        return self.name > other.name

    @property
    def dirty(self) -> bool:
        return super().dirty or self.children.dirty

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
            self.children.revert()
            return True
        return False

    def saved(self) -> None:
        super().saved()
        self.children.saved()

    def add_peer_level_copies(self) -> None:
        params = self._root().find(self.parent.name)
        for param in params:
            if param != self.parent:
                Parameter(param, self.name, self.value, self.mapping, self.new)

    def remove_peer_level_copies(self) -> None:
        params = self._root().find(self.parent.name)
        for param in params:
            for child in param.children[:]:
                if child == self:
                    param.children.remove(child)

    def _root(self) -> Self:
        param = self
        while param.parent is not None:
            param = param.parent
        return param
