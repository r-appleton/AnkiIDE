from typing import Callable

from PySide6.QtCore import QObject
from PySide6.QtGui import QStandardItem

from model.text import EditableText
from model.anki.note import NoteType
from model.anki.template import CardTemplate
from model.files.textfile import TextFile
from ui.model.abstract_proxy_model import AbstractProxyModel


class FileUsageModel(AbstractProxyModel[NoteType | CardTemplate | EditableText, NoteType | TextFile]):
    def __init__(self, fn: Callable[[EditableText], bool], parent: QObject | None = None):
        super().__init__(fn, parent)
        self.sort(0)

    def _create_model_item(self, item: NoteType | TextFile) -> QStandardItem | None:
        if isinstance(item, NoteType):
            i1 = QStandardItem()
            i1.setText(item.name)
            i1.setData(item)
            i1.setEditable(False)
            for template in item.templates:
                i2 = QStandardItem()
                i2.setText(template.name)
                i2.setData(template)
                i2.setEditable(False)
                i1.appendRow(i2)
            return i1
        elif isinstance(item, TextFile):
            i1 = QStandardItem()
            i1.setText(item.filename)
            i1.setData(item)
            i1.setEditable(False)
            return i1
        else:
            # other, eg. parameterised card template added
            return None

    def _filter_item(self, item: NoteType | CardTemplate | EditableText) -> bool:
        if isinstance(item, NoteType):
            if self._filter_item(item.styling):
                return True
            else:
                return any(self._filter_item(t) for t in item.templates)
        elif isinstance(item, CardTemplate):
            return self._filter(item) or self._filter(item.model.styling)
        else:
            return self._filter(item)
