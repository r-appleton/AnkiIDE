import copy
from typing import TypeVar

from model.diffs import Diffs

T = TypeVar('T')


class Editable[T]:
    def __init__(self, contents: T, new: bool = False):
        self._original_contents = contents
        self._current_contents = copy.deepcopy(contents)
        self._new = new
        self._deleted = False

    @property
    def new(self) -> bool:
        return self._new

    @property
    def deleted(self) -> bool:
        return self._deleted

    @property
    def dirty(self) -> bool:
        return self.new or self._deleted or self._original_contents != self._current_contents

    def delete(self) -> None:
        self._deleted = True

    def diffs(self) -> Diffs:
        if self._deleted:
            # with deleted items want to show the whole item deleted in the diffs mode
            return Diffs(str(self._original_contents), '')
        elif self.dirty:
            return Diffs(str(self._original_contents), str(self._current_contents))
        else:
            return Diffs('', '')

    def revert(self) -> bool:
        if self.dirty:
            self._deleted = False
            self._current_contents = copy.deepcopy(self._original_contents)
            return True
        return False

    def saved(self) -> None:
        self._new = False
        self._deleted = False
        self._original_contents = self._current_contents
