from typing import cast

from PySide6.QtWidgets import QDialog, QGridLayout, QDialogButtonBox, QLabel, QLineEdit, QWidget

from ui.model.mode import ViewMode
from model.parameter import Parameter
from ui.widgets.parameditor.model import ParameterModel
from ui.widgets.parameditor.editor import ParameterEditor


class DialogParameter(QDialog):
    def __init__(self, editor: ParameterEditor, parent: QWidget | None = None):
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
        layout.addWidget(QLabel('Mapping'), 2, 0)
        layout.addWidget(self._mapping, 2, 1)
        layout.addWidget(buttons, 3, 0, 1, 2)
        layout.setColumnStretch(0, 0)
        layout.setColumnStretch(1, 1)
        self.setLayout(layout)

        # ensure that all parameters at the same level have the same name
        if self._editor.selected is None:
            self._set_new_param_name(self._editor.data.parameters)
        else:
            self._set_new_param_name(self._editor.selected.data()[0].children)

    def _set_new_param_name(self, peers: list[Parameter]) -> None:
        if len(peers) > 0:
            self._name.setText(peers[0].name)
            self._name.setEnabled(False)

    def accept(self) -> None:
        super().accept()
        model = cast(ParameterModel, self._editor.model())

        if self._editor.selected is None:
            param = Parameter(None, self._name.text(), self._value.text(), self._mapping.text())
            self._editor.data.parameters.append(param)
            model.add_parameters([param], None, ViewMode.CONTENT)
        else:
            parent = self._editor.selected.data()[0]
            param = Parameter(parent, self._name.text(), self._value.text(), self._mapping.text())
            model.add_parameters([param], self._editor.selected, ViewMode.CONTENT)
