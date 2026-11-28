from abc import abstractmethod
from typing import TypeVar, Self

from model.collector import Collector
from model.text import EditableText

T = TypeVar('T', bound=EditableText)


class Datastore[T]:
    def __init__(self, collector: type(Collector)):
        self.data: list[T] = []
        self._added = []
        self._deleted = []
        self._collector = collector(self)

    def __enter__(self) -> Self:
        self._added = []
        self._deleted = []
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        return False

    def __iter__(self):
        return self.data.__iter__()

    @property
    def collector(self) -> Collector:
        return self._collector

    @property
    def dirty(self) -> bool:
        for item in self.data:
            if item.dirty:
                return True
        # dirty value must reflect missing non-new element
        return len(self._deleted) > 0

    @property
    def deleted(self) -> list[T]:
        return self._deleted

    @abstractmethod
    def find(self, text) -> list[T]:
        pass

    @abstractmethod
    def replace(self, old_text: str, new_text: str) -> None:
        pass

    @abstractmethod
    def revert(self) -> None:
        pass

    @abstractmethod
    def apply(self) -> None:
        pass
