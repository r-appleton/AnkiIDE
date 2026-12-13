from PySide6.QtWidgets import QWidget

from model.datastores.files import FileManager
from model.files.textfile import TextFile
from ui.widgets.treeview.treeview import TreeView


class FilesListView(TreeView):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._datastore = None
        self.setRootIsDecorated(False)
        self.setItemsExpandable(False)
        self.setIndentation(0)

    @property
    def datastore(self) -> FileManager[TextFile]:
        return self._datastore

    @datastore.setter
    def datastore(self, datastore: FileManager[TextFile]):
        self._datastore = datastore
        self.model().add_datastore(datastore)
