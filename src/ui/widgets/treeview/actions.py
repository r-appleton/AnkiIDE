from PySide6.QtCore import QObject
from PySide6.QtWidgets import QTreeView

from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.widgets.treeview.states import TreeViewHasData, TreeViewItemSelected


class ToggleExpandAction(AbstractAction):
    def __init__(self, treeview: QTreeView, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.TREEVIEW_EXPAND, 'Expand/collapse selected', 'Toggle expansion of selected item', parent)
        selected = EditorTabIsSelected(editors, ['Parameters', 'Uses'])
        self.state_manager(And([selected, TreeViewHasData(treeview), TreeViewItemSelected(treeview)]))
        self.visibility_manager(selected)
        self._treeview = treeview

    def _execute(self) -> None:
        index = self._treeview.currentIndex()
        if self._treeview.isExpanded(index):
            self._treeview.collapse(index)
        else:
            self._treeview.expandRecursively(index)


class ExpandAllAction(AbstractAction):
    def __init__(self, treeview: QTreeView, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.TREEVIEW_EXPAND_ALL, 'Expand all', 'Expand all items', parent, treeview.expandAll)
        selected = EditorTabIsSelected(editors, ['Parameters', 'Uses'])
        self.state_manager(And([selected, TreeViewHasData(treeview)]))
        self.visibility_manager(selected)


class CollapseAllAction(AbstractAction):
    def __init__(self, treeview: QTreeView, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.TREEVIEW_COLLAPSE, 'Collapse all', 'Collapse all parameters', parent,
                         treeview.collapseAll)
        selected = EditorTabIsSelected(editors, ['Parameters', 'Uses'])
        self.state_manager(And([selected, TreeViewHasData(treeview)]))
        self.visibility_manager(selected)
