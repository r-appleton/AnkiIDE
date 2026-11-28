from PySide6.QtCore import QObject

from model.datastores.files import FileManager
from model.files.textfile import TextFile
from ui.model.files import FileModel


class DeletedFileModel(FileModel):
    def __init__(self, parent: QObject | None = None):
        super().__init__(lambda x: x.deleted, parent)

    def add_datastore(self, datastore: FileManager) -> None:
        self.add_items(datastore.deleted)
        # noinspection PyUnresolvedReferences
        datastore.collector.added.connect(self._delete_model_item)
        # noinspection PyUnresolvedReferences
        datastore.collector.deleted.connect(self._add_model_item)

    def _add_model_item(self, item: TextFile) -> None:
        # if a new file is deleted we don't care (and don't want it in the deleted files list)
        if not item.new:
            super()._add_model_item(item)
