from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QAbstractItemView, QTableWidget, QTableWidgetItem, QHeaderView

from model.anki.template import CardTemplate
from model.datamodel import Datamodel
from ui.model.mode import ViewMode
from ui.widgets.multi_editor_tab.editor import Editor


class VariableEditor(Editor, QTableWidget):
    mode_changed = Signal()
    # data_item_changed signifies that the editor is showing a different data item: required for action state management
    data_item_changed = Signal(Editor)

    def __init__(self, mode: ViewMode, parent: QWidget | None = None):
        Editor.__init__(self, mode)
        QTableWidget.__init__(self, parent)
        self._editing = False
        self._triggers = self.editTriggers()
        self.setWordWrap(False)
        self.setSortingEnabled(True)
        self.setColumnCount(2)
        self.setHorizontalHeaderLabels(['Name', 'Value'])
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.horizontalHeader().setStretchLastSection(True)
        self.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.verticalHeader().setVisible(False)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.itemChanged.connect(self._item_edited)

    def __getitem__(self, name: str) -> str | None:
        for row in range(0, self.rowCount()):
            if name == self.item(row, 0).text():
                return self.item(row, 1).text()
        return None

    def _mode_set(self) -> None:
        self._refresh()
        if self._mode == ViewMode.DIFFS:
            self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        else:
            self.setEditTriggers(self._triggers)

    def _data_set(self) -> None:
        self._refresh()

    def _data_edited(self) -> None:
        self._refresh()

    def _refresh(self) -> None:
        self.clearContents()
        self.setRowCount(0)
        self.setUpdatesEnabled(False)
        if self._data is not None and isinstance(self._data, CardTemplate):
            self._editing = True
            for v in self._data.variables:
                if not v.deleted or self.mode == ViewMode.DIFFS:
                    row = self.rowCount()
                    self.setRowCount(row + 1)
                    self._create_item(row, 0, v.name)
                    self._create_item(row, 1, v.value if self.mode == ViewMode.CONTENT else v.diffs().comparison)
                    self.item(row, 1).setData(Qt.ItemDataRole.UserRole, v)
            self._editing = False
            self.setUpdatesEnabled(True)
            self.resizeRowsToContents()

    def _create_item(self, row: int, col: int, text: str) -> None:
        item = QTableWidgetItem(text)
        if col == 0:
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemNeverHasChildren)
        else:
            item.setFlags(
                Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemNeverHasChildren
                | Qt.ItemFlag.ItemIsSelectable
                | Qt.ItemFlag.ItemIsEditable
            )
        self.setItem(row, col, item)

    def _item_edited(self, item: QTableWidgetItem) -> None:
        if not self._editing:
            with Datamodel.instance.parameterised.collector as collector:
                item.data(Qt.ItemDataRole.UserRole).value = item.text()
                collector.was_edited(self.data)
