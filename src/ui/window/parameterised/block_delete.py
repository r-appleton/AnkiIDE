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
            cursor = editor.textCursor()
            text = editor.toPlainText()

            # first test if the cursor is inside of a block
            pos1 = text.rfind('<!--', 0, cursor.position())
            pos2 = pos1 + len(include.start_marker)
            pos3 = pos1 + len(include.end_marker)
            if pos1 > -1 and pos2 > cursor.position() and text[pos1:pos2] == include.start_marker:
                # ... allowing for the cursor to be inside of a start marker
                start = pos1
                end = text.find(include.end_marker, start)
                if end != -1:
                    end += len(include.end_marker)
            elif pos1 > -1 and pos3 > cursor.position() and text[pos1:pos3] == include.end_marker:
                # ... or for the cursor to be inside of an end marker
                start = text.rfind(include.start_marker, 0, pos3)
                end = pos3
            else:
                start = text.rfind(include.start_marker, 0, cursor.position())
                end = -1 if start == -1 else text.find(include.end_marker, start)

                if start != -1 and end != -1 and end > cursor.position():
                    # cursor was inside of a block
                    end += len(include.end_marker)
                else:
                    # as cursor is outside of a block select the first block after the current cursor position
                    start, end = CardTemplateSide.get_block_position(text, include, cursor.position())

                    # if a block was not found try again from the start of the document
                    if start == -1 or end == -1:
                        start, end = CardTemplateSide.get_block_position(text, include, 0)

            if start == -1:
                msg = f'The {include.start_marker} marker was not found'
                QMessageBox.information(self.parent(), 'Remove common block contents', msg)
            elif end == -1:
                msg = f'The {include.end_marker} marker was not found'
                QMessageBox.information(self.parent(), 'Remove common block contents', msg)
            else:
                selection = editor.select(start, end)
                selection.replace_selected_text(include.remove_block_contents(text, start, end))
