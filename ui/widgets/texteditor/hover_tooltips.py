from __future__ import annotations

import html
import re
from typing import TYPE_CHECKING

import shiboken6
from PySide6.QtCore import Signal, QRectF
from PySide6.QtGui import QMouseEvent, QPainter, QPainterPath

from model.settings import Settings
from ui.widgets.texteditor.lsp.manager import LspManager

if TYPE_CHECKING:
    from ui.widgets.texteditor.editor import TextEditor

# TBD or preventing stale LSP hover replies from popping up if the user moves the mouse while lsp is still responding?
# TBD (feature): show diagnostic error messages when hovering over red squiggly underlines
# TBD (feature): add go-to-definition (Ctrl+Click) across buffers
# TBD (feature): field info hover tooltips when hovering over {{FieldName}}

from PySide6.QtCore import QEvent, QObject, QPoint, Qt, QTimer
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

BORDER_COLOUR = '#3e4451'
FONT = "font-family:Consolas,'Courier New',monospace; font-size:9.5pt"


class HoverToolTip(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.WindowStaysOnTopHint)
        self.setObjectName('ToolTipFrame')
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        self._lable = QLabel(self)
        self._lable.setWordWrap(True)
        self._lable.setMaximumWidth(500)
        self._lable.setOpenExternalLinks(True)  # opens link in default browser
        self._lable.setTextFormat(Qt.TextFormat.RichText)
        self._lable.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        foreground = Settings.instance.hover_tooltip_foreground.name()
        self._lable.setStyleSheet(f'background: transparent; color: {foreground}; border: none; {FONT}')

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self._lable)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # inset by 0.5px so the 1px border stroke is crisp and not clipped at the edges
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(rect, 6.0, 6.0)

        painter.fillPath(path, Settings.instance.hover_tooltip_background)
        painter.setPen(Settings.instance.hover_tooltip_foreground)
        painter.drawPath(path)

    # noinspection PyPep8Naming
    def setText(self, text: str) -> None:
        self._lable.setText(text)
        self._lable.adjustSize()
        self.adjustSize()

    def leaveEvent(self, event: QEvent) -> None:
        super().leaveEvent(event)
        self.hide()


