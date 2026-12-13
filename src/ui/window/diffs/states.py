from ui.abstract_action import AbstractStateManager
from ui.widgets.listview_files import FilesListView


class IsNewFile(AbstractStateManager):
    def __init__(self, listview: FilesListView):
        super().__init__()
        self._listview = listview
        self._listview.selectionModel().selectionChanged.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._listview.selected is not None and self._listview.selected.new


class IsDeletedFile(AbstractStateManager):
    def __init__(self, listview: FilesListView):
        super().__init__()
        self._listview = listview
        self._listview.selectionModel().selectionChanged.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return self._listview.selected is not None and self._listview.selected.deleted
