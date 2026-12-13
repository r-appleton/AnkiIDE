import logging
from typing import Callable

from PySide6.QtCore import QObject
from PySide6.QtGui import QStandardItem

from model.datastores.datastore import Datastore
from model.text import EditableText
from model.anki.note import NoteType
from model.anki.template import CardTemplate
from ui.model.abstract_proxy_model import AbstractProxyModel


class CardTemplateModel(AbstractProxyModel[NoteType | CardTemplate | EditableText, NoteType]):
    def __init__(self, datastore: Datastore, fn: Callable[[EditableText], bool], parent: QObject | None = None):
        super().__init__(fn, parent)
        self.add_datastore(datastore)

    # the collector emits NoteTypes, if a template was changed it will have templates (none if the NoteType was changed)
    def _create_model_item(self, model: NoteType) -> QStandardItem | None:
        if not len(model.templates):
            # no templates when adding a new parameterised note type
            i1 = QStandardItem()
            i1.setText(model.name)
            i1.setData(model)
            i1.setEditable(False)
            return i1
        else:
            i1 = self._find_model_item(model)
            if i1 is None:
                # this is the case when initializing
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
                return i1
            else:
                # a template may have been added
                for template in model.templates:
                    # check if this is a new template, or was previously added (nb. template names cannot change)
                    exists = False
                    for i in range(0, i1.rowCount()):
                        child = i1.child(i, 0)
                        if child is not None and child.data() == template:
                            exists = True

                    if not exists:
                        i2 = QStandardItem()
                        i2.setText(template.name)
                        i2.setData(template)
                        i2.setEditable(False)
                        i1.appendRow(i2)
                return None

    def _delete_model_item(self, model: NoteType) -> None:
        logging.debug(f'deleting model item: {model}')
        sourceitem = self._find_model_item(model)
        # nb. there are 0 templates sent by the collector if we are deleting the whole note type
        if sourceitem is not None and len(model.templates) > 0:
            for template in model.templates:
                for i in range(0, sourceitem.rowCount()):
                    child = sourceitem.child(i, 0)
                    if child is not None and child.data() == template:
                        sourceitem.removeRow(i)
            # also remove the note type if all templates have been removed
            if sourceitem.rowCount() == 0:
                super()._delete_model_item(model)
        else:
            super()._delete_model_item(model)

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

    def _find_model_item(self, model: NoteType) -> QStandardItem | None:
        for i in range(0, self._source.rowCount()):
            item = self._source.itemFromIndex(self._source.index(i, 0))
            if item is not None and item.data() == model:
                return item
        return None
