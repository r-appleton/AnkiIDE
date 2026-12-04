from typing_extensions import TypeVar

from model.anki.note import NoteType
from model.anki.template import CardTemplate
from ui.abstract_action import AbstractStateManager
from ui.widgets.parameditor.editor import ParameterEditor
from ui.widgets.treeview.treeview import TreeView

T = TypeVar('T')


class ItemIsSelected(AbstractStateManager):
    def __init__(self, treeview: TreeView):
        super().__init__()
        self._treeview = treeview
        self._treeview.selection.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._treeview.selected is not None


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
        self._editor.selectionModel().currentChanged.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._editor.selected is not None
