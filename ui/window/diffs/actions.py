from PySide6.QtCore import QObject

from model.datamodel import Datamodel
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.listview_files import FilesListView
from ui.widgets.treeview.states import TreeViewHasData, TreeViewItemSelected
from ui.window.diffs.states import IsNewFile, IsDeletedFile


class DeleteNewFileAction(AbstractAction):
    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__(Icon.UNDO, 'Delete new file', 'Delete new file', parent)
        self.state_manager(And([TreeViewHasData(listview), TreeViewItemSelected(listview), IsNewFile(listview)]))
        self._listview = listview

    def _execute(self) -> None:
        datastore = Datamodel.instance.datastore(self._listview.selected)
        with datastore.collector as collector:
            datastore.data.remove(self._listview.selected)
            collector.was_deleted(self._listview.selected)
            datastore.data.sort()


class RestoreDeletedFileAction(AbstractAction):
    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__(Icon.UNDO, 'Undo file deletion', 'Restore deleted file', parent)
        self.state_manager(And([TreeViewHasData(listview), TreeViewItemSelected(listview), IsDeletedFile(listview)]))
        self._listview = listview

    def _execute(self) -> None:
        datastore = Datamodel.instance.datastore(self._listview.selected)
        datastore.recover(self._listview.selected)
