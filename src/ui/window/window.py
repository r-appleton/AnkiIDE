import sys

from PySide6 import QtCore
from PySide6.QtCore import QSize
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget, QLabel, QWidget, QMessageBox

from model.datamodel import Datamodel
from model.settings import APPNAME
from ui.abstract_toolbar import AbstractToolBar
from ui.widgets.texteditor.lsp.manager import LspManager
from ui.window.parameterised.tab import TabParameterised
from ui.window.actions import SaveAction, RevertAllAction, SettingsAction, AboutAction
from ui.window.files.tab_scripts import TabScripts
from ui.window.files.tab_stylesheets import TabStylesheets
from ui.window.templates.tab import TabCards
from ui.window.diffs.tab import TabDiffs
from ui.icon import Icon
from ui.window.blocks.tab import TabIncludes
from ui.theme import ThemeManager


class AnkiIdeMainWindow(QMainWindow):
    settings = QtCore.Signal(bool)

    @staticmethod
    def init() -> tuple[QApplication, QMainWindow]:
        app = QApplication(sys.argv)
        LspManager('./resources/bin/', './resources/bin/')
        ThemeManager()
        window = AnkiIdeMainWindow()
        return app, window

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APPNAME)
        self.setMinimumSize(QSize(900, 600))
        self.settings.connect(ThemeManager.instance.settings_changed)
        self.settings.connect(self._register_files_with_lsp)

        # toolbar
        toolbar = AbstractToolBar()
        toolbar.add_spacer()
        toolbar.addAction(RevertAllAction(self))
        toolbar.addAction(SaveAction(self))
        toolbar.addSeparator()
        toolbar.addAction(SettingsAction(self))
        toolbar.addAction(AboutAction(self))
        self.addToolBar(toolbar)

        # statusbar
        selected = self._add_statusbar_area()
        chars = self._add_statusbar_area()
        diffs = self._add_statusbar_area()

        # set the central content of the window
        self._tabs = QTabWidget()
        self._add_tab(TabCards, Icon.CARDS, 'Card Templates', selected, chars, diffs)
        self._add_tab(TabParameterised, Icon.EXTENSION, 'Parameterised Templates', selected, chars, diffs)
        self._add_tab(TabIncludes, Icon.BLOCKS, 'Common Blocks', selected, chars, diffs)
        self._add_tab(TabStylesheets, Icon.CSS, 'Stylesheets', selected, chars, diffs)
        self._add_tab(TabScripts, Icon.JAVASCRIPT, 'Scripts', selected, chars, diffs)
        self._add_tab(TabDiffs, Icon.COMPARE, 'Changes', selected, chars, diffs)
        self.setCentralWidget(self._tabs)

        # noinspection PyUnresolvedReferences
        self._tabs.currentChanged.connect(lambda index: self._tabs.widget(index).update_status_bar())

        # register javascript and css files with lsp so that cross-file autocomplete works
        self._register_files_with_lsp()

    @staticmethod
    def _register_files_with_lsp() -> None:
        # lsp requires significant resources, so if not required do not start it
        if LspManager.is_lsp_required():
            LspManager.instance.run()
            for datastore in [Datamodel.instance.includes, Datamodel.instance.stylesheets, Datamodel.instance.scripts]:
                for file in datastore.data:
                    filename = LspManager.lsp_name(file)
                    if not LspManager.instance.is_registered(filename):
                        LspManager.instance.register_buffer(filename, file.language, file.contents())

    def _add_tab(self, cls: type(QWidget), icon: Icon, name: str, selected: QLabel, chars: QLabel,
                 diffs: QLabel) -> None:
        tab = cls(self)
        i = self._tabs.addTab(tab, icon.icon, name)
        ThemeManager.instance.register(icon, lambda ikon: self._tabs.setTabIcon(i, ikon))
        tab.message.connect(lambda s: selected.setText(s) if s is not None else '')
        tab.chars.connect(lambda n: chars.setText(f'{n} chars' if n > 0 else ''))
        tab.diffs.connect(lambda n: diffs.setText(f'{n} diffs' if n > 0 else ''))

    def _add_statusbar_area(self) -> QLabel:
        lable = QLabel('')
        lable.setContentsMargins(5, 1, 5, 1)
        self.statusBar().addPermanentWidget(lable, 0)
        return lable

    def closeEvent(self, event: QCloseEvent) -> None:
        if Datamodel.instance.dirty:
            reply = QMessageBox.question(self.parent(),
                                         'Close Anki IDE',
                                         'There are unsaved changes<br/>Discard unsaved changes and close Anki IDE?',
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                         QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return

        LspManager.instance.shutdown()
        super().closeEvent(event)