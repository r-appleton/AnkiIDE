from PySide6.QtCore import QObject

from model.datamodel import Datamodel
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import Not
from ui.widgets.listview_files import FilesListView
from ui.window.blocks.states import IncludeIsUnused


class UpdateAction(AbstractAction):

    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__(Icon.UPDATE, 'Update uses', 'Update all uses of all common blocks', parent)
        self.state_manager(Not(IncludeIsUnused(listview)))

    def _execute(self) -> None:
        for include in Datamodel.instance.includes:
            Datamodel.instance.collection.update(include)
