from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import QSize, QRect
from PySide6.QtGui import QPainter, Qt, QPaintEvent, QMouseEvent
from PySide6.QtWidgets import QWidget

from model.datamodel import Datamodel
from model.settings import Settings
from model.side import CardTemplateSide
from model.text import EditableText
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.texteditor.lsp.manager import LspManager

if TYPE_CHECKING:
    from ui.widgets.texteditor.editor import TextEditor


class LineNumbers(QWidget):
    """adds line numbers, and code block collapsing"""
    FOLD_MARGIN_WIDTH = 10  # width reserved on the right of line numbers for ▸ /▾

    def __init__(self, editor: TextEditor):
        super().__init__(editor)
        self._editor = editor
        self._fold_map = {}
        self._collapsed_starts = set()

        # connect the editor's core signals directly to this gutter widget
        self._editor.blockCountChanged.connect(self._update_width)
        self._editor.data_item_changed.connect(self._data_item_changed)
        self._editor.updateRequest.connect(self._update_on_scroll)
        LspManager.instance.folding_ranges_ready.connect(self._set_folding_ranges)
        # ... in case line numbering setting was toggled
        Settings.settings_changed_signal(self._editor).connect(self._update_width)

        # initial layout computation
        self._update_width()

    def resize_to_editor(self) -> None:
        """Pins this gutter perfectly to the left margin bounding-box of the parent."""
        cr = self._editor.contentsRect()
        self.setGeometry(QRect(cr.left(), cr.top(), self._calculate_width(), cr.height()))

    def sizeHint(self) -> QSize:
        return QSize(self._calculate_width(), 0)

    def paintEvent(self, event: QPaintEvent) -> None:
        """Encapsulated paint loops: pulls context directly from parent blocks."""
        if Settings.instance.editor_line_numbers or Settings.instance.editor_code_collapsing:
            painter = QPainter(self)

            # fill Background
            if Settings.instance.editor_line_numbers:
                c = Settings.instance.line_numbers_background
            else:
                c = Settings.instance.code_expansion_background
            painter.fillRect(event.rect(), c)

            # initialize tracking pointers relative to visible lines
            block = self._editor.firstVisibleBlock()
            block_number = block.blockNumber()

            # calculate geometry positions relative to parent viewport offset coordinates
            top = round(self._editor.blockBoundingGeometry(block).translated(self._editor.contentOffset()).top())
            bottom = top + round(self._editor.blockBoundingRect(block).height())

            line_num_width = self.width() - 5
            if Settings.instance.editor_code_collapsing:
                line_num_width -= self.FOLD_MARGIN_WIDTH if len(self._fold_map) else 0
            font_height = self._editor.fontMetrics().height()
            painter.setFont(self._editor.font())

            while block.isValid() and top <= event.rect().bottom():
                if block.isVisible() and bottom >= event.rect().top():
                    if Settings.instance.editor_line_numbers:
                        # line number (1-based)
                        text = str(block_number + 1)
                        painter.setPen(Settings.instance.line_numbers_foreground)
                        painter.drawText(0, top, line_num_width, font_height, Qt.AlignmentFlag.AlignRight, text)

                    if Settings.instance.editor_code_collapsing:
                        # fold indicator(▼ or ▶) if this line starts a foldable block
                        if block_number in self._fold_map:
                            is_collapsed = block_number in self._collapsed_starts
                            arrow = '▸' if is_collapsed else '▾'
                            painter.setPen(Settings.instance.code_expansion_foreground)
                            painter.drawText(self.width() - self.FOLD_MARGIN_WIDTH, top, self.FOLD_MARGIN_WIDTH,
                                             font_height, Qt.AlignmentFlag.AlignCenter, arrow)

                block = block.next()
                top = bottom
                bottom = top + round(self._editor.blockBoundingRect(block).height())
                block_number += 1

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return super().mousePressEvent(event)

        click_y = event.position().y()
        block = self._editor.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self._editor.blockBoundingGeometry(block).translated(self._editor.contentOffset()).top())
        bottom = top + round(self._editor.blockBoundingRect(block).height())

        while block.isValid() and top <= click_y:
            if block.isVisible() and top <= click_y <= bottom:
                if block_number in self._fold_map:
                    self._toggle_fold(block_number)
                    return
                break

            block = block.next()
            top = bottom
            bottom = top + round(self._editor.blockBoundingRect(block).height())
            block_number += 1

        super().mousePressEvent(event)

    def _data_item_changed(self, editor: Editor) -> None:
        if self._editor == editor:
            self._request_folding_ranges()

    def _calculate_width(self) -> int:
        """Calculates dynamic padding space required for digits based on line count."""
        if not Settings.instance.editor_line_numbers and not Settings.instance.editor_code_collapsing:
            return 0
        elif not Settings.instance.editor_line_numbers:
            return self.FOLD_MARGIN_WIDTH if len(self._fold_map) else 0
        else:
            digits = 1
            max_blocks = max(1, self._editor.blockCount())
            while max_blocks >= 10:
                max_blocks //= 10
                digits += 1

            # sizing: Padding (15px) + character width * number of digits
            return 15 + self._editor.fontMetrics().horizontalAdvance('9') * digits

    def _update_width(self) -> None:
        """Forces the parent text edit viewport to make structural space for us."""
        width = self._calculate_width()
        self._editor.setViewportMargins(width, 0, 0, 0)
        self.resize_to_editor()

    def _update_on_scroll(self, rect: QRect, dy: int) -> None:
        """Triggers localized repaint updates when the editor moves or grows."""
        if dy:
            self.scroll(0, dy)
        else:
            self.update(0, rect.y(), self.width(), rect.height())

        if rect.contains(self._editor.viewport().rect()):
            self._update_width()

    def _request_folding_ranges(self) -> None:
        if Settings.instance.editor_code_collapsing and self._editor.data is not None:
            filename = LspManager.lsp_name(self._editor.data)
            LspManager.instance.request_folding_ranges(filename, self._editor.data.language)

    def _set_folding_ranges(self, name: str, ranges: list[dict]) -> None:
        """stores {start_line: end_line} from LSP textDocument/foldingRange."""
        if self._editor.data is not None and LspManager.lsp_name(self._editor.data) == name:
            self._fold_map = {r['startLine']: r['endLine'] for r in ranges if r['endLine'] > r['startLine']}
            # add folding ranges for common blocks within card templates
            if isinstance(self._editor.data, CardTemplateSide):
                for include in Datamodel.instance.includes:
                    start, end = CardTemplateSide.get_block_position(self._editor.toPlainText(), include)
                    if start != -1 and end != -1 and start not in self._fold_map:
                        # get line number for each char position
                        start = self._editor.document().findBlock(start).blockNumber()
                        end = self._editor.document().findBlock(end).blockNumber()
                        self._fold_map[start] = end - 1
            # clean up any collapsed lines that no longer exist after edits
            self._collapsed_starts = {line for line in self._collapsed_starts if line in self._fold_map}
            self._apply_folding_visibility()
            self.update()

    def _toggle_fold(self, start_line: int) -> None:
        """Expands or collapses the fold block starting at start_line."""
        if start_line not in self._fold_map:
            return
        if start_line in self._collapsed_starts:
            self._collapsed_starts.remove(start_line)
        else:
            self._collapsed_starts.add(start_line)
            # prevent trapped cursors inside folded blocks
            cursor = self._editor.textCursor()
            end_line = self._fold_map[start_line]
            if start_line < cursor.blockNumber() <= end_line:
                header_block = self._editor.document().findBlockByNumber(start_line)
                cursor.setPosition(header_block.position())
                self._editor.setTextCursor(cursor)
        self._apply_folding_visibility()
        self.update()

    def _apply_folding_visibility(self) -> None:
        """updates QTextBlock visibility across the document, respecting nested folds."""
        doc = self._editor.document()
        hidden_lines = set()
        for start in self._collapsed_starts:
            end = self._fold_map.get(start, start)
            # noinspection PyTypeChecker
            hidden_lines.update(range(start + 1, end + 1))

        block = doc.begin()
        while block.isValid():
            should_be_visible = block.blockNumber() not in hidden_lines
            if block.isVisible() != should_be_visible:
                block.setVisible(should_be_visible)
            block = block.next()

        # Force QPlainTextEdit to recalculate scrollbar and layout geometry
        doc.markContentsDirty(0, doc.characterCount())
        self._editor.viewport().update()
