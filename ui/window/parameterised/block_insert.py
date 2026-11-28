from typing import cast

from PySide6.QtCore import QObject

from model.datamodel import Datamodel
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.texteditor.editor import TextEditor
from ui.functions import select_object
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode, HasData
from ui.widgets.multi_editor_tab.tab import MultiEditorTab


class InsertBlockMarkersAction(AbstractAction):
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
            whitespace = ' ' * indent if indent > 0 else ''
            text = f'{include.start_marker}\n{whitespace}{include.end_marker}'
            editor.insertPlainText(text)
