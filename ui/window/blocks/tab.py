from PySide6.QtWidgets import QWidget

from model.datamodel import Datamodel
from model.datastores.files import FileManager
from model.files.textfile import TextFile
from ui.abstract_toolbar import AbstractToolBar
from ui.model.abstract_proxy_model import AbstractProxyModel
from ui.abstract_files_tab import AbstractFilesTab
from ui.model.card_template_sides import CardTemplateSideModel
from ui.window.blocks.actions import NewBlockAction, DeleteBlockAction, UpdateAction, IncludesStatisticsAction


class TabIncludes(AbstractFilesTab):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

    def _get_file_toolbar(self) -> AbstractToolBar:
        toolbar = AbstractToolBar()
        toolbar.addAction(NewBlockAction(self._get_datastore(), self))
        toolbar.addAction(DeleteBlockAction(self._listview, self))
        toolbar.addAction(UpdateAction(self._listview, self))
        return toolbar

    def _get_editor_toolbar(self) -> AbstractToolBar:
        toolbar = super()._get_editor_toolbar()
        toolbar.addAction(IncludesStatisticsAction(self._listview, self))
        return toolbar

    def _get_datastore(self) -> FileManager[TextFile]:
        return Datamodel.instance.includes

    def _get_treeview_model(self) -> AbstractProxyModel:
        return CardTemplateSideModel(Datamodel.instance.collection, lambda x: self._contains(x))

    def _contains(self, side) -> bool:
        return False if self._listview.selected is None else side.contains(self._listview.selected)
