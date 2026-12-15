from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox

from application import Application
from model.datamodel import Datamodel
from model.settings import Settings
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.window.about.dialog import DialogAbout
from ui.window.settings.dialog import DialogSettings
from ui.window.states import DatamodelDirty


class RevertAllAction(AbstractAction):
    def __init__(self, parent: QObject | None = None):
        super().__init__(Icon.REVERT, 'Revert all changes', 'Revert all changes', parent)
        self.state_manager(DatamodelDirty())

    def _execute(self) -> None:
        Datamodel.instance.revert()


class SaveAction(AbstractAction):
    def __init__(self, parent: QObject | None = None):
        super().__init__(Icon.SAVE, 'Save all', 'Save changes to Anki', parent)
        self.state_manager(DatamodelDirty())

    def _execute(self) -> None:
        if Settings.instance.apply:
            reply = QMessageBox.question(self.parent(),
                                         'Save changes',
                                         'Save all card template changes to Anki<br/>and common block changes to file?',
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                         QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                Datamodel.instance.apply()
        else:
            QMessageBox.information(self.parent(),
                                    'Save changes',
                                    'The <b>can save</b> settings is not enabled, nothing will be saved',
                                    QMessageBox.StandardButton.Ok)


class SettingsAction(AbstractAction):
    def __init__(self, parent: QObject | None = None):
        super().__init__(Icon.SETTINGS, 'Settings', 'Change settings', parent)

    def _execute(self) -> None:
        DialogSettings(self.parent()).exec()


class AboutAction(AbstractAction):
    def __init__(self, parent: QObject | None = None):
        super().__init__(Icon.ABOUT, 'About', 'About ' + Application.instance.name, parent)

    def _execute(self) -> None:
        DialogAbout().exec()


