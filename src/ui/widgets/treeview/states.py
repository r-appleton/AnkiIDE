from PySide6.QtWidgets import QTreeView

from model.anki.template import CardTemplate
from ui.abstract_action import AbstractStateManager
from ui.widgets.treeview.treeview import TreeView


class TreeViewHasData(AbstractStateManager):
    def __init__(self, treeview: QTreeView):
        super().__init__()
        self._treeview = treeview
        self._treeview.model().modelReset.connect(lambda: setattr(self, 'state', self._get_state()))
        self._treeview.model().rowsInserted.connect(lambda: setattr(self, 'state', self._get_state()))
        self._treeview.model().rowsRemoved.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._treeview.model().rowCount() > 0


class TreeViewItemSelected(AbstractStateManager):
    def __init__(self, treeview: QTreeView):
        super().__init__()
        self._treeview = treeview
        self._treeview.selectionModel().selectionChanged.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._treeview.selectionModel().hasSelection()
