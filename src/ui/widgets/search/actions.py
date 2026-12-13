from PySide6.QtCore import QObject
from PySide6.QtWidgets import QInputDialog

from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.widgets.search.search import SearchBox
from ui.widgets.search.states import SearchTextExists


class ClearAction(AbstractAction):
    def __init__(self, search: SearchBox, parent: QObject | None = None):
        super().__init__(Icon.RUBBER, 'Clear search', 'Clear search text', parent)
        self.state_manager(SearchTextExists(search))
        self._search = search

    def _execute(self) -> None:
        if self._search.text != '':
            self._search.text = ''


class ReplaceAction(AbstractAction):
    def __init__(self, search: SearchBox, parent: QObject | None = None):
        super().__init__(Icon.REPLACE, 'Replace', 'Replace all instances of search text', parent)
        self.state_manager(SearchTextExists(search))
        self._search = search

    def _execute(self) -> None:
        text, ok = QInputDialog.getText(self.parent(), 'Replace text', 'Replacement text')
        if ok:
            self._search.replace.emit((self._search.text, text))
            self._search.text = text
