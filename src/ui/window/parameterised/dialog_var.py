import logging

from PySide6.QtWidgets import QDialog, QGridLayout, QDialogButtonBox, QLabel, QLineEdit, QWidget

from model.datamodel import Datamodel
from model.variable import Variable
from ui.widgets.var_editor import VariableEditor


class DialogVariable(QDialog):
    def __init__(self, editor: VariableEditor, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle('New Parameter')
        self.resize(300, 100)
        self._editor = editor
        self._name = QLineEdit()
        self._value = QLineEdit()
        self._mapping = QLineEdit()

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QGridLayout()
        layout.addWidget(QLabel('Name'), 0, 0)
        layout.addWidget(self._name, 0, 1)
        layout.addWidget(QLabel('Value'), 1, 0)
        layout.addWidget(self._value, 1, 1)
        layout.addWidget(buttons, 2, 0, 1, 2)
        layout.setColumnStretch(0, 0)
        layout.setColumnStretch(1, 1)
        self.setLayout(layout)

    def accept(self) -> None:
        super().accept()
        if self._editor.data is not None:
            with Datamodel.instance.parameterised.collector as collector:
                logging.debug(f'adding variable: {self._name.text()} = {self._value.text()}')
                self._editor.data.variables.append(Variable(self._name.text(), self._value.text(), True))
                collector.was_edited(self._editor.data)
