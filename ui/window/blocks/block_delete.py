from PySide6.QtCore import QObject

from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.widgets.listview_files import FilesListView
from ui.window.blocks.states import IncludeIsUnused


class DeleteBlockAction(AbstractAction):
    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete block', 'Delete common block', parent)
        self.state_manager(IncludeIsUnused(listview))
        self._listview = listview

    def _execute(self) -> None:
        self._listview.datastore.remove(self._listview.selected)