class HoverTooltips(QObject):
    # notification that tooltip has been requested (so that any autocomplete popup can be hidden)
    hover_tooltip_requested = Signal(bool)

    def __init__(self, editor: TextEditor, parent: QObject | None = None):
        super().__init__(parent)
        self._editor = editor
        self._hover_seq = 0  # id to prevent showing stale hover toolips
        self._last_mouse_pos = QPoint()
        self._popup = HoverToolTip(editor)

        # enable mouse tracking on both the editor and its viewport and install as an event filter on both targets
        self._editor.setMouseTracking(True)
        self._editor.installEventFilter(self)
        self._editor.viewport().setMouseTracking(True)
        self._editor.viewport().installEventFilter(self)

        # grace timer lets the user move the mouse from the word onto the popup
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.setInterval(250)
        self._hide_timer.timeout.connect(self._check_hide)

        self._hover_timer = QTimer()
        self._hover_timer.setSingleShot(True)
        self._hover_timer.setInterval(350)
        self._hover_timer.timeout.connect(self._trigger_hover)

        LspManager.instance.hover_tooltip_received.connect(self._on_lsp_hover_received)

    def start(self, point: QPoint) -> None:
        self._last_mouse_pos = point
        self._hover_timer.start()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        # guard against C++ teardown when final events fire during shutdown
        if not shiboken6.isValid(self) or not shiboken6.isValid(self._editor):
            return False

        if watched is self._editor.viewport():
            # mouse events arrive on viewport()
            if isinstance(event, QMouseEvent) and event.type() == QEvent.Type.MouseMove:
                if Settings.instance.editor_hover_tooltips:
                    self._last_mouse_pos = event.position().toPoint()
                    self._on_mouse_move()
            elif event.type() in (QEvent.Type.Leave, QEvent.Type.Wheel):
                self._hover_timer.stop()
                if not self._hide_timer.isActive():
                    self._hide_timer.start()
        elif watched is self._editor:
            # keyboard and focus events arrive on editor itself
            if event.type() in (QEvent.Type.KeyPress, QEvent.Type.FocusOut):
                self._cancel_hover()

        # always return False (or super) so normal editor typing/mouse behaviour is untouched
        return super().eventFilter(watched, event)

    def _on_mouse_move(self) -> None:
        if self._popup.isVisible():
            global_cursor = QCursor.pos()
            # keep open if cursor is inside the popup or within 25px of the hovered word
            in_popup = self._popup.geometry().adjusted(-6, -16, 6, 6).contains(global_cursor)
            near_word = (global_cursor - self._last_mouse_pos).manhattanLength() < 25
            if in_popup or near_word:
                self._hide_timer.stop()
                return
            if not self._hide_timer.isActive():
                self._hide_timer.start()

        self._hover_timer.start()

    def _cancel_hover(self) -> None:
        self._hover_timer.stop()
        self._hide_timer.stop()
        if self._popup.isVisible():
            self._popup.hide()

    def _check_hide(self) -> None:
        if self._popup.isVisible() and not self._popup.underMouse():
            self._popup.hide()

    def _trigger_hover(self):
        cursor = self._editor.cursorForPosition(self._last_mouse_pos)
        block_text = cursor.block().text()
        col = cursor.positionInBlock()

        # skip empty lines or whitespace past the end of a line
        if not block_text.strip() or col >= len(block_text):
            return

        self._hover_seq += 1
        line = cursor.blockNumber()
        global_pos = self._editor.viewport().mapToGlobal(self._last_mouse_pos)
        filename = LspManager.lsp_name(self._editor.data)
        language = self._editor.data.language
        LspManager.instance.request_hover_tooltip(filename, language, line, col, global_pos, self._hover_seq)
        self.hover_tooltip_requested.emit(True)

    def _on_lsp_hover_received(self, filename: str, markdown: str, pos: QPoint, seq: int):
        if LspManager.lsp_name(self._editor.data) == filename and self._hover_seq == seq:
            self._last_mouse_pos = pos
            # render Markdown (code blocks, bold signatures, JSDoc, MDN links) to HTML
            self._popup.setText(self.format_lsp_markdown_for_tooltip(markdown))
            self._popup.adjustSize()
            # offset slightly below/right of cursor so moving onto the popup is easy
            self._popup.move(pos + QPoint(8, 14))
            self._popup.show()

    @staticmethod
    def format_lsp_markdown_for_tooltip(md_text: str) -> str:
        # normalize line endings and trim outer whitespace
        text = md_text.strip().replace('\r\n', '\n')

        # extract fenced code blocks ```lang ... ``` before escaping HTML
        code_blocks: list[str] = []
        fn = lambda match: HoverTooltips._replace_fenced(match, code_blocks)
        text = re.sub(r'```([a-zA-Z0-9_-]*)\n(.*?)```', fn, text, flags=re.DOTALL)

        # strip Markdown backslash escapes (e.g., \<, \>, \_, \*, \-, \[, \])
        text = re.sub(r'\\([\\`*_{}\[\]()#+\-.!<>|])', r'\1', text)

        # normalize existing HTML entities (&lt; -> <) before escaping once for Qt
        text = html.unescape(text)
        # escape remaining HTML entities so tags like <div> in docs render as text, not broken HTML!
        text = html.escape(text)

        # inline code `...`
        foreground = Settings.instance.hover_tooltip_highlight_foreground.name()
        text = re.sub(r'`([^`]+)`', f'<span style="color:{foreground}; {FONT};"' + r'>\1</span>', text)

        # bold **...** and italic *...*
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'__(.+?)__', r'<b>\1</b>', text)
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
        text = re.sub(r'(?<!\w)_([^_]+?)_(?!\w)', r'<i>\1</i>', text)

        # strip Markdown images ![alt](url) (such as Baseline SVG badges) BEFORE links!
        text = re.sub(r"!\[([^]]*)]\([^)]+\)", "", text)

        # markdown links [label](url) -> <a> tag
        text = re.sub(r'\[([^]]+)]\(([^)]+)\)',
                      r'<a href="\2" style="color:#61afef; text-decoration:underline;">\1</a>', text)

        # horizontal rules ---
        foreground = Settings.instance.hover_tooltip_foreground.name()
        text = re.sub(r'(?m)^---+$', f'<hr style="border:0; border-top:1px solid {foreground};">', text)

        # paragraph and line breaks
        paragraphs = [p.strip().replace('\n', '<br>') for p in text.split('\n\n') if p.strip()]
        body = '<br><br>'.join(paragraphs)

        # restore fenced code blocks
        for idx, block_html in enumerate(code_blocks):
            body = body.replace(f'@@CODE_BLOCK_{idx}@@', block_html)

        return f'<div>{body}</div>'

    @staticmethod
    def _replace_fenced(match: re.Match, code_blocks: list[str]) -> str:
        foreground = Settings.instance.hover_tooltip_highlight_foreground.name()
        background = Settings.instance.hover_tooltip_highlight_background.name()
        # unescape first in case the server sent &lt; or &amp;, then escape once for Qt
        raw_code = html.unescape(match.group(2).strip('\n'))
        code = html.escape(raw_code)
        # preserve leading spaces and line breaks inside code blocks
        code_html = code.replace(' ', '&nbsp;').replace('\n', '<br>')
        block_html = (
            '<table width="100%" cellspacing="0" cellpadding="6" '
            f'style="margin:4px; border: 1px solid {BORDER_COLOUR}; border-collapse: collapse;">'
            '<tr>'
            f'<td style="{FONT}; background-color:{background}; color:{foreground}; border: none;">{code_html}</td>'
            '</tr>'
            '</table>'
        )
        code_blocks.append(block_html)
        return f'@@CODE_BLOCK_{len(code_blocks) - 1}@@'
