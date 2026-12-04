import logging
from typing import Callable

from PySide6.QtCore import QObject
from PySide6.QtGui import QStandardItem

from model.datastores.datastore import Datastore
from model.text import EditableText
from model.anki.note import NoteType
from model.anki.template import CardTemplate
from ui.model.abstract_proxy_model import AbstractProxyModel


class CardTemplateModel(AbstractProxyModel[NoteType | CardTemplate | EditableText, NoteType | CardTemplate]):
    def __init__(self, datastore: Datastore, fn: Callable[[EditableText], bool], parent: QObject | None = None):
        super().__init__(fn, parent)
        self.add_datastore(datastore)

    def _create_model_item(self, item: NoteType | CardTemplate) -> QStandardItem | None:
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
            return i1 if i1.rowCount() > 0 else None
        elif isinstance(item, CardTemplate):
            for i in range(0, self._source.rowCount()):
                i1 = self._source.itemFromIndex(self._source.index(i, 0))
                if i1 is not None and i1.data() == item.model:
                    i2 = QStandardItem()
                    i2.setText(item.name)
                    i2.setData(item)
                    i2.setEditable(False)
                    i1.appendRow(i2)
                    break
            return None
        else:
            return None

    def _delete_model_item(self, item: NoteType | CardTemplate) -> None:
        logging.debug(f'deleting model item: {item}')
        if isinstance(item, CardTemplate):
            for i in range(0, self._source.rowCount()):
                sourceitem = self._source.itemFromIndex(self._source.index(i, 0))
                if sourceitem is not None and sourceitem.data() == item.model:
                    for j in range(0, sourceitem.rowCount()):
                        child = sourceitem.child(j, 0)
                        if child is not None and child.data() == item:
                            sourceitem.removeRow(j)
        else:
            super()._delete_model_item(item)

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
