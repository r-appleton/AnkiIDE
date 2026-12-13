from PySide6.QtWidgets import QWidget

from model.datamodel import Datamodel
from model.text import EditableText
from model.datastores.files import FileManager
from model.anki.note import NoteType
from model.anki.template import CardTemplate
from model.files.textfile import TextFile
from ui.abstract_toolbar import AbstractToolBar
from ui.model.abstract_proxy_model import AbstractProxyModel
from ui.abstract_files_tab import AbstractFilesTab
from ui.window.files.actions import NewFileAction, DeleteFileAction
from ui.window.files.model import FileUsageModel


class TabStylesheets(AbstractFilesTab):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

    def _get_file_toolbar(self) -> AbstractToolBar:
        toolbar = AbstractToolBar()
        toolbar.addAction(NewFileAction(self._get_datastore(), 'stylesheet', self))
        toolbar.addAction(DeleteFileAction(self._listview, 'stylesheet', self))
        return toolbar

    def _get_datastore(self) -> FileManager[TextFile]:
        return Datamodel.instance.stylesheets

    def _get_treeview_model(self) -> AbstractProxyModel[CardTemplate, NoteType]:
        model = FileUsageModel(lambda x: self._contains(x))
        for datastore in Datamodel.instance.datastores:
            model.add_datastore(datastore)
        return model

    def _contains(self, item: CardTemplate | EditableText) -> bool:
        if self._listview.selected is None or item is None:
            return False
        elif isinstance(item, CardTemplate):
            return self._contains(item.front) or self._contains(item.back)
        else:
            return self._listview.selected.filename in item.contents()
