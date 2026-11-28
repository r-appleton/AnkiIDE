from PySide6.QtCore import QObject
from PySide6.QtWidgets import QInputDialog, QMessageBox

from model.datastores.files import FileManager
from model.files.include import Include
from model.files.textfile import TextFile
from ui.abstract_action import AbstractAction
from ui.icon import Icon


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
