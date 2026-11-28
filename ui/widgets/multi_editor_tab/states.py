from model.datamodel import Datamodel
from ui.abstract_action import AbstractStateManager
from ui.model.mode import ViewMode
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.widgets.texteditor.editor import TextEditor


# TBD: move non-text editor actions to MultiEditorTab package, and make TextEditAction superclass
# TBD: use 'edited' flag on collector with data object in place os textChanged as general mechanism of notifications
#  ... this needs _data_item_changed + collector slot moving to new subclass (too noisy for QPlainTextEdit states)
class AbstractEditorStateManager(AbstractStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__()
        self._editors = editors
        self._editor = None
        self._editors.currentChanged.connect(self._editor_changed)
        self._editor_changed()

    def _editor_changed(self) -> None:
        # self._editor is None when selected tab does not contain an Editor
        if self._editor is not None:
            self._editor.data_item_changed.disconnect(self._data_item_changed)
            self._before_change()

        self._editor = self._editors.editor
        self._set_enabled_status()

        if self._editor is not None:
            self._editor.data_item_changed.connect(self._data_item_changed)
            self._after_change()

    def _data_item_changed(self, editor: Editor):
        if self._editor == editor:
            self._set_enabled_status()

    def _set_enabled_status(self):
        self.state = self._get_state()

    def _before_change(self) -> None:
        pass

    def _after_change(self) -> None:
        pass

    def _get_state(self) -> bool:
        return False


class HasData(AbstractEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _get_state(self) -> bool:
        return self._editor is not None and self._editor.data is not None


class ContentMode(AbstractEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _before_change(self) -> None:
        self._editor.mode_changed.disconnect(self._set_enabled_status)

    def _after_change(self) -> None:
        self._editor.mode_changed.connect(self._set_enabled_status)

    def _get_state(self) -> bool:
        return self._editor is not None and self._editor.mode == ViewMode.CONTENT


class CanRevert(AbstractEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)
        self._collector = Datamodel.instance.datastore(None).collector

    def _before_change(self) -> None:
        self._collector.edited.disconnect(self._set_enabled_status)

    def _after_change(self) -> None:
        self._collector = Datamodel.instance.datastore(self._editor.data).collector
        self._collector.edited.connect(self._set_enabled_status)

    def _get_state(self) -> bool:
        if self._editor is None or self._editor.data is None:
            return False
        elif isinstance(self._editor, TextEditor) and self._editor.data.new:
            return self._editor.data.contents() != ''
        else:
            return self._editor.data.dirty


class EditorTabIsSelected(AbstractStateManager):
    def __init__(self, editors: MultiEditorTab, tabnames: list[str]):
        super().__init__()
        self._editors = editors
        self._tabnames = tabnames
        self.state = self._get_state()
        self._editors.currentChanged.connect(lambda: setattr(self, 'state', self._get_state()))

    def _get_state(self) -> bool:
        tabname = self._editors.tabText(self._editors.currentIndex())
        return tabname in self._tabnames

