from model.datamodel import Datamodel
from ui.abstract_action import AbstractStateManager
from ui.widgets.listview_files import FilesListView


class IncludeIsUnused(AbstractStateManager):
    def __init__(self, listview: FilesListView):
        super().__init__()
        self._listview = listview
        self._listview.selection.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        include = self._listview.selected
        if include is not None:
            uses = len(Datamodel.instance.collection.uses(include))
            uses += len(Datamodel.instance.parameterised.uses(include))
            return uses == 0
        return False
