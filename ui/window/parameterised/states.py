from typing_extensions import TypeVar

import shiboken6
from PySide6.QtWidgets import QTableWidget

from model.anki.note import NoteType
from model.anki.template import CardTemplate
from ui.abstract_action import AbstractStateManager
from ui.widgets.parameditor.editor import ParameterEditor
from ui.widgets.treeview.treeview import TreeView
from ui.widgets.var_editor import VariableEditor

T = TypeVar('T')


class ItemIsSelected(AbstractStateManager):
    def __init__(self, treeview: TreeView):
        super().__init__()
        self._treeview = treeview
        self._treeview.selection.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._treeview.selectionModel().hasSelection()


class TypeIsSelected[T](ItemIsSelected):
    def __init__(self, treeview: TreeView, cls: type[T]):
        super().__init__(treeview)
        self._type = cls

    def _get_state(self) -> bool:
        return super()._get_state() and isinstance(self._treeview.selected, self._type)


class ModelIsSelected(TypeIsSelected[NoteType]):
    def __init__(self, treeview: TreeView):
        super().__init__(treeview, NoteType)


class TemplateIsSelected(TypeIsSelected[CardTemplate]):
    def __init__(self, treeview: TreeView):
        super().__init__(treeview, CardTemplate)


class ModelHasTemplates(ModelIsSelected):
    def __init__(self, treeview: TreeView):
        super().__init__(treeview)

    def _get_state(self) -> bool:
        return super()._get_state() and len(self._treeview.selected.templates)


class ParameterIsSelected(AbstractStateManager):
    def __init__(self, editor: ParameterEditor):
        super().__init__()
        self._editor = editor
        self._editor.data_item_changed.connect(lambda: setattr(self, 'state', self._get_state()))
        self._editor.selectionModel().selectionChanged.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._editor.selected is not None


class VariableIsSelected(AbstractStateManager):
    def __init__(self, editor: VariableEditor):
        super().__init__()
        self._editor = editor
        self._editor.data_item_changed.connect(lambda: setattr(self, 'state', self._get_state()))
        self._editor.itemSelectionChanged.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return shiboken6.isValid(self) and len(self._editor.selectedItems()) > 0


class TableHasData(AbstractStateManager):
    def __init__(self, table: QTableWidget):
        super().__init__()
        self._table = table
        self._table.model().modelReset.connect(lambda: setattr(self, 'state', self._get_state()))
        self._table.model().rowsInserted.connect(lambda: setattr(self, 'state', self._get_state()))
        self._table.model().rowsRemoved.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return shiboken6.isValid(self) and shiboken6.isValid(self._table) and self._table.model().rowCount() > 0

