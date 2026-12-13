from typing import Callable

from PySide6.QtCore import QObject
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMessageBox

from ui.icon import Icon
from ui.states import AbstractStateManager
from ui.theme import ThemeManager
from ui.functions import monospaced_font


class AbstractAction(QAction):
    def __init__(self, icon: Icon, text: str, tip: str, parent: QObject | None = None,
                 callback: Callable[[], None] = None):
        super().__init__(icon.icon, text, parent)
        ThemeManager.instance.register(icon, self.setIcon)
        self._enabled_state_manager = None
        self._visible_state_manager = None
        self.setStatusTip(tip)
        self.triggered.connect(callback if callback is not None else self._execute)

    def state_manager(self, manager: AbstractStateManager) -> None:
        self._enabled_state_manager = manager
        self.setEnabled(manager.state)
        manager.state_changed.connect(lambda: self.setEnabled(self._enabled_state_manager.state))

    def visibility_manager(self, manager: AbstractStateManager) -> None:
        self._visible_state_manager = manager
        self.setVisible(manager.state)
        manager.state_changed.connect(lambda: self.setVisible(self._visible_state_manager.state))

    def _execute(self) -> None:
        pass


class AbstractStatisticsAction(AbstractAction):
    def __init__(self, tip: str, parent: QObject | None = None):
        super().__init__(Icon.STATISTICS, 'Statistics', tip, parent)

    def _execute(self) -> None:
        msg = QMessageBox(self.parent())
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle('Statistics')
        msg.setText(self._stats())
        # use monospaced font to ensure data is aligned
        msg.setFont(monospaced_font())
        msg.exec()

    def _stats(self) -> str:
        return ''
