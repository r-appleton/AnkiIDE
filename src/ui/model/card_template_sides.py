from typing import Callable

from PySide6.QtCore import QObject
from PySide6.QtGui import QStandardItem

from model.datastores.datastore import Datastore
from model.anki.note import NoteType
from model.anki.side import CardTemplateSide
from model.anki.template import CardTemplate
from ui.model.abstract_proxy_model import AbstractProxyModel


class CardTemplateSideModel(AbstractProxyModel[CardTemplateSide, NoteType]):
    def __init__(self, datastore: Datastore, fn: Callable[[CardTemplateSide], bool], parent: QObject | None = None):
        super().__init__(fn, parent)
        self.add_datastore(datastore)

    def _create_model_item(self, model: NoteType) -> QStandardItem:
        i1 = QStandardItem()
        i1.setText(model.name)
        i1.setData(model)
        i1.setEditable(False)
        for template in model.templates:
            i2 = QStandardItem()
            i2.setText(template.name)
            i2.setData(template)
            i2.setEditable(False)
            i1.appendRow(i2)
            for side in template.sides:
                # Image Occlusion has no sides
                if side is not None:
                    i3 = QStandardItem()
                    i3.setText(side.name)
                    i3.setData(side)
                    i3.setEditable(False)
                    i2.appendRow(i3)
        return i1

    def _filter_item(self, item: NoteType | CardTemplate | CardTemplateSide) -> bool:
        if isinstance(item, NoteType):
            return any(self._filter_item(t) for t in item.templates)
        elif isinstance(item, CardTemplate):
            return any(self._filter(s) for s in item.sides)
        else:
            return self._filter(item)
