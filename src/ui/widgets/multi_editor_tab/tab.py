from typing import cast, Callable

from PySide6.QtWidgets import QTabWidget, QWidget

from model.text import EditableText
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.texteditor.editor import TextEditor
from ui.model.mode import ViewMode
from ui.widgets.multi_editor_tab.highlight_manager import HighlightManager

TABNAME_FRONT = 'Front'
TABNAME_BACK = 'Back'
TABNAME_STYLING = 'Styling'
TABNAME_FILES = 'Common blocks and files'
TABNAME_PARAMS = 'Parameters'
TABNAME_VARS = 'Variables'


class MultiEditorTab(QTabWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._highlights = HighlightManager(self)

    def __getitem__(self, index: int | str) -> Editor | None:
        if isinstance(index, int):
            widget = self.widget(index)
            return cast(Editor, widget) if isinstance(widget, Editor) else None
        else:
            for i in range(0, self.count()):
                if self.tabText(i) == index:
                    widget = self.widget(i)
                    return cast(Editor, widget) if isinstance(widget, Editor) else None

    @property
    def editor(self) -> Editor | None:
        widget = self.currentWidget()
        return cast(Editor, widget) if isinstance(widget, Editor) else None

    @property
    def highlights(self) -> HighlightManager:
        return self._highlights

    def addTab(self, widget: QWidget, name: str) -> int:
        index = super().addTab(widget, name)
        super().setTabVisible(index, False)
        return index

    def add_editor(self, tabname: str, mode: ViewMode) -> None:
        editor = TextEditor(mode, self)
        self.addTab(editor, tabname)

    # noinspection PyPep8Naming
    def setTabVisible(self, index: int | str, state: bool) -> None:
        if isinstance(index, int):
            super().setTabVisible(index, state)
        else:
            for i in range(0, self.count()):
                if self.tabText(i) == index:
                    super().setTabVisible(i, state)

    # noinspection PyPep8Naming
    def setTabsVisible(self, state: bool) -> None:
        for i in range(0, self.count()):
            self.setTabVisible(i, state)

    def set_tabs_visible(self, callback: Callable[[str, Editor], bool]) -> None:
        for i in range(0, self.count()):
            editor = self[i]
            if editor is not None:
                self.setTabVisible(i, callback(self.tabText(i), editor))

    def set_tabs_data(self, data: list[EditableText | None] | None) -> None:
        for i in range(0, self.count() if data is None else len(data)):
            editor = self[i]
            if editor is not None:
                editor.data = None if data is None else data[i]

    def set_tabs_mode(self, mode: ViewMode) -> None:
        for i in range(0, self.count()):
            editor = self[i]
            if editor is not None:
                editor.mode = mode
