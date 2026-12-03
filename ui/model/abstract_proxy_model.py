import logging
from abc import abstractmethod
from typing import Callable, Any

from PySide6.QtCore import QSortFilterProxyModel, QObject, QModelIndex, Signal
from PySide6.QtGui import QStandardItemModel, QStandardItem
from typing_extensions import TypeVar

from model.datastores.datastore import Datastore

C = TypeVar('C')
T = TypeVar('T')


class AbstractProxyModel[C, T](QSortFilterProxyModel):
    invalidated = Signal()

    def __init__(self, fn: Callable[[C], bool], parent: QObject | None = None):
        super().__init__(parent)
        self._filter = fn
        self._source = QStandardItemModel()
        self.setSourceModel(self._source)
        self.sort(0)

    def add_datastore(self, datastore: Datastore) -> None:
        self.add_items(datastore.data)

        # noinspection PyUnresolvedReferences
        datastore.collector.dirty_state.connect(self.invalidate)
        # noinspection PyUnresolvedReferences
        datastore.collector.edited.connect(self.invalidate)
        # noinspection PyUnresolvedReferences
        datastore.collector.added.connect(self._add_model_item)
        # noinspection PyUnresolvedReferences
        datastore.collector.deleted.connect(self._delete_model_item)

    def add_items(self, items: list[T]) -> None:
        for item in items:
            self._add_model_item(item)

    def _add_model_item(self, item: T) -> None:
        logging.debug(f'adding model item: {item}')
        row = self._create_model_item(item)
        if row is not None:
            self._source.appendRow(row)

    def invalidate(self) -> None:
        super().invalidate()
        self.invalidated.emit()

    def _delete_model_item(self, item: T) -> None:
        logging.debug(f'deleting model item: {item}')
        for i in range(0, self._source.rowCount()):
            sourceitem = self._source.itemFromIndex(self._source.index(i, 0))
            if sourceitem is not None and sourceitem.data() == item:
                self._source.removeRow(i)

    @abstractmethod
    def _create_model_item(self, item: T) -> QStandardItem | None:
        pass

    @property
    def filter(self) -> Callable[[C], bool]:
        return self._filter

    @filter.setter
    def filter(self, fn: Callable[[C], bool]) -> None:
        self._filter = fn
        self.invalidateFilter()

    def item(self, row: int, column: int = 0, parent: QModelIndex = None) -> QStandardItem:
        return self.itemFromIndex(self.index(row, column, QModelIndex() if parent is None else parent))

    # noinspection PyPep8Naming
    def itemFromIndex(self, index: QModelIndex) -> QStandardItem:
        return self._source.itemFromIndex(self.mapToSource(index)) if index.isValid() else None

    def filterAcceptsRow(self, row: int, parent: QModelIndex) -> bool:
        index = self._source.index(row, 0, parent)
        item = self._source.itemFromIndex(index)
        return self._filter_item(item.data())

    def _filter_item(self, item: Any) -> bool:
        return True
