from model.datamodel import Datamodel
from ui.abstract_action import AbstractStateManager
from ui.widgets.listview_files import FilesListView


class FileIsUnused(AbstractStateManager):
    def __init__(self, listview: FilesListView):
        super().__init__()
        self._listview = listview
        self._listview.selection.connect(lambda: setattr(self, 'state', self._get_state()))
        self.state = self._get_state()

    def _get_state(self) -> bool:
        return not self._file_is_used()

    def _file_is_used(self) -> bool:
        file = self._listview.selected
        if file is not None:
            # search styling and card templates
            for collection in [Datamodel.instance.collection, Datamodel.instance.parameterised]:
                if len(collection.find(file.filename)) > 0:
                    return True

            # search other text files
            for manager in [Datamodel.instance.includes, Datamodel.instance.stylesheets, Datamodel.instance.scripts]:
                files = manager.find(file.filename)
                if len(files) > 1:
                    return True
                elif len(files) == 1 and files[0].filename != file.filename:
                    return True
        return False
