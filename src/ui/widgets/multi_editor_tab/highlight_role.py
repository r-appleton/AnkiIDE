from enum import Enum

from PySide6.QtGui import QColor

from model.settings import Settings


class HighlightRole(Enum):
    FILTER = 'filter'
    INCLUDE = 'include'
    TEXT = 'text'
    LINE = 'line'

    def __init__(self, name):
        self._name = name

    @property
    def background(self) -> QColor:
        return getattr(Settings.instance, self._name + '_selection_background')

    @property
    def foreground(self) -> QColor:
        return getattr(Settings.instance, self._name + '_selection_foreground')
