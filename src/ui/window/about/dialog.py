import sysconfig
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QDialogButtonBox, QLabel, QWidget, QTextEdit, QFrame, \
    QTextBrowser

from application import Application
from ui.abstract_toolbar import AbstractToolBar
from ui.window.about.actions import BackAction
from ui.window.about.actions import ForwardAction, HomeAction

MSG_ABOUT = """
<p>
{0} manages common blocks shared by card templates.
<p>
{0} requires the Anki Connect addon to be installed (v6 or later).
"""


class DialogAbout(QDialog):
    @staticmethod
    def _create_html_lable(text: str) -> QWidget:
        lable = QTextEdit(text)
        lable.setReadOnly(True)
        lable.setFrameShape(QFrame.Shape.NoFrame)
        return lable

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle('About ' + Application.instance.name)
        self.resize(1000, 800)

        tab_about = QWidget()
        layout = QVBoxLayout(tab_about)
        layout.addWidget(QLabel(f'<b>{Application.instance.name}</b> v1.0'))
        layout.addWidget(QLabel('© 2026 Dr R.J.Appleton'))
        layout.addWidget(QLabel('<hr/>'))
        layout.addWidget(self._create_html_lable(MSG_ABOUT.format(Application.instance.name)))
        layout.setStretch(0, 0)
        layout.setStretch(1, 0)
        layout.setStretch(2, 0)
        layout.setStretch(3, 1)

        browser = QTextBrowser()
        browser.setOpenLinks(True)
        d = Path(sysconfig.get_path('data')) / 'resources' / 'help'
        browser.setSearchPaths([str(d)])
        browser.setSource(QUrl.fromLocalFile(d / 'index.html'))

        toolbar = AbstractToolBar()
        toolbar.addAction(HomeAction(browser, toolbar))
        toolbar.addAction(BackAction(browser, toolbar))
        toolbar.addAction(ForwardAction(browser, toolbar))

        tab_help = QWidget()
        layout = QVBoxLayout(tab_help)
        layout.addWidget(toolbar)
        layout.addWidget(browser)
        layout.setStretch(0, 0)
        layout.setStretch(1, 0)

        tabs = QTabWidget()
        tabs.addTab(tab_about, 'About')
        tabs.addTab(tab_help, 'Help')

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(tabs)
        layout.addWidget(buttons)
