from PySide6 import QtCore
from PySide6.QtWidgets import QWidget

from ui.model.mode import ViewMode
from ui.widgets.multi_editor_tab.tab import MultiEditorTab


class AbstractTab(QWidget):
    message = QtCore.Signal(str)
    chars = QtCore.Signal(int)
    diffs = QtCore.Signal(int)

    def __init__(self, mode: ViewMode, parent: QWidget | None = None):
        super().__init__(parent)
        self._editors = MultiEditorTab(self)
        self._mode = mode

    @property
    def mode(self) -> ViewMode:
        return self._mode

    @mode.setter
    def mode(self, mode: ViewMode) -> None:
        self._mode = mode
        self._editors.set_tabs_mode(mode)
        self._set_editor_state()
        self.update_status_bar()

    def _set_editor_state(self) -> None:
        pass

    def update_status_bar(self) -> None:
        if self.isVisible():
            self.message.emit('')
            self.chars.emit(0)
            self.diffs.emit(0)
