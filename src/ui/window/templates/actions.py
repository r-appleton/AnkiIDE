from typing import cast

from PySide6.QtCore import QObject

from model.datamodel import Datamodel
from model.datastores.collection import Collection
from ui.abstract_action import AbstractAction, AbstractStatisticsAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.texteditor.editor import TextEditor
from ui.widgets.texteditor.states import HasText
from ui.functions import select_object
from ui.widgets.multi_editor_tab.highlights import Highlight
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode, HasData
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.window.templates.states import SideContainsBlock


class BlockInsertAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_INSERT, 'Insert block', 'Insert common block', parent)
        selected = EditorTabIsSelected(editors, ['Front', 'Back'])
        self.state_manager(And([selected, ContentMode(editors), HasData(editors)]))
        self.visibility_manager(selected)
        self._editors = editors

    def _execute(self) -> None:
        include = select_object(self.parent(), Datamodel.instance.includes.data, 'Insert Common Block', 'Common Block')
        if include is not None:
            editor = cast(TextEditor, self._editors.editor)
            indent = editor.textCursor().positionInBlock()
            editor.insertPlainText(include.shared_block(indent).strip())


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


class CardTemplateStatisticsAction(AbstractStatisticsAction):
    def __init__(self, collection: Collection, parent: QObject | None = None):
        super().__init__('Display card template statistics', parent)
        self._collection = collection

    def _stats(self) -> str:
        data = self._collection.stats(Datamodel.instance.includes.data)
        s = [
            f'    Note types:                  {data.total_models}',
            f'    Card templates - total:      {data.total_templates}',
            f'    Card templates - not saved:  {data.changed_templates}',
            '',
            f'    Common block uses - total:   {data.total_injections}',
            f'    Common block uses - new:     {data.new_injections}',
            f'    Common block uses - deleted: {data.deleted_injections}'
        ]
        return '\n'.join(s)
