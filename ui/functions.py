from typing import TypeVar

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QWidget, QFrame, QVBoxLayout, QInputDialog

T = TypeVar('T')


def monospaced_font() -> QFont:
    # notepad: font: family=Consolas / style=Regular / size=11
    return QFont('Consolas', 11)


def frame_widget(widget: QFrame) -> QFrame:
    frame = QFrame()
    frame.setFrameShape(widget.frameShape())
    frame.setFrameShadow(widget.frameShadow())
    frame.setFrameStyle(widget.frameStyle())
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(1, 1, 1, 1)
    widget.setFrameShape(QFrame.Shape.NoFrame)
    layout.addWidget(widget)
    return frame


def select_object(parent: QWidget | None, objects: list[T], title: str, lable: str) -> T | None:
    labels = [str(obj) for obj in objects]
    label, ok = QInputDialog.getItem(parent, title, lable, labels, 0, False)
    return objects[labels.index(label)] if ok else None


def unique(values: list[T]) -> list[T]:
    result = []
    for value in values:
        if value not in result:
            result.append(value)
    return result