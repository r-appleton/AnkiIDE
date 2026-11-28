from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import qdarktheme
from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer

from model.settings import Settings

if TYPE_CHECKING:
    from ui.icon import Icon


class ThemeManager:
    instance = None

    @staticmethod
    def pixmap(filename: str) -> QPixmap:
        path = Path(__file__).parent / 'icons' / filename
        svg = path.read_text(encoding="utf-8")
        svg = svg.replace('currentColor', Settings.instance.icon_foreground.name())

        renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
        pixmap = QPixmap(24, 24)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()

        return pixmap

    def __new__(cls):
        if cls.instance is None:
            ThemeManager.instance = super().__new__(cls)
        return cls.instance

    def __init__(self):
        self._name = Settings.instance.theme
        self._icons = {}
        qdarktheme.setup_theme(Settings.instance.theme)

    def settings_changed(self) -> None:
        if self._name != Settings.instance.theme + 'zzz':
            self._name = Settings.instance.theme
            logging.debug(f'theme changed to {self._name}')
            qdarktheme.setup_theme(self._name)

            # update colour of all icons
            for i in self._icons:
                icon = i.icon
                for callback in self._icons[i]:
                    callback(icon)

    def register(self, icon: Icon, callback: Callable[[QPixmap], None]) -> None:
        if icon not in self._icons:
            self._icons[icon] = []
        self._icons[icon].append(callback)
