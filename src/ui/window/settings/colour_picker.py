from PySide6 import QtCore
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QWidget, QSizePolicy, QHBoxLayout, QColorDialog, QPushButton

from ui.icon import Icon
from ui.window.settings.clickable_label import ClickableLabel

HEIGHT = 20


class ColourPicker(QWidget):
    selected_changed = QtCore.Signal(QColor)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._selected = None
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)

        self._lable = ClickableLabel()
        self._lable.setMargin(0)
        self._lable.setFixedHeight(HEIGHT)
        self._lable.setMinimumWidth(50)
        self._lable.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
        self._set_lable_colour()
        self._lable.clicked.connect(self._pick_colour)

        self._button = QPushButton()
        self._button.setMinimumWidth(5)
        self._button.setFixedSize(HEIGHT, HEIGHT)
        self._button.setIcon(Icon.COMOBO_DOWN.icon)
        self._button.clicked.connect(self._pick_colour)
        self._set_button_colour()

        layout = QHBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._lable)
        layout.addWidget(self._button)
        self.setLayout(layout)

    def _set_lable_colour(self) -> None:
        if self._selected is not None:
            self._lable.setStyleSheet("""
                QLabel {{
                    margin: 0px;
                    padding: 0;
                    border: none;
                    background-color: {0};
                    border-radius: 0px;
                }}
            """.format(self._selected.name()))

    def _set_button_colour(self) -> None:
        if self._selected is not None:
            self._button.setStyleSheet("""
                QPushButton {{
                    margin: 0px;
                    padding: 0;
                    border: none;
                    background: {0};
                    border-radius: 0px;
                }}
            """.format(self._selected.name()))

    def _pick_colour(self) -> None:
        colour = QColorDialog.getColor(self._selected, self, "Choose a colour")
        if colour.isValid():  # False if the user cancels
            self.selected = colour

    @property
    def selected(self) -> QColor:
        return self._selected

    @selected.setter
    def selected(self, colour: QColor) -> None:
        if self._selected != colour:
            self._selected = colour
            self.selected_changed.emit(colour)
            self._set_lable_colour()
            self._set_button_colour()
