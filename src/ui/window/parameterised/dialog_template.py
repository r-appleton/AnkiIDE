from PySide6.QtCore import QObject
from PySide6.QtWidgets import QDialog, QGridLayout, QDialogButtonBox, QLabel, QLineEdit, QMessageBox, QComboBox

from model.anki.note import NoteType
from model.anki.template import CardTemplate
from model.dataloaders.local import LocalDataLoader
from model.datamodel import Datamodel
from ui.widgets.treeview.treeview import TreeView


class DialogTemplate(QDialog):
    def __init__(self, treeview: TreeView, parent: QObject | None = None):
        super().__init__(parent)
        self.setWindowTitle('New Card Template')
        self.resize(300, 100)
        self._name = QLineEdit()

        self._models = QComboBox()
        self._models.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        for model in Datamodel.instance.collection.data:
            self._models.addItem(model.name, model)
        if treeview.selected is not None:
            self._models.setCurrentText(treeview.selected.name)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QGridLayout()
        layout.addWidget(QLabel('Note type'), 0, 0)
        layout.addWidget(self._models, 0, 1)
        layout.addWidget(QLabel('Name'), 1, 0)
        layout.addWidget(self._name, 1, 1)
        layout.addWidget(buttons, 2, 0, 1, 2)
        layout.setColumnStretch(0, 0)
        layout.setColumnStretch(1, 1)
        self.setLayout(layout)

    def accept(self) -> None:
        super().accept()

        if self._models.currentData() is not None:
            model = None
            for m in Datamodel.instance.parameterised.data:
                if self._models.currentData() == m:
                    model = m
                    break

            if model is None:
                # the selected note type was not previously parameterised
                model = NoteType(self._models.currentText(), LocalDataLoader.instance, True)
                Datamodel.instance.parameterised.data.append(model)

            # the new template name must be unique within the note type
            if self._name.text() in [t.name for t in model.templates]:
                QMessageBox.information(self.parent(), 'New Template', f'{self._name.text()} already exists')
            else:
                with Datamodel.instance.parameterised.collector as collector:
                    # only add to data store: file is created when all data is saved
                    template = CardTemplate(model, self._name.text(), None, None, True)
                    model.templates.append(template)
                    collector.was_added(template)
