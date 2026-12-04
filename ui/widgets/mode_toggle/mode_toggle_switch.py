from PySide6 import QtCore
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QWidget, QLabel, QHBoxLayout, QSizePolicy

from ui.model.mode import ViewMode
from ui.widgets.mode_toggle.toggle_switch import ToggleSwitch


class ModeToggleSwitch(QWidget):
    mode_changed = QtCore.Signal(ViewMode)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
        self._toggle = ToggleSwitch()
        self._toggle.setFixedSize(36, 20)
        self._toggle.knob_colour = QColor('#000000')
        self._toggle.setToolTip('Toggle mode')
        self._toggle.setStatusTip('Toggle between contents or diffs')
        self._toggle.toggled.connect(lambda b: self.mode_changed.emit(ViewMode.DIFFS if b else ViewMode.CONTENT))

        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel('Content'))
        layout.addWidget(self._toggle)
        layout.addWidget(QLabel('Diffs'))
        self.setLayout(layout)

    # ------------------------------------------------------------------
    # properties
    # ------------------------------------------------------------------
    @property
    def mode(self) -> ViewMode:
        return ViewMode.DIFFS if self._toggle.isChecked() else ViewMode.CONTENT

    @mode.setter
    def mode(self, mode: ViewMode) -> None:
        self._toggle.setChecked(mode == ViewMode.DIFFS)

    def toggle(self) -> None:
        self._toggle.toggle()
