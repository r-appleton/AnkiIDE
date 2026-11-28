from PySide6.QtCore import QObject

from model.datastores.collection import Collection
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.widgets.treeview.treeview import TreeView
from ui.window.parameterised.states import TemplateIsSelected


class DeleteTemplateAction(AbstractAction):
    def __init__(self, collection: Collection, treeview: TreeView, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete template', 'Delete parameterised template', parent)
        self.state_manager(TemplateIsSelected(treeview))
        self._collection = collection
        self._treeview = treeview

    def _execute(self) -> None:
        template = self._treeview.selected
        with self._collection.collector as collector:
            template.model.templates.remove(template)
            collector.was_deleted(template)
