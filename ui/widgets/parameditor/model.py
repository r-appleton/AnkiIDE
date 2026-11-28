from PySide6.QtCore import QObject
from PySide6.QtGui import QStandardItemModel, QStandardItem

from model.datamodel import Datamodel
from model.note import NoteType
from model.parameter import Parameter
from model.template import CardTemplate
from ui.model.mode import ViewMode


class ParameterModel(QStandardItemModel):
    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._template = None
        self._editing = False
        self.setColumnCount(3)
        # TBD: when a param name is edited change name of all peer-level params
        # TBD: when name changed ensure all names are the same at the same level
        # TBD: for all param mutators need to change all corresponding params generated from same value
        self.itemChanged.connect(self._item_edited)

    def populate_from(self, item: NoteType | CardTemplate, mode: ViewMode) -> None:
        self.clear()
        self._template = None
        if item is not None and isinstance(item, CardTemplate):
            self._template = item
            self._editing = True
            self.add_parameters(item.parameters, None, mode)
            self._editing = False

    def add_parameters(self, params: list[Parameter], parent: QStandardItem | None, mode: ViewMode) -> None:
        for param in params:
            item = self._create_item(param, 'value', mode)
            mapping = self._create_item(param, 'mapping', mode)
            name = self._create_item(param, 'name', mode)
            (self if parent is None else parent).appendRow([item, mapping, name])
            if len(param.children):
                self.add_parameters(param.children, item, mode)

    @staticmethod
    def _create_item(param: Parameter, propname: str, mode: ViewMode) -> QStandardItem:
        if mode == ViewMode.DIFFS:
            diffs = param.diff(propname)
            item = QStandardItem(getattr(param, propname) if diffs.n == 0 else diffs.comparison)
            item.setData((param, propname))
            item.setEditable(False)
            return item
        else:
            item = QStandardItem(getattr(param, propname))
            item.setData((param, propname))
            item.setEditable(True)
            return item

    def _item_edited(self, item: QStandardItem) -> None:
        with Datamodel.instance.parameterised.collector as collector:
            setattr(item.data()[0], item.data()[1], item.text())
            if not self._editing:
                collector.was_edited(self._template)
