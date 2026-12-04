from PySide6.QtCore import QObject
from PySide6.QtWidgets import QInputDialog, QMessageBox

from model.datamodel import Datamodel
from model.datastores.files import FileManager
from model.files.include import Include
from model.files.textfile import TextFile
from ui.abstract_action import AbstractAction, AbstractStatisticsAction
from ui.icon import Icon
from ui.states import Not
from ui.widgets.listview_files import FilesListView
from ui.window.blocks.states import IncludeIsUnused


class NewBlockAction(AbstractAction):
    def __init__(self, datastore: FileManager[TextFile], parent: QObject | None = None):
        super().__init__(Icon.BLOCK_NEW, 'New block', 'Add new common block', parent)
        self._datastore = datastore

    def _execute(self) -> None:
        filenames = [i.filename for i in self._datastore]
        filename, ok = QInputDialog.getText(self.parent().parent(), 'New Common Block', 'Filename:')
        if ok:
            # name must be unique
            if filename in filenames:
                QMessageBox.information(self.parent(), 'New Common Block', f'{filename} already exists')
            else:
                # only add to data store: file is created when all data is saved
                self._datastore.append(Include(filename))


class DeleteBlockAction(AbstractAction):
    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete block', 'Delete common block', parent)
        self.state_manager(IncludeIsUnused(listview))
        self._listview = listview

    def _execute(self) -> None:
        self._listview.datastore.remove(self._listview.selected)


class UpdateAction(AbstractAction):
    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__(Icon.UPDATE, 'Update uses', 'Update all uses of all common blocks', parent)
        self.state_manager(Not(IncludeIsUnused(listview)))

    def _execute(self) -> None:
        for include in Datamodel.instance.includes:
            Datamodel.instance.collection.update(include)


class IncludesStatisticsAction(AbstractStatisticsAction):
    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__('Display common block statistics', parent)
        self._listview = listview

    def _stats(self) -> str:
        data = Datamodel.instance.includes.stats
        s = [
            f'    Common blocks - total:     {data.total_includes}',
            f'    Common blocks - new:       {data.new_includes}',
            f'    Common blocks - not saved: {data.changed_includes}',
        ]
        item = self._listview.selected
        if item is not None:
            data = Datamodel.instance.collection.stats([item])
            s.append('')
            s.append(f'    {item} uses:')
            s.append(f'        total:   {data.total_injections}')
            s.append(f'        new:     {data.new_injections}')
            s.append(f'        deleted: {data.deleted_injections}')

        return '\n'.join(s)