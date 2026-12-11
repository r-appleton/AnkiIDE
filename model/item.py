

class DataItem:
    def __init__(self, new: bool = False):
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
        return self.new or self._deleted

    def delete(self) -> None:
        self._deleted = True

    def revert(self) -> bool:
        if self.dirty:
            self._deleted = False
            return True
        return False

    def saved(self) -> None:
        self._new = False
        self._deleted = False
