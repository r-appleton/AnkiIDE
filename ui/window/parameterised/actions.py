import logging
from typing import cast

from PySide6.QtCore import QObject, Qt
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
from ui.widgets.multi_editor_tab.states import EditorTabIsSelected, ContentMode, HasData, EditorDataIsTemplate
from ui.widgets.multi_editor_tab.tab import MultiEditorTab, TABNAME_PARAMS, TABNAME_VARS
from ui.widgets.treeview.states import TreeViewHasData
from ui.widgets.treeview.treeview import TreeView
from ui.widgets.var_editor import VariableEditor
from ui.window.parameterised.dialog_param import DialogParameter
from ui.window.parameterised.dialog_var import DialogVariable
from ui.window.parameterised.states import ParameterIsSelected, TemplateIsSelected, ModelIsSelected, \
    VariableIsSelected, TableHasData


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
    def __init__(self, table: ParameterEditor, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.PARAMETER, 'Add parameter', 'Add new parameter', parent)
        selected = EditorTabIsSelected(editors, [TABNAME_PARAMS])
        self.state_manager(And([selected, EditorDataIsTemplate(editors), ContentMode(editors)]))
        self.visibility_manager(selected)
        self._table = table

    def _execute(self) -> None:
        DialogParameter(self._table, self.parent()).exec()


class DeleteParameterAction(AbstractAction):
    def __init__(self, table: ParameterEditor, treeview: TreeView, editors: MultiEditorTab,
                 parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete parameter', 'Delete parameter', parent)
        selected = EditorTabIsSelected(editors, [TABNAME_PARAMS])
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


class NewVariableAction(AbstractAction):
    def __init__(self, editor: VariableEditor, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.PARAMETER, 'Add variable', 'Add new variable', parent)
        selected = EditorTabIsSelected(editors, [TABNAME_VARS])
        self.state_manager(And([selected, EditorDataIsTemplate(editors), ContentMode(editors)]))
        self.visibility_manager(selected)
        self._editor = editor

    def _execute(self) -> None:
        DialogVariable(self._editor, self.parent()).exec()


class DeleteVariableAction(AbstractAction):
    def __init__(self, editor: VariableEditor, editors: MultiEditorTab, parent: QObject | None = None):
        super().__init__(Icon.BLOCK_DELETE, 'Delete variable', 'Delete variable', parent)
        selected = EditorTabIsSelected(editors, [TABNAME_VARS])
        self.state_manager(And([selected, TableHasData(editor), VariableIsSelected(editor), ContentMode(editors)]))
        self.visibility_manager(selected)
        self._editor = editor

    def _execute(self) -> None:
        if self._editor.data is not None:
            with Datamodel.instance.parameterised.collector as collector:
                for item in self._editor.selectedItems():
                    logging.debug(f'deleting variable: {self._editor.item(item.row(), 0).text()}')
                    self._editor.item(item.row(), 1).data(Qt.ItemDataRole.UserRole).delete()
                    collector.was_edited(self._editor.data)
