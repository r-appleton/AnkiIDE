from PySide6.QtWidgets import QWidget

from model.datastores.collection import Collection
from model.note import NoteType
from model.template import CardTemplate
from ui.abstract_tab import AbstractTab
from ui.model.mode import ViewMode
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.treeview.treeview import TreeView
from ui.model.card_templates import CardTemplateModel


class AbstractCardTab(AbstractTab):
    def __init__(self, collection: Collection, mode: ViewMode, parent: QWidget | None = None):
        super().__init__(mode, parent)
        self._templates = TreeView()
        self._templates.setModel(CardTemplateModel(collection, mode.editable_filter))

        self._editors.add_editor('Front', mode)
        self._editors.add_editor('Back', mode)
        self._editors.add_editor('Styling', mode)
        self._editors.setTabsVisible(False)

        # noinspection PyUnresolvedReferences
        collection.collector.edited.connect(self._item_edited)
        self._templates.selection.connect(self._selected_card_template_changed)
        self._editors.currentChanged.connect(self.update_status_bar)

    def _selected_card_template_changed(self) -> None:
        self._set_editor_state()
        self.update_status_bar()

    def _item_edited(self, item: CardTemplate) -> None:
        if item == self._templates.selected:
            self._set_editor_state()
            self.update_status_bar()

    def _set_editor_state(self, mode: ViewMode = None) -> None:
        item = self._templates.selected
        if item is None or isinstance(item, NoteType):
            self._editors.set_tabs_data([None, None, None])
            self._editors.setTabsVisible(False)
        elif isinstance(item, CardTemplate):
            self._editors.set_tabs_data([item.front, item.back, item.model.styling])
            if mode is None:
                mode = self._mode
            # hide sides that do not match the search text or editor mode
            for i in range(0, self._editors.count()):
                editor = self._editors[i]
                if editor is not None:
                    self._editors.setTabVisible(i, self._is_editor_visible(mode, editor))

    def _is_editor_visible(self, mode: ViewMode, editor: Editor) -> bool:
        return mode.editor_visible(editor.data)

    def update_status_bar(self) -> None:
        self._update_status_bar(self._templates)

    def _update_status_bar(self, treeview: TreeView) -> None:
        if self.isVisible():
            item = treeview.selected
            if item is None:
                self.message.emit('')
                self.chars.emit(0)
                self.diffs.emit(0)
            elif isinstance(item, NoteType):
                self.message.emit(f'{item.name}')
                self.chars.emit(0)
                self.diffs.emit(0)
            else:
                self.message.emit(f'{item.model.name} :: {item.name}')
                # check list index as used in subclasses with additional tabs
                if self._editors.currentIndex() < len(item.sides):
                    side = item.sides[self._editors.currentIndex()]
                    self.chars.emit(len(side.contents()))
                    self.diffs.emit(side.diffs().n)
                else:
                    self.chars.emit(0)
                    self.diffs.emit(0)
