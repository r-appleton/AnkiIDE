import copy
from typing import TypeVar

from model.diffs import Diffs
from model.item import DataItem

T = TypeVar('T')


class Editable[T](DataItem):
    def __init__(self, contents: T, new: bool = False):
        super().__init__(new)
        self._original_contents = contents
        self._current_contents = copy.deepcopy(contents)

    @property
    def dirty(self) -> bool:
        return super().dirty or self._original_contents != self._current_contents

    def diffs(self) -> Diffs:
        if self._deleted:
            # with deleted items want to show the whole item deleted in the diffs mode
            return Diffs(str(self._original_contents), '')
        elif self.dirty:
            return Diffs(str(self._original_contents), str(self._current_contents))
        else:
            return Diffs('', '')

    def revert(self) -> bool:
        if super().revert():
            self._current_contents = copy.deepcopy(self._original_contents)
            return True
        return False

    def saved(self) -> None:
        super().saved()
        self._original_contents = self._current_contents
