from PySide6.QtCore import QSize
from PySide6.QtWidgets import QToolBar, QWidget, QSizePolicy, QTreeView

from ui.abstract_tab import AbstractTab
from ui.widgets.texteditor.actions import CopyAction, CutAction, PasteAction, RedoAction, UndoAction, HighlightAction
from ui.widgets.mode_toggle.mode_toggle_switch import ModeToggleSwitch
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.widgets.search.actions import ReplaceAction, ClearAction
from ui.widgets.search.search import SearchBox
from ui.widgets.treeview.actions import ExpandAllAction, ToggleExpandAction, CollapseAllAction


class AbstractToolBar(QToolBar):
    def __init__(self, title: str | None = None, parent: QWidget = None, editors: MultiEditorTab = None):
        super().__init__(title, parent)
        self._editors = editors
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setIconSize(QSize(16, 16))

    def add_separator(self, tabs: list[str] | None) -> None:
        action = self.addSeparator()
        if self._editors is not None and tabs is not None:
            selected = EditorTabIsSelected(self._editors, tabs)
            action.setVisible(selected.state)
            selected.state_changed.connect(action.setVisible)

    def add_spacer(self) -> None:
        spacer = QWidget(self)
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.addWidget(spacer)

    def add_mode_toggle_switch(self, tab: AbstractTab) -> None:
        toggle = ModeToggleSwitch()
        toggle.mode = tab.mode
        toggle.mode_changed.connect(lambda m: setattr(tab, 'mode', m))
        self.addWidget(toggle)

    def add_search_actions(self, propmt: str, minwidth: int, parent: QWidget | None = None) -> SearchBox:
        search = SearchBox(propmt, minwidth, parent)
        self.addWidget(search)
        self.addAction(ReplaceAction(search, parent))
        self.addAction(ClearAction(search, parent))
        return search

    def add_editor_actions(self, parent: QWidget | None = None) -> None:
        self.addAction(CutAction(self._editors, parent))
        self.addAction(CopyAction(self._editors, parent))
        self.addAction(PasteAction(self._editors, parent))
        self.addAction(UndoAction(self._editors, parent))
        self.addAction(RedoAction(self._editors, parent))
        self.add_separator(['Front', 'Back', 'Styling', 'Contents'])
        self.addAction(HighlightAction(self._editors, parent))
        self.add_separator(['Front', 'Back', 'Styling', 'Contents'])

    def add_tree_actions(self, treeview: QTreeView, parent: QWidget | None = None) -> None:
        self.addAction(ToggleExpandAction(treeview, self._editors, parent))
        self.addAction(ExpandAllAction(treeview, self._editors, parent))
        self.addAction(CollapseAllAction(treeview, self._editors, parent))
        self.add_separator(['Parameters', 'Uses'])
