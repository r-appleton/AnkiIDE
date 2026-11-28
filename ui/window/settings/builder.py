from typing import Sequence

from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QGridLayout, QLabel, QLineEdit, QCheckBox, QWidget, QComboBox, QSizePolicy

from model.settings import Settings
from ui.window.settings.colour_picker import ColourPicker


class GridLayoutBuilder:
    def __init__(self):
        self._row = 0
        self._col = 0
        self._layout = QGridLayout()
        self._layout.setColumnStretch(self._col, 0)
        self._layout.setColumnStretch(self._col + 1, 0)
        self._layout.setColumnStretch(self._col + 2, 1)

    def new_row(self, offset: int = 1) -> None:
        self._row += offset

    def new_column(self, offset: int = 3) -> None:
        self._row = 0
        self._col = self._col + offset
        self._layout.setColumnStretch(self._col, 0)
        self._layout.setColumnStretch(self._col + 1, 0)
        self._layout.setColumnStretch(self._col + 2, 1)

    def add_lable(self, lable: str, span: int = 1) -> None:
        self._layout.addWidget(QLabel(lable), self._row, self._col, 1, span)
        self._row += 1

    def add_boolean(self, lable: str | None, propname: str) -> None:
        col = self._col
        if lable is not None:
            self._layout.addWidget(QLabel(lable), self._row, col)
            col += 1
        self._layout.addWidget(self._checkbox(propname), self._row, col)
        self._row += 1

    def add_text(self, lable: str | None, propname: str, span: int = 2) -> None:
        col = self._col
        if lable is not None:
            self._layout.addWidget(QLabel(lable), self._row, col)
            col += 1
        self._layout.addWidget(self._line_edit(propname), self._row, col, 1, span)
        self._row += 1

    def add_int(self, lable: str | None, propname: str) -> None:
        edit = QLineEdit()
        edit.setValidator(QIntValidator())
        edit.setMinimumWidth(30)
        edit.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
        edit.setText(str(getattr(Settings.instance, propname)))
        edit.textChanged.connect(lambda s: setattr(Settings.instance, propname, 0 if s == '' else int(s)))

        col = self._col
        if lable is not None:
            self._layout.addWidget(QLabel(lable), self._row, col)
            col += 1
        self._layout.addWidget(edit, self._row, col, 1, 2)
        self._row += 1

    def add_colour(self, lable: str | None, propname: str, span: int = 1) -> None:
        col = self._col
        if lable is not None:
            self._layout.addWidget(QLabel(lable), self._row, col)
            col += 1
        self._layout.addWidget(self._colour_picker(propname), self._row, col, 1, span)
        self._row += 1

    def add_combobox(self, lable: str | None, propname: str, choices: Sequence[str], span: int = 1) -> None:
        col = self._col
        if lable is not None:
            self._layout.addWidget(QLabel(lable), self._row, col)
            col += 1
        self._layout.addWidget(self._combobox(propname, choices), self._row, col, 1, span)
        self._row += 1

    @staticmethod
    def _line_edit(propname: str) -> QLineEdit:
        edit = QLineEdit()
        edit.setText(getattr(Settings.instance, propname))
        edit.textChanged.connect(lambda s: setattr(Settings.instance, propname, s))
        return edit

    @staticmethod
    def _checkbox(propname: str) -> QCheckBox:
        cb = QCheckBox()
        cb.setChecked(getattr(Settings.instance, propname))
        cb.toggled.connect(lambda b: setattr(Settings.instance, propname, b))
        return cb

    @staticmethod
    def _combobox(propname: str, choices: Sequence[str]) -> QComboBox:
        combobox = QComboBox()
        combobox.addItems(choices)
        combobox.setCurrentText(getattr(Settings.instance, propname))
        combobox.currentTextChanged.connect(lambda s: setattr(Settings.instance, propname, s))
        return combobox

    @staticmethod
    def _colour_picker(propname: str) -> QWidget:
        picker = ColourPicker()
        picker.selected = getattr(Settings.instance, propname)
        picker.selected_changed.connect(lambda c: setattr(Settings.instance, propname, c))
        return picker

    def build(self) -> QWidget:
        self.new_row()
        self._layout.setRowStretch(self._row, 1)

        widget = QWidget()
        widget.setLayout(self._layout)
        return widget
