from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, Signal, Property
from PySide6.QtGui import QColor, QPainter, QMouseEvent
from PySide6.QtWidgets import QWidget


class ToggleSwitch(QWidget):
    """
    Standalone Android/Material-style toggle.

    This does NOT inherit from QCheckBox, and so can be embedded inside QTabBar.setTabButton().
    """
    toggled = Signal(bool)

    def __init__(self, parent=None, *, checked_colour='#1976D2', unchecked_colour='#9E9E9E', knob_colour='#FFFFFF'):
        super().__init__(parent)
        self._checked = False

        self.setFixedSize(42, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # colours
        self._checked_colour = QColor(checked_colour)
        self._unchecked_colour = QColor(unchecked_colour)
        self._knob_colour = QColor(knob_colour)
        self._disabled_colour = QColor('E0E0E0')

        # position of the sliding knob: 0.0 = off, 1.0 = on
        self._offset = 0.0

        self._animation = QPropertyAnimation(self, b'offset', self)
        self._animation.setDuration(160)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        # when embedded in a tab bar don't allow the tab bar's stylesheet to treat this as a checkbox, etc.
        self.setObjectName('ToggleSwitch')

    # ------------------------------------------------------------------
    # state
    # ------------------------------------------------------------------
    # noinspection PyPep8Naming
    def isChecked(self) -> bool:
        return self._checked

    # noinspection PyPep8Naming
    def setChecked(self, checked: bool) -> None:
        checked = bool(checked)

        if checked == self._checked:
            return

        self._checked = checked
        self._animate()
        self.toggled.emit(checked)

    def toggle(self) -> None:
        self.setChecked(not self._checked)

    # ------------------------------------------------------------------
    # properties
    # ------------------------------------------------------------------
    @Property(QColor)
    def checked_colour(self) -> QColor:
        return self._checked_colour

    @checked_colour.setter
    def checked_colour(self, value: QColor) -> None:
        self._checked_colour = value

    @Property(QColor)
    def unchecked_colour(self) -> QColor:
        return self._unchecked_colour

    @unchecked_colour.setter
    def unchecked_colour(self, value: QColor) -> None:
        self._unchecked_colour = value

    @Property(QColor)
    def knob_colour(self) -> QColor:
        return self._knob_colour

    @knob_colour.setter
    def knob_colour(self, value: QColor) -> None:
        self._knob_colour = value

    @Property(QColor)
    def disabled_colour(self) -> QColor:
        return self._disabled_colour

    @disabled_colour.setter
    def disabled_colour(self, value: QColor) -> None:
        self._disabled_colour = value

    @Property(float)
    def offset(self) -> float:
        return self._offset

    @offset.setter
    def offset(self, value: float) -> None:
        self._offset = value
        self.update()

    # ------------------------------------------------------------------
    # animation
    # ------------------------------------------------------------------
    def _animate(self) -> None:
        self._animation.stop()

        self._animation.setStartValue(self._offset)
        self._animation.setEndValue(1.0 if self._checked else 0.0)
        self._animation.start()

    # ------------------------------------------------------------------
    # mouse handling
    # ------------------------------------------------------------------
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle()
            event.accept()
            return

        super().mousePressEvent(event)

    # ------------------------------------------------------------------
    # painting
    # ------------------------------------------------------------------
    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # dimensions
        width = self.width()
        height = self.height()

        # track
        margin = 3
        track_width = width - margin * 2
        track_height = height - margin * 2
        track_x = margin
        track_y = (height - track_height) / 2
        track_rect = QRectF(track_x, track_y, track_width, track_height)

        if not self.isEnabled():
            track_color = self._disabled_colour
        elif self.isChecked():
            track_color = self._checked_colour
        else:
            track_color = self._unchecked_colour

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(track_color)
        painter.drawRoundedRect(track_rect, track_height / 2, track_height / 2)

        # knob
        knob_diameter = track_height + 4
        min_x = margin
        max_x = width - margin - knob_diameter
        knob_x = min_x + (max_x - min_x) * self._offset
        knob_y = (height - knob_diameter) / 2

        # shadow
        shadow_offset = 1.5
        shadow_rect = QRectF(knob_x, knob_y + shadow_offset, knob_diameter, knob_diameter)
        painter.setBrush(QColor(0, 0, 0, 45))
        painter.drawEllipse(shadow_rect)

        # knob movement
        min_x = margin
        max_x = width - margin - knob_diameter
        knob_x = min_x + (max_x - min_x) * self._offset
        knob_rect = QRectF(knob_x, knob_y, knob_diameter, knob_diameter)
        knob_color = self._knob_colour if self.isEnabled() else QColor('#F5F5F5')

        # knob
        painter.setBrush(knob_color)
        painter.drawEllipse(knob_rect)

        # hover highlight
        if self.isEnabled() and self.underMouse():
            # a subtle translucent ring around the knob
            hover_rect = knob_rect.adjusted(-2, -2, 2, 2)
            painter.setBrush(QColor(255, 255, 255, 35))
            painter.drawEllipse(hover_rect)

        painter.end()

    # ------------------------------------------------------------------
    # hover events
    # ------------------------------------------------------------------
    def enterEvent(self, event):
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.update()
        super().leaveEvent(event)
