import logging
from abc import abstractmethod

from PySide6.QtWidgets import QWidget, QGridLayout, QFrame, QAbstractItemView

from model.datastores.files import FileManager
from model.files.textfile import TextFile
from ui.abstract_tab import AbstractTab
from ui.abstract_toolbar import AbstractToolBar
from ui.model.abstract_proxy_model import AbstractProxyModel
from ui.model.files import FileModel
from ui.widgets.multi_editor_tab.actions import RevertAction
from ui.widgets.multi_editor_tab.highlights import Highlight
from ui.widgets.texteditor.selection import HighlightRole
from ui.widgets.treeview.treeview import TreeView
from ui.model.mode import ViewMode
from ui.functions import frame_widget
from ui.widgets.listview_files import FilesListView


class AbstractFilesTab(AbstractTab):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(ViewMode.CONTENT, parent)
        self._highlight = None
        self._listview = FilesListView()
        self._listview.setModel(FileModel(self._mode.editable_filter))
        self._listview.datastore = self._get_datastore()
        self._uses = TreeView()
        self._uses.setModel(self._get_treeview_model())
        self._uses.setFrameShape(QFrame.Shape.NoFrame)
        self._uses.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)

        self._editors.add_editor('Contents', self._mode)
        self._editors.addTab(self._uses, 'Uses')
        self._editors.setTabsVisible(False)

        toolbar1 = self._get_file_toolbar()
        self._search = toolbar1.add_search_actions('Search for files containing', 100, self)
        self._search.search.connect(self._find)
        self._search.replace.connect(lambda t: self._get_datastore().replace(t[0], t[1]))

        toolbar = AbstractToolBar(editors=self._editors)
        toolbar.add_editor_actions(self)
        toolbar.add_tree_actions(self._uses, self)
        toolbar.add_spacer()
        toolbar.add_mode_toggle_switch(self)
        toolbar.addAction(RevertAction(self._editors, self))

        layout = QGridLayout()
        layout.addWidget(toolbar1, 0, 0)
        layout.addWidget(toolbar, 0, 1)
        layout.addWidget(frame_widget(self._listview), 1, 0)
        layout.addWidget(self._editors, 1, 1)
        layout.setColumnStretch(0, 0)
        layout.setColumnStretch(1, 1)
        self.setLayout(layout)

        self._listview.selection.connect(self._selected_changed)
        self._editors.currentChanged.connect(self.update_status_bar)
        # noinspection PyUnresolvedReferences
        self._listview.datastore.collector.edited.connect(self._item_edited)
        # TBD: when deleted file is restored via 'revert all' need to ensure list is resorted
        # TBD: editor does not show reversion when changes reverted in the Changes screen

    @abstractmethod
    def _get_file_toolbar(self) -> AbstractToolBar:
        pass

    @abstractmethod
    def _get_datastore(self) -> FileManager[TextFile]:
        pass

    @abstractmethod
    def _get_treeview_model(self) -> AbstractProxyModel:
        pass

    def _selected_changed(self) -> None:
        self._set_editor_state()
        self.update_status_bar()

    def _item_edited(self, file: TextFile) -> None:
        if file == self._listview.selected:
            self._set_editor_state()
            self.update_status_bar()

    def _set_editor_state(self) -> None:
        # noinspection PyUnresolvedReferences
        self._uses.model().invalidateFilter()
        item = self._listview.selected
        if item is None:
            self._editors.set_tabs_data([None])
            self._editors.setTabsVisible(False)
        else:
            self._editors['Contents'].data = item
            self._editors.setTabsVisible(self._mode.editor_visible(item))

    def update_status_bar(self) -> None:
        item = self._listview.selected
        if item is None:
            self.message.emit('')
            self.chars.emit(0)
            self.diffs.emit(0)
        else:
            self.message.emit(item.filename)
            self.chars.emit(len(item.contents()))
            self.diffs.emit(item.diffs().n)

    def _find(self) -> None:
        logging.debug(f'finding files containing: "{self._search.text}"')
        self._editors.highlights.remove(self._highlight)
        self._highlight = self._editors.highlights.append(Highlight(self._search.text, HighlightRole.FILTER))

        if self._search.text == '':
            # the file view is never filtered by diffs in this tab
            self._listview.filter = ViewMode.CONTENT.editable_filter
        else:
            self._listview.filter = lambda x: x.find(self._search.text)
        self._set_editor_state()
