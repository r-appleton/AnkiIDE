from typing import cast

from PySide6.QtCore import QModelIndex, Signal
from PySide6.QtGui import QStandardItem
from PySide6.QtWidgets import QWidget, QTreeView, QAbstractItemView, QHeaderView

from ui.model.mode import ViewMode
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.parameditor.model import ParameterModel


class ParameterEditor(Editor, QTreeView):
    mode_changed = Signal()
    # data_item_changed signifies that the editor is showing a different data item: required for action state management
    data_item_changed = Signal(Editor)

    def __init__(self, mode: ViewMode, parent: QWidget | None = None):
        Editor.__init__(self, mode)
        QTreeView.__init__(self, parent)
        self.setHeaderHidden(True)
        self.setModel(ParameterModel(self))
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.header().setStretchLastSection(False)
        self.resizeEvent = self._templates_resize_event

    @property
    def selected(self) -> QStandardItem | None:
        return self.item(self.currentIndex())

    def item(self, index: QModelIndex) -> QStandardItem | None:
        model = cast(ParameterModel, self.model())
        item = model.itemFromIndex(index)
        return None if item is None else item

    def mousePressEvent(self, event):
        index = self.indexAt(event.pos())

        if index.isValid() and index == self.currentIndex():
            self.clearSelection()
            self.setCurrentIndex(QModelIndex())
            return

        super().mousePressEvent(event)

    def _mode_set(self) -> None:
        self._refresh()

    def _data_set(self) -> None:
        self._refresh()

    def _data_edited(self) -> None:
        self._refresh()

    def _refresh(self) -> None:
        model = cast(ParameterModel, self.model())
        model.populate_from(self.data, self.mode)
        self._resize_parameter_columns()

    def _templates_resize_event(self, event):
        QTreeView.resizeEvent(self, event)
        self._resize_parameter_columns()

    def _resize_parameter_columns(self):
        available_width = self.viewport().width()
        width3 = self.header().sectionSize(2)
        width2 = self.header().sectionSize(1)
        width1 = max(50, available_width - width2 - width3)
        self.header().resizeSection(0, width1)
