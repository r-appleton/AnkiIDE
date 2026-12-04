import logging
from typing import cast

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox, QInputDialog

from model.datamodel import Datamodel
from model.datastores.collection import Collection
from model.anki.template import CardTemplate
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import And
from ui.widgets.parameditor.editor import ParameterEditor
from ui.widgets.texteditor.editor import TextEditor
from ui.functions import select_object
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode, HasData
from ui.widgets.multi_editor_tab.tab import MultiEditorTab
from ui.widgets.treeview.states import TreeViewSelectedIsTemplate, TreeViewHasData
from ui.widgets.treeview.treeview import TreeView
from ui.window.parameterised.dialog import DialogParameter
from ui.window.parameterised.states import ParameterIsSelected, TemplateIsSelected, ModelIsSelected


class InsertBlockMarkersAction(AbstractAction):
    def __init__(self, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_INSERT, 'Insert block', 'Insert common block', parent)
        selected = EditorTabIsSelected(editors, ['Front', 'Back'])
        self.state_manager(And([selected, ContentMode(editors), HasData(editors)]))
        self.visibility_manager(selected)
        self._editors = editors

    def _execute(self) -> None:
        include = select_object(self.parent(), Datamodel.instance.includes.data, 'Insert Common Block', 'Common Block')
        if include is not None:
            editor = cast(TextEditor, self._editors.editor)
            indent = editor.textCursor().positionInBlock()
            whitespace = ' ' * indent if indent > 0 else ''
            text = f'{include.start_marker}\n{whitespace}{include.end_marker}'
            editor.insertPlainText(text)


class NewParameterAction(AbstractAction):
    def __init__(self, table: ParameterEditor, treeview: TreeView, editors: MultiEditorTab,
                 parent: QObject | None = None):
        super().__init__(Icon.PARAMETER, 'Add parameter', 'Add new parameter', parent)
        selected = EditorTabIsSelected(editors, ['Parameters'])
        self.state_manager(And([selected, TreeViewSelectedIsTemplate(treeview), TreeViewHasData(table),
                                ContentMode(editors)]))
        self.visibility_manager(selected)
        self._table = table
        self._treeview = treeview

    def _execute(self) -> None:
        DialogParameter(self._table, self.parent()).exec()


class DeleteParameterAction(AbstractAction):
    def __init__(self, table: ParameterEditor, treeview: TreeView, editors: MultiEditorTab,
                 parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete parameter', 'Delete parameter', parent)
        selected = EditorTabIsSelected(editors, ['Parameters'])
        self.state_manager(And([selected, TreeViewHasData(table), ParameterIsSelected(table), ContentMode(editors)]))
        self.visibility_manager(selected)
        self._table = table
        self._treeview = treeview

    def _execute(self) -> None:
        template = self._treeview.selected
        if isinstance(template, CardTemplate):
            item = self._table.selected
            param = item.data()[0]
            reply = QMessageBox.question(None,
                                         'Delete Parameter',
                                         f'Delete {param}?',
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                         QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                if item.parent() is None:
                    logging.debug(f'deleting top level parameter {param}')
                    template.parameters.remove(param)
                    self._table.model().removeRow(item.row())
                else:
                    logging.debug(f'deleting {param} from {item.parent()}')
                    item.parent().data()[0].children.remove(param)
                    item.parent().removeRow(item.row())


class NewTemplateAction(AbstractAction):
    def __init__(self, collection: Collection, treeview: TreeView, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_NEW, 'New template', 'Add new parameterised template', parent)
        self.state_manager(ModelIsSelected(treeview))
        self._collection = collection
        self._treeview = treeview

    def _execute(self) -> None:
        names = [t.name for t in self._treeview.selected.templates]
        name, ok = QInputDialog.getText(self.parent().parent(), 'New Template', 'Name:')
        if ok:
            # name must be unique
            if name in names:
                QMessageBox.information(self.parent(), 'New Template', f'{name} already exists')
            else:
                template = CardTemplate(self._treeview.selected, name, None, None, True)
                with self._collection.collector as collector:
                    # only add to data store: file is created when all data is saved
                    self._treeview.selected.templates.append(template)
                    collector.was_added(template)


class DeleteTemplateAction(AbstractAction):
    def __init__(self, collection: Collection, treeview: TreeView, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete template', 'Delete parameterised template', parent)
        self.state_manager(TemplateIsSelected(treeview))
        self._collection = collection
        self._treeview = treeview

    def _execute(self) -> None:
        template = self._treeview.selected
        with self._collection.collector as collector:
            template.model.templates.remove(template)
            collector.was_deleted(template)
