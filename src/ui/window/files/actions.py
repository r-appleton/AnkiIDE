from PySide6.QtCore import QObject
from PySide6.QtWidgets import QInputDialog, QMessageBox

from model.datastores.files import FileManager
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.widgets.listview_files import FilesListView
from ui.window.files.states import FileIsUnused

EXTENSIONS = {'script': '.js', 'stylesheet': '.css'}


class NewFileAction(AbstractAction):
    def __init__(self, datastore: FileManager, filetype: str, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_NEW, f'New {filetype}', f'Add new {filetype}', parent)
        self._filetype = filetype
        self._datastore = datastore

    def _execute(self) -> None:
        filenames = [i.filename for i in self._datastore]
        filename, ok = QInputDialog.getText(self.parent().parent(), f'New {self._filetype}', 'Filename:')
        if ok:
            # name must be unique
            if filename in filenames:
                QMessageBox.information(self.parent(), f'New {self._filetype}', f'{filename} already exists')
            elif not filename.startswith('_'):
                QMessageBox.information(self.parent(), f'New {self._filetype}',
                                        f'{filename}: {self._filetype}  name must begin with an underscore')
            elif not filename.endswith(EXTENSIONS[self._filetype]):
                QMessageBox.information(self.parent(), f'New {self._filetype}',
                                        f'{filename}: {self._filetype} extension must be {EXTENSIONS[self._filetype]}')
            else:
                # only add to data store: file is created when all data is saved
                self._datastore.append(self._datastore.datatype(filename))


class DeleteFileAction(AbstractAction):
    def __init__(self, listview: FilesListView, filetype: str, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, f'Delete {filetype}', f'Delete {filetype}', parent)
        self.state_manager(FileIsUnused(listview))
        self._listview = listview

    def _execute(self) -> None:
        self._listview.datastore.remove(self._listview.selected)
