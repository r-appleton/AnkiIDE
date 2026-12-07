import logging

from PySide6.QtWidgets import QGridLayout, QWidget

from model.datamodel import Datamodel
from model.text import EditableText
from model.anki.template import CardTemplate
from ui.abstract_card_tab import AbstractCardTab
from ui.abstract_toolbar import AbstractToolBar
from ui.widgets.multi_editor_tab.actions import RevertAction
from ui.widgets.multi_editor_tab.editor import Editor
from ui.widgets.multi_editor_tab.highlight_role import HighlightRole
from ui.widgets.multi_editor_tab.tab import TABNAME_PARAMS, TABNAME_VARS
from ui.widgets.texteditor.editor import TextEditor
from ui.model.mode import ViewMode
from ui.functions import frame_widget
from ui.widgets.multi_editor_tab.highlights import Highlight
from ui.widgets.var_editor import VariableEditor
from ui.window.parameterised.actions import InsertBlockMarkersAction, NewParameterAction, DeleteParameterAction, \
    NewTemplateAction, DeleteTemplateAction, NewVariableAction, DeleteVariableAction
from ui.window.parameterised.regenerate import RegenerateAction
from ui.window.parameterised.block_delete import DeleteBlockContentsAction
from ui.widgets.parameditor.editor import ParameterEditor
from ui.window.templates.actions import BlockHighlightAction, CardTemplateStatisticsAction


class TabParameterised(AbstractCardTab):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(Datamodel.instance.parameterised, ViewMode.CONTENT, parent)
        self._highlight = None

        # sort parameterised templates by name
        self._templates.model().sort(0)

        self._params = ParameterEditor(self.mode, self)
        self._editors.addTab(self._params, TABNAME_PARAMS)

        self._vars = VariableEditor(self.mode, self)
        self._editors.addTab(self._vars, TABNAME_VARS)

        toolbar1 = AbstractToolBar()
        toolbar1.addAction(NewTemplateAction(Datamodel.instance.parameterised, self._templates, self))
        toolbar1.addAction(DeleteTemplateAction(Datamodel.instance.parameterised, self._templates, self))
        toolbar1.addAction(RegenerateAction(self._templates, self))
        self._search = toolbar1.add_search_actions('Search for templates containing', 100, self)
        self._search.search.connect(self._find)
        self._search.replace.connect(lambda t: Datamodel.instance.collection.replace(t[0], t[1]))

        toolbar2 = AbstractToolBar(editors=self._editors)
        toolbar2.add_editor_actions(self)
        toolbar2.addAction(InsertBlockMarkersAction(self._editors, self))
        toolbar2.addAction(DeleteBlockContentsAction(self._editors, self))
        toolbar2.addAction(BlockHighlightAction(self._editors, self))
        toolbar2.add_separator(['Front', 'Back'])
        toolbar2.add_tree_actions(self._params, self)
        toolbar2.addAction(NewParameterAction(self._params, self._editors))
        toolbar2.addAction(DeleteParameterAction(self._params, self._templates, self._editors))
        # nb. inplace editing used for editing parameter values
        toolbar2.add_separator([TABNAME_PARAMS])
        toolbar2.addAction(NewVariableAction(self._vars, self._editors))
        toolbar2.addAction(DeleteVariableAction(self._vars, self._editors))
        # nb. inplace editing used for editing variable values
        toolbar2.add_separator([TABNAME_VARS])
        toolbar2.add_spacer()
        toolbar2.add_mode_toggle_switch(self)
        toolbar2.addAction(CardTemplateStatisticsAction(Datamodel.instance.parameterised, self))
        toolbar2.addAction(RevertAction(self._editors, self))

        layout = QGridLayout()
        layout.addWidget(toolbar1, 0, 0)
        layout.addWidget(toolbar2, 0, 1)
        layout.addWidget(frame_widget(self._templates), 1, 0)
        layout.addWidget(self._editors, 1, 1)
        layout.setColumnStretch(0, 0)
        layout.setColumnStretch(1, 1)
        self.setLayout(layout)

    def _set_editor_state(self, mode: ViewMode = None) -> None:
        super()._set_editor_state(mode)
        item = self._templates.selected
        self._params.data = item
        self._vars.data = item
        visible = item is not None and isinstance(item, CardTemplate)
        self._editors.setTabVisible(TABNAME_PARAMS, visible)
        self._editors.setTabVisible(TABNAME_VARS, visible)

    def _is_editor_visible(self, mode: ViewMode, editor: Editor) -> bool:
        if isinstance(editor, TextEditor):
            condition = self._search.text in editor.toPlainText() if self._search.text else True
            return condition and super()._is_editor_visible(mode, editor)
        else:
            return super()._is_editor_visible(mode, editor)

    def _find(self) -> None:
        logging.debug(f'finding notes containing: "{self._search.text}"')
        self._editors.highlights.remove(self._highlight)
        self._highlight = self._editors.highlights.append(Highlight(self._search.text, HighlightRole.FILTER))

        if self._search.text == '':
            # the card view is never filtered by diffs in this tab
            self._templates.filter = ViewMode.CONTENT.editable_filter
        else:
            self._templates.filter = lambda x: self._filter(x)
        self._set_editor_state()

    def _filter(self, x: EditableText) -> bool:
        if isinstance(x, CardTemplate):
            return x.front.find(self._search.text) or x.back.find(self._search.text)
        else:
            return x.find(self._search.text)
