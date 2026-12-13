from typing_extensions import TypeVar

from model.item import DataItem

T = TypeVar('T', bound=DataItem)


class DataItemList(list[T]):
    def __init__(self):
        super().__init__()
        self._deleted = []

    @property
    def dirty(self) -> bool:
        for item in self:
            if item.dirty:
                return True
        # dirty value must also reflect missing non-new element
        return len(self._deleted) > 0

    def remove(self, item: DataItem):
        super().remove(item)
        if not item.new:
            item.delete()
            # actual deletion is done on saving
            self._deleted.append(item)

    def revert(self) -> None:
        for item in self[:]:
            # remove any new items
            if item.new:
                self.remove(item)
            else:
                item.revert()

        if len(self._deleted) > 0:
            for item in self._deleted:
                item.revert()
                self.append(item)
            self._deleted = []

        self.sort()

    def saved(self) -> None:
        for item in self:
            item.saved()
