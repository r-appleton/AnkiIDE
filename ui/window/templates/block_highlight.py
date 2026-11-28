from PySide6.QtCore import QObject

from model.datamodel import Datamodel
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.texteditor.states import HasText
from ui.functions import select_object
from ui.widgets.multi_editor_tab.highlights import Highlight
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.window.templates.states import SideContainsBlock


class BlockHighlightAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.HIGHLIGHT, 'Highlight block', 'Highlight common block', parent)
        selectd = EditorTabIsSelected(editors, ['Front', 'Back'])
        self.state_manager(And([selectd, ContentMode(editors), HasText(editors), SideContainsBlock(editors)]))
        self.visibility_manager(selectd)
        self.setCheckable(True)
        self._editors = editors
        self._highlight = None
        self.toggled.connect(self._toggled)

    def _toggled(self, checked: bool) -> None:
        if checked:
            include = select_object(self.parent(), Datamodel.instance.includes.data, 'Highlight Common Block',
                                    'Common Block')
            if include is not None:
                self._editors.highlights.remove(self._highlight)
                self._highlight = self._editors.highlights.append(Highlight(include))
            else:
                self.setChecked(False)
        else:
            self._editors.highlights.remove(self._highlight)
            self._highlight = None
