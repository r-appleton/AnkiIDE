from typing import cast

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox

from model.datamodel import Datamodel
from model.anki.side import CardTemplateSide
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.texteditor.editor import TextEditor
from ui.widgets.texteditor.states import HasText
from ui.functions import select_object
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.window.templates.states import SideContainsBlock


class DeleteBlockContentsAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Remove block contents', 'Remove common block contents', parent)
        selectd = EditorTabIsSelected(editors, ['Front', 'Back'])
        self.state_manager(And([selectd, ContentMode(editors), HasText(editors), SideContainsBlock(editors)]))
        self.visibility_manager(selectd)
        self._editors = editors

    def _execute(self) -> None:
        side = cast(CardTemplateSide, self._editors.editor.data)
        includes = [include for include in Datamodel.instance.includes.data if side.contains(include)]
        if len(includes) == 0:
            msg = 'Card template uses no common blocks'
            QMessageBox.information(self.parent(), 'Remove common block contents', msg)
            include = None
        elif len(includes) == 1:
            include = includes[0]
        else:
            include = select_object(self.parent(), includes, 'Remove common block contents', 'Common Block')

        if include is not None:
            editor = cast(TextEditor, self._editors.editor)
            # select frist block after the current cursor position
            cursor = editor.textCursor()
            start, end = CardTemplateSide.get_block_position(editor.toPlainText(), include, cursor.position())
            # if the block was not found try again from the start of the document
            if start == -1:
                start, end = CardTemplateSide.get_block_position(editor.toPlainText(), include, 0)

            if start == -1:
                msg = f'The {include.start_marker} marker was not found'
                QMessageBox.information(self.parent(), 'Remove common block contents', msg)
            elif end == -1:
                msg = f'The {include.end_marker} marker was not found'
                QMessageBox.information(self.parent(), 'Remove common block contents', msg)
            else:
                start, end, whitespace = include.adjust_to_block_contents(editor.toPlainText(), start, end)
                selection = editor.select(start, end)
                selection.replace_selected_text(whitespace)
