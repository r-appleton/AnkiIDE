from PySide6 import QtCore
from PySide6.QtWidgets import QWidget, QLineEdit


class SearchBox(QLineEdit):
    search = QtCore.Signal(str)
    replace = QtCore.Signal(tuple)

    def __init__(self, propmt: str, width: int = 200, parent: QWidget | None = None):
        super().__init__(parent=parent)
        self.setToolTip(propmt)
        self.setPlaceholderText(propmt)
        self.setMinimumWidth(width)
        self.textChanged.connect(lambda: self.search.emit(self.text))

    # ------------------------------------------------------------------
    # properties
    # ------------------------------------------------------------------
    @property
    def text(self) -> str:
        return super().text()

    @text.setter
    def text(self, text: str) -> None:
        super().setText(text)
        # nb. no signal is emitted by QLineEdit when the text is set to '', so use our own
        self.search.emit(self.text)
