import logging

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox

from model.template import CardTemplate
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.widgets.treeview.states import TreeViewHasData
from ui.widgets.treeview.treeview import TreeView
from ui.widgets.parameditor.editor import ParameterEditor
from ui.window.parameterised.states import ParameterIsSelected


class DeleteParameterAction(AbstractAction):
    def __init__(self, table: ParameterEditor, treeview: TreeView, editors: MultiEditorTab,
                 parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete parameter', 'Delete parameter', parent)
        selected = EditorTabIsSelected(editors, ['Parameters'])
        self.state_manager(And([selected, TreeViewHasData(table), ParameterIsSelected(table), ContentMode(editors)]))
        self.visibility_manager(selected)
        self._table = table
        self._treeview = treeview

    def _execute(self) -> None:
        template = self._treeview.selected
        if isinstance(template, CardTemplate):
            item = self._table.selected
            param = item.data()[0]
            reply = QMessageBox.question(None,
                                         'Delete Parameter',
                                         f'Delete {param}?',
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                         QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                if item.parent() is None:
                    logging.debug(f'deleting top level parameter {param}')
                    template.parameters.remove(param)
                    self._table.model().removeRow(item.row())
                else:
                    logging.debug(f'deleting {param} from {item.parent()}')
                    item.parent().data()[0].children.remove(param)
                    item.parent().removeRow(item.row())

