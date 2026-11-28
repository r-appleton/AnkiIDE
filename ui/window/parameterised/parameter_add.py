from PySide6.QtCore import QObject

from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.widgets.treeview.states import TreeViewSelectedIsTemplate, TreeViewHasData
from ui.widgets.treeview.treeview import TreeView
from ui.window.parameterised.dialog import DialogParameter
from ui.widgets.parameditor.editor import ParameterEditor


class NewParameterAction(AbstractAction):
    def __init__(self, table: ParameterEditor, treeview: TreeView, editors: MultiEditorTab,
                 parent: QObject | None = None):
        super().__init__(Icon.PARAMETER, 'Add parameter', 'Add new parameter', parent)
        selected = EditorTabIsSelected(editors, ['Parameters'])
        # TBD: check ContentMode working: replace TreeViewSelectedIsTemplate with new Not(TemplateHasParameters) state
        self.state_manager(And([selected, TreeViewSelectedIsTemplate(treeview), TreeViewHasData(table),
                                ContentMode(editors)]))
        self.visibility_manager(selected)
        self._table = table
        self._treeview = treeview

    def _execute(self) -> None:
        DialogParameter(self._table, self.parent()).exec()
