from PySide6.QtWidgets import QTextBrowser

from ui.states import AbstractStateManager


class CanGoBack(AbstractStateManager):
    def __init__(self, browser: QTextBrowser):
        super().__init__()
        self.state = browser.isBackwardAvailable()
        browser.backwardAvailable.connect(lambda b: setattr(self, 'state', b))


class CanGoForward(AbstractStateManager):
    def __init__(self, browser: QTextBrowser):
        super().__init__()
        self.state = browser.isForwardAvailable()
        browser.forwardAvailable.connect(lambda b: setattr(self, 'state', b))
