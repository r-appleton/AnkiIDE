from typing import cast

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QInputDialog

from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.multi_editor_tab.highlights import Highlight
from ui.widgets.texteditor.editor import TextEditor
from ui.widgets.texteditor.states import CanCopy, Writable, HasText, CanPaste, CanRedo, CanUndo
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode, HasData
from ui.widgets.multi_editor_tab.tab import MultiEditorTab

class HighlightAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.HIGHLIGHT, 'Highlight text', 'Highlight text', parent)
        self.setCheckable(True)
        selected = EditorTabIsSelected(editors, ['Front', 'Back', 'Styling', 'Contents'])
        self.state_manager(And([selected, HasText(editors)]))
        self.visibility_manager(selected)
        self._editors = editors
        self._highlight = None
        self.toggled.connect(self._toggled)

    def _toggled(self, checked: bool) -> None:
        if checked:
            text, ok = QInputDialog.getText(self.parent().parent(), 'Highlight', 'Text to highlight')
            if ok:
                self._editors.highlights.remove(self._highlight)
                self._highlight = self._editors.highlights.append(Highlight(text))
            else:
                self.setChecked(False)
        else:
            self._editors.highlights.remove(self._highlight)
            self._highlight = None


class CopyAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.COPY, 'Copy', 'Copy selected text', parent)
        selected = EditorTabIsSelected(editors, ['Front', 'Back', 'Styling', 'Contents'])
        self.state_manager(And([selected, ContentMode(editors), Writable(editors), HasText(editors), CanCopy(editors)]))
        self.visibility_manager(selected)
        self._editors = editors

    def _execute(self) -> None:
        editor = cast(TextEditor, self._editors.editor)
        editor.copy()


class CutAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.CUT, 'Cut', 'Cut selected text', parent)
        selected = EditorTabIsSelected(editors, ['Front', 'Back', 'Styling', 'Contents'])
        self.state_manager(And([selected, ContentMode(editors), Writable(editors), HasText(editors), CanCopy(editors)]))
        self.visibility_manager(selected)
        self._editors = editors

    def _execute(self) -> None:
        editor = cast(TextEditor, self._editors.editor)
        editor.cut()


class PasteAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.PASTE, 'Paste', 'Paste copied text', parent)
        selectd = EditorTabIsSelected(editors, ['Front', 'Back', 'Styling', 'Contents'])
        self.state_manager(And([selectd, ContentMode(editors), Writable(editors), HasData(editors), CanPaste(editors)]))
        self.visibility_manager(selectd)
        self._editors = editors

    def _execute(self) -> None:
        editor = cast(TextEditor, self._editors.editor)
        editor.paste()


class RedoAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.REDO, 'Redo', 'Redo last change', parent)
        selected = EditorTabIsSelected(editors, ['Front', 'Back', 'Styling', 'Contents'])
        self.state_manager(And([selected, ContentMode(editors), Writable(editors), HasData(editors), CanRedo(editors)]))
        self.visibility_manager(selected)
        self._editors = editors

    def _execute(self) -> None:
        editor = cast(TextEditor, self._editors.editor)
        editor.redo()


class UndoAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.UNDO, 'Undo', 'Undo last change', parent)
        selected = EditorTabIsSelected(editors, ['Front', 'Back', 'Styling', 'Contents'])
        self.state_manager(And([selected, ContentMode(editors), Writable(editors), HasData(editors), CanUndo(editors)]))
        self.visibility_manager(selected)
        self._editors = editors

    def _execute(self) -> None:
        editor = cast(TextEditor, self._editors.editor)
        editor.undo()
