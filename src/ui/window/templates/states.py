from model.datamodel import Datamodel
from model.anki.side import CardTemplateSide
from ui.widgets.multi_editor_tab.states import AbstractEditorStateManager
from ui.widgets.multi_editor_tab.tab import MultiEditorTab


class SideContainsBlock(AbstractEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _get_state(self) -> bool:
        if self._editor is not None:
            item = self._editor.data
            if item is not None and isinstance(item, CardTemplateSide):
                includes = [include for include in Datamodel.instance.includes.data if item.contains(include)]
                return len(includes) > 0
        return False
