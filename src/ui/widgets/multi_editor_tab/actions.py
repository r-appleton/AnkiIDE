from PySide6.QtCore import QObject

from model.datamodel import Datamodel
from model.editable import Editable
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.multi_editor_tab.states import HasData, CanRevert
from ui.widgets.multi_editor_tab.tab import MultiEditorTab


class RevertAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.REVERT, 'Revert edits', 'Revert all changes to editor content', parent)
        self.state_manager(And([HasData(editors), CanRevert(editors)]))
        self._editors = editors

    def _execute(self) -> None:
        if isinstance(self._editors.editor.data, Editable) and self._editors.editor.data.deleted:
            datastore = Datamodel.instance.datastore(self._editors.editor.data)
            datastore.recover(self._editors.editor.data)
        elif self._editors.editor.data.dirty:
            with Datamodel.instance.datastore(self._editors.editor.data).collector as collector:
                if self._editors.editor.data.revert():
                    collector.was_edited(self._editors.editor.data)
