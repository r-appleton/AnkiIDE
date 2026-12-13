from __future__ import annotations

from typing import TYPE_CHECKING

from model.settings import Settings
from ui.widgets.multi_editor_tab.highlights import Highlight
from ui.widgets.texteditor.editor import TextEditor

if TYPE_CHECKING:
    from ui.widgets.multi_editor_tab.tab import MultiEditorTab


# This class manages highlighting as we have several places that set different text to highlight and need to avoid those
# overriding each other.  It also manages highlighting after the editor data has been changed, or a different editor
# selected.
class HighlightManager:
    def __init__(self, editors: MultiEditorTab):
        self._editors = editors
        self._editor = None
        self._highlights = []
        self._editors.currentChanged.connect(self._editor_changed)
        self._editor_changed()
        Settings.settings_changed_signal(self._editors).connect(self._refresh)

    def _editor_changed(self) -> None:
        if self._editor is not None and isinstance(self._editor, TextEditor):
            self._editor.textChanged.disconnect(self._refresh)

        self._editor = self._editors.editor
        self._refresh()

        if self._editor is not None and isinstance(self._editor, TextEditor):
            self._editor.textChanged.connect(self._refresh)

    def _refresh(self) -> None:
        if self._editor is not None and isinstance(self._editor, TextEditor):
            self._editor.clear_highlights()
            for highlight in self._highlights:
                highlight.refresh(self._editor)

    def append(self, highlight: Highlight) -> Highlight | None:
        if highlight.valid:
            self._highlights.append(highlight)
            highlight.refresh(self._editor)
            return highlight
        else:
            return None

    def remove(self, highlight: Highlight) -> None:
        if highlight is not None:
            self._highlights.remove(highlight)
            self._refresh()
