from ui.states import AbstractStateManager
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.widgets.texteditor.editor import TextEditor


class AbstractTextEditorStateManager(AbstractStateManager):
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
            if self._is_text_editor():
                self._before_change()

        self._editor = self._editors.editor
        self._set_enabled_status()

        if self._editor is not None:
            self._editor.data_item_changed.connect(self._data_item_changed)
            if self._is_text_editor():
                self._after_change()

    def _is_text_editor(self) -> bool:
        return self._editor is not None and isinstance(self._editor, TextEditor)

    def _data_item_changed(self, editor: Editor):
        if self._editor == editor:
            self._set_enabled_status()

    def _set_enabled_status(self):
        self.state = self._is_text_editor() and self._get_state()

    def _before_change(self) -> None:
        pass

    def _after_change(self) -> None:
        pass

    def _get_state(self) -> bool:
        return False


class HasText(AbstractTextEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _before_change(self) -> None:
        self._editor.textChanged.disconnect(self._set_enabled_status)

    def _after_change(self) -> None:
        self._editor.textChanged.connect(self._set_enabled_status)

    def _get_state(self) -> bool:
        return self._editor.toPlainText() != ''


class Writable(AbstractTextEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _before_change(self) -> None:
        self._editor.mode_changed.disconnect(self._set_enabled_status)

    def _after_change(self) -> None:
        self._editor.mode_changed.connect(self._set_enabled_status)

    def _get_state(self) -> bool:
        return not self._editor.isReadOnly()


class CanCopy(AbstractTextEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        self._copyable = False
        super().__init__(editors)

    def _before_change(self) -> None:
        self._editor.copyAvailable.disconnect(self._copy_available)

    def _after_change(self) -> None:
        self._editor.copyAvailable.connect(self._copy_available)

    def _copy_available(self, state: bool) -> None:
        # seperate method so that can be used in connect/disconnect
        self._copyable = state
        self._set_enabled_status()

    def _get_state(self) -> bool:
        return self._copyable


class CanPaste(AbstractTextEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _get_state(self) -> bool:
        return self._editor.canPaste()


class CanUndo(AbstractTextEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _before_change(self) -> None:
        self._editor.undoAvailable.disconnect(self._set_enabled_status)

    def _after_change(self) -> None:
        self._editor.undoAvailable.connect(self._set_enabled_status)

    def _get_state(self) -> bool:
        return self._editor.document().isUndoAvailable()


class CanRedo(AbstractTextEditorStateManager):
    def __init__(self, editors: MultiEditorTab):
        super().__init__(editors)

    def _before_change(self) -> None:
        self._editor.redoAvailable.disconnect(self._set_enabled_status)

    def _after_change(self) -> None:
        self._editor.redoAvailable.connect(self._set_enabled_status)

    def _get_state(self) -> bool:
        return self._editor.document().isRedoAvailable()
