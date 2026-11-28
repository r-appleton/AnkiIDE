from PySide6.QtCore import QObject
from PySide6.QtWidgets import QInputDialog, QMessageBox

from model.datastores.collection import Collection
from model.template import CardTemplate
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.widgets.treeview.treeview import TreeView
from ui.window.parameterised.states import ModelIsSelected


class NewTemplateAction(AbstractAction):
    def __init__(self, collection: Collection, treeview: TreeView, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_NEW, 'New template', 'Add new parameterised template', parent)
        self.state_manager(ModelIsSelected(treeview))
        self._collection = collection
        self._treeview = treeview

    def _execute(self) -> None:
        names = [t.name for t in self._treeview.selected.templates]
        name, ok = QInputDialog.getText(self.parent().parent(), 'New Template', 'Name:')
        if ok:
            # name must be unique
            if name in names:
                QMessageBox.information(self.parent(), 'New Template', f'{name} already exists')
            else:
                template = CardTemplate(self._treeview.selected, name, None, None, True)
                with self._collection.collector as collector:
                    # only add to data store: file is created when all data is saved
                    self._treeview.selected.templates.append(template)
                    collector.was_added(template)
