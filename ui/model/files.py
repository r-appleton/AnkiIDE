from typing import Callable

from PySide6.QtCore import QObject
from PySide6.QtGui import QStandardItem

from model.files.textfile import TextFile
from ui.model.abstract_proxy_model import AbstractProxyModel


class FileModel(AbstractProxyModel[TextFile, TextFile]):
    def __init__(self, fn: Callable[[TextFile], bool], parent: QObject | None = None):
        super().__init__(fn, parent)
        self.sort(0)

    def _create_model_item(self, file: TextFile) -> QStandardItem:
        item = QStandardItem()
        item.setText(file.filename)
        item.setData(file)
        item.setEditable(False)
        return item

    def _filter_item(self, item: TextFile) -> bool:
        return self._filter(item) if isinstance(item, TextFile) else False
