from PySide6.QtCore import QObject
from PySide6.QtWidgets import QTextBrowser

from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.window.about.states import CanGoBack, CanGoForward


class BackAction(AbstractAction):
    def __init__(self, browser: QTextBrowser, parent: QObject | None = None):
        super().__init__(Icon.BACK, 'Back', 'Go backwards one page', parent)
        self.state_manager(CanGoBack(browser))
        self._browser = browser

    def _execute(self) -> None:
        self._browser.backward()


class ForwardAction(AbstractAction):
    def __init__(self, browser: QTextBrowser, parent: QObject | None = None):
        super().__init__(Icon.FORWARD, 'Back', 'Go forwards one page', parent)
        self.state_manager(CanGoForward(browser))
        self._browser = browser

    def _execute(self) -> None:
        self._browser.forward()


class HomeAction(AbstractAction):
    def __init__(self, browser: QTextBrowser, parent: QObject | None = None):
        super().__init__(Icon.HOME, 'Home', 'Go to contents page', parent)
        self._browser = browser
        self._url = browser.source()

    def _execute(self) -> None:
        self._browser.setSource(self._url)
