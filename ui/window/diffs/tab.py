from PySide6.QtCore import QModelIndex, QSignalBlocker
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QLabel, QHBoxLayout, QToolButton

from model.datamodel import Datamodel
from model.note import NoteType
from model.template import CardTemplate
from model.files.textfile import TextFile
from ui.abstract_action import AbstractAction
from ui.abstract_card_tab import AbstractCardTab
from ui.abstract_toolbar import AbstractToolBar
from ui.icon import Icon
from ui.model.card_templates import CardTemplateModel
from ui.model.files import FileModel
from ui.model.mode import ViewMode
from ui.functions import frame_widget
from ui.widgets.listview_files import FilesListView
from ui.widgets.multi_editor_tab.actions import RevertAction
from ui.widgets.treeview.treeview import TreeView
from ui.window.diffs.actions import DeleteNewFileAction, RestoreDeletedFileAction
from ui.window.diffs.model import DeletedFileModel
from ui.widgets.parameditor.editor import ParameterEditor

TABNAME_PARAMS = 'Parameters'
TABNAME_FILES = 'Common blocks and files'


class TmpAction(AbstractAction):
    def __init__(self, editor: ParameterEditor, parent):
        super().__init__(Icon.CARDS, 'tmp', 'tmp', parent, lambda: self._print(editor))

    def _print(self, editor):
        if editor.data is None:
            print('--- no data ---')
        else:
            for param in editor.data.parameters:
                print(f'{param} dirty? {param.dirty}')
                for child in param.children:
                    print(f'    {child} dirty? {child.dirty}')


