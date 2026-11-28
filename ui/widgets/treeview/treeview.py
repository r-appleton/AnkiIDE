from typing import Callable, TypeVar, cast

from PySide6.QtCore import QModelIndex, Signal
from PySide6.QtWidgets import QTreeView, QWidget, QAbstractItemView

from ui.model.abstract_proxy_model import AbstractProxyModel

C = TypeVar('C')
T = TypeVar('T')


class TreeView(QTreeView):
    selection = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setHeaderHidden(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

    def model(self) -> AbstractProxyModel[C, T]:
        return cast(AbstractProxyModel[C, T], super().model())

    def setModel(self, model: AbstractProxyModel[C, T]) -> None:
        super().setModel(model)
        model.invalidated.connect(self.selection.emit)
        self.selectionModel().currentChanged.connect(self._selected_changed)

    @property
    def filter(self) -> Callable[[C], bool]:
        model = cast(self.model(), AbstractProxyModel)
        return model.filter

    @filter.setter
    def filter(self, fn: Callable[[C], bool]) -> None:
        self.model().filter = fn

    @property
    def selected(self) -> T | None:
        return self.item(self.currentIndex())

    def _selected_changed(self, current: QModelIndex, previous: QModelIndex) -> None:
        if current != previous:
            self.selection.emit()

    def item(self, index: QModelIndex) -> T | None:
        model = self.model()
        if model is None:
            return None
        else:
            item = model.itemFromIndex(index)
            return None if item is None else item.data()

    def select_first_item(self) -> None:
        if self.selected is None and self.model().rowCount() > 0:
            self.setCurrentIndex(self.model().index(0, 0))
