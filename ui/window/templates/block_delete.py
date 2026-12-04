from typing import cast

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox

from model.datamodel import Datamodel
from model.files.include import Include
from model.settings import Settings
from model.anki.side import CardTemplateSide
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.multi_editor_tab.highlight_role import HighlightRole
from ui.widgets.texteditor.editor import TextEditor
from ui.widgets.texteditor.selection import EditorSelection
from ui.widgets.texteditor.states import HasText
from ui.functions import select_object
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.window.templates.states import SideContainsBlock


class BlockDeleteAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Remove block', 'Remove common block', parent)
        selectd = EditorTabIsSelected(editors, ['Front', 'Back'])
        self.state_manager(And([selectd, ContentMode(editors), HasText(editors), SideContainsBlock(editors)]))
        self.visibility_manager(selectd)
        self._editors = editors

    def _execute(self) -> None:
        side = cast(CardTemplateSide, self._editors.editor.data)
        includes = [include for include in Datamodel.instance.includes.data if side.contains(include)]
        if len(includes) == 0:
            QMessageBox.information(self.parent(), 'Delete Common Block', 'Card template uses no common blocks')
            include = None
        elif len(includes) == 1:
            include = includes[0]
        else:
            include = select_object(self.parent(), includes, 'Delete Common Block', 'Common Block')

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
                QMessageBox.information(self.parent(), 'Delete Common Block', msg)
            elif end == -1:
                msg = f'The {include.end_marker} marker was not found'
                QMessageBox.information(self.parent(), 'Delete Common Block', msg)
            else:
                selection = editor.select(start, end)

                if Settings.instance.auto_delete_include_removal:
                    selection.remove_selected_text()
                else:
                    selection.highlight(HighlightRole.INCLUDE)
                    self._delete_with_confirmation(include, selection)

    def _delete_with_confirmation(self, include: Include, selection: EditorSelection) -> None:
        msg = QMessageBox(self.parent())
        msg.setModal(False)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle('Delete Common Block')
        msg.setText(f'Delete {include}')
        yes = msg.addButton(QMessageBox.StandardButton.Yes)
        msg.addButton(QMessageBox.StandardButton.No)
        msg.buttonClicked.connect(lambda btn: self._perform_text_deletion(btn == yes, selection))
        msg.show()

    def _perform_text_deletion(self, delete: bool, selection: EditorSelection) -> None:
        if delete:
            selection.remove_selected_text()
        editor = cast(TextEditor, self._editors.editor)
        editor.clear_highlights()