class TabDiffs(AbstractCardTab):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(Datamodel.instance.collection, ViewMode.DIFFS, parent)
        # TBD: include parameterised template changes - including if only parameters have changed
        #  model - should respond to parametersid collection edits :: revert does not appear to do that
        # TBD: enabled editor Revert button if only params have changed
        model = CardTemplateModel(Datamodel.instance.parameterised, ViewMode.DIFFS.editable_filter)
        self._parameterised = TreeView()
        self._parameterised.setModel(model)
        self._table = ParameterEditor(ViewMode.DIFFS, self)
        self._editors.addTab(self._table, TABNAME_PARAMS)
        self._files = FilesListView()
        self._files.setModel(FileModel(lambda x: x.dirty and not x.deleted))
        self._deleted = FilesListView()
        self._deleted.setModel(DeletedFileModel())
        self._editors.add_editor(TABNAME_FILES, ViewMode.DIFFS)
        self._editors.setTabVisible(TABNAME_FILES, False)

        toolbar1 = AbstractToolBar()

        toolbar2 = AbstractToolBar(editors=self._editors)
        toolbar2.add_editor_actions(self)
        toolbar2.add_tree_actions(self._table, self)
        toolbar2.add_spacer()
        toolbar2.add_mode_toggle_switch(self)
        toolbar2.addAction(RevertAction(self._editors, self))
        toolbar2.addAction(TmpAction(self._table, self))

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel('Card Templates'))
        layout.addWidget(frame_widget(self._templates))
        layout.addWidget(QLabel('Parameterised Templates'))
        layout.addWidget(frame_widget(self._parameterised))
        layout.addLayout(self._file_section_title('Files', 'Delete new file', DeleteNewFileAction(self._files)))
        layout.addWidget(frame_widget(self._files))
        layout.addLayout(self._file_section_title('Deleted files', 'Undo file deletion',
                                                  RestoreDeletedFileAction(self._deleted)))
        layout.addWidget(frame_widget(self._deleted))
        lhs = QWidget()
        lhs.setLayout(layout)

        layout = QGridLayout()
        layout.addWidget(toolbar1, 0, 0)
        layout.addWidget(toolbar2, 0, 1)
        layout.addWidget(lhs, 1, 0)
        layout.addWidget(self._editors, 1, 1)
        layout.setColumnStretch(0, 0)
        layout.setColumnStretch(1, 1)
        self.setLayout(layout)

        for datastore in [Datamodel.instance.includes, Datamodel.instance.stylesheets, Datamodel.instance.scripts]:
            self._files.model().add_datastore(datastore)
            self._deleted.model().add_datastore(datastore)
            # noinspection PyUnresolvedReferences
            datastore.collector.edited.connect(self.update_status_bar)
            # noinspection PyUnresolvedReferences
            datastore.collector.deleted.connect(self.update_status_bar)

        self._parameterised.selection.connect(self._selected_parameterised_template_changed)
        self._files.selection.connect(self._selected_file_changed)
        self._deleted.selection.connect(self._selected_deleted_changed)

    def update_status_bar(self) -> None:
        if self.isVisible():
            item = self._get_selected_file()
            if item is not None:
                self.message.emit(item.filename)
                self.chars.emit(len(item.contents()))
                self.diffs.emit(item.diffs().n)
                return

            item = self._parameterised.selected
            if item is not None:
                self._update_status_bar(self._parameterised)
            else:
                super().update_status_bar()

    def _set_editor_state(self, mode: ViewMode = None) -> None:
        super()._set_editor_state(ViewMode.DIFFS)

        item = self._parameterised.selected
        if item is not None:
            if isinstance(item, NoteType):
                self._editors.set_tabs_data([None, None, None])
                # TBD: should be managed by MultiEditorTab
                self._table.data = item
                self._table.mode = self.mode
                self._editors.setTabsVisible(False)
            elif isinstance(item, CardTemplate):
                self._editors.set_tabs_data([item.front, item.back, item.model.styling])
                # TBD: should be managed by MultiEditorTab
                self._table.data = item
                self._table.mode = self.mode
                if mode is None:
                    mode = self._mode
                # hide sides that do not match the search text or editor mode
                for name in ['Front', 'Back', 'Styling', TABNAME_PARAMS]:
                    self._editors.setTabVisible(name, self._is_editor_visible(mode, self._editors[name]))

        item = self._get_selected_file()
        if item is None:
            self._editors[TABNAME_FILES].data = None
            self._editors.setTabVisible(TABNAME_FILES, False)
        else:
            self._editors[TABNAME_FILES].data = item
            self._editors.setTabsVisible(False)
            self._editors.setTabVisible(TABNAME_FILES, ViewMode.DIFFS.editor_visible(item))

    def _get_selected_file(self) -> TextFile | None:
        item = self._files.selected
        return self._deleted.selected if item is None else item

    def _selected_card_template_changed(self) -> None:
        if self._templates.selected is None:
            self._select_first_available_item([self._parameterised, self._files, self._deleted])
        else:
            self._clear_selections([self._parameterised, self._files, self._deleted])
        self._set_editor_state()
        self.update_status_bar()

    def _selected_parameterised_template_changed(self) -> None:
        if self._parameterised.selected is None:
            self._select_first_available_item([self._templates, self._files, self._deleted])
        else:
            self._clear_selections([self._templates, self._files, self._deleted])
        self._set_editor_state()
        self.update_status_bar()

    def _selected_file_changed(self) -> None:
        if self._files.selected is None:
            self._select_first_available_item([self._templates, self._parameterised, self._deleted])
        else:
            self._clear_selections([self._templates, self._parameterised, self._deleted])
        self._set_editor_state()
        self.update_status_bar()

    def _selected_deleted_changed(self) -> None:
        if self._deleted.selected is None:
            self._select_first_available_item([self._templates, self._parameterised, self._files])
        else:
            self._clear_selections([self._templates, self._parameterised, self._files])
        self._set_editor_state()
        self.update_status_bar()

    def _select_first_available_item(self, views: list[TreeView | FilesListView]) -> None:
        for view in views:
            if view.model().rowCount() > 0:
                view.select_first_item()
                return

        # nothing is selected so clear state of editors
        self._editors.set_tabs_data([None, None, None, None])
        self._editors.setTabsVisible(False)

    @staticmethod
    def _clear_selections(views: list[TreeView | FilesListView]) -> None:
        for view in views:
            with QSignalBlocker(view):
                view.clearSelection()
                view.setCurrentIndex(QModelIndex())

    @staticmethod
    def _file_section_title(text: str, tooltip: str, action: QAction) -> QHBoxLayout:
        button = QToolButton()
        button.setMinimumWidth(5)
        button.setIcon(Icon.UNDO.icon)
        button.setFixedSize(20, 20)
        button.setAutoRaise(True)
        button.setToolTip(tooltip)
        button.setDefaultAction(action)
        layout = QHBoxLayout()
        layout.addWidget(QLabel(text))
        layout.addWidget(button)
        layout.setStretch(0, 1)
        layout.setStretch(1, 0)
        return layout
