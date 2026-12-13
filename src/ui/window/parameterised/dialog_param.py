from PySide6.QtWidgets import QDialog, QGridLayout, QDialogButtonBox, QLabel, QLineEdit, QWidget

from model.datamodel import Datamodel
from model.parameter import Parameter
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

        with Datamodel.instance.parameterised.collector as collector:
            if self._editor.selected is None:
                param = Parameter(None, self._name.text(), self._value.text(), self._mapping.text(), True)
                self._editor.data.parameters.append(param)
            else:
                parent = self._editor.selected.data()[0]
                param = Parameter(parent, self._name.text(), self._value.text(), self._mapping.text(), True)
                param.add_peer_level_copies()
            collector.was_edited(self._editor.data)
