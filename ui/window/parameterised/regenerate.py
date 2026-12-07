import logging

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox

from model.anki.side import CardTemplateSide
from model.datamodel import Datamodel
from model.anki.note import NoteType
from model.settings import Settings
from model.anki.template import CardTemplate
from model.variable import Variable
from ui.abstract_action import AbstractAction
from ui.icon import Icon
from ui.states import Or
from ui.widgets.treeview.treeview import TreeView
from model.parameter import Parameter
from ui.window.parameterised.states import TemplateIsSelected, ModelHasTemplates


class RegenerateAction(AbstractAction):
    def __init__(self, treeview: TreeView, parent: QObject | None = None):
        text = 'Regenerate Anki card templates from parameterised templates'
        super().__init__(Icon.REGENERATE, 'Regenerate templates', text, parent)
        self.state_manager(Or([TemplateIsSelected(treeview), ModelHasTemplates(treeview)]))
        self._treeview = treeview

    def _execute(self) -> None:
        item = self._treeview.selected

        # find anki note type to add generated templates to
        model = self._find_anki_model(item if isinstance(item, NoteType) else item.model)
        if model is None:
            msg = f'Anki collection does not have a {item.model} note type'
            logging.info(msg)
            QMessageBox.warning(self._treeview, 'Regenerate templates', msg)
            return

        if isinstance(item, NoteType):
            for template in item.templates:
                self._regenerate_template(model, template)
        elif isinstance(item, CardTemplate):
            self._regenerate_template(model, item)

    @staticmethod
    def _find_anki_model(item: NoteType) -> NoteType | None:
        for m in Datamodel.instance.collection.data:
            if m.name == item.name:
                return m
        return None

    def _regenerate_template(self, model: NoteType, item: CardTemplate) -> None:
        # get sets of parameter values to be used
        sets = []
        for param in item.parameters:
            for s in param.expand():
                sets.append(s)

        if len(sets) > 0:
            with Datamodel.instance.collection.collector as collector:
                # generate templates
                for params in sets:
                    name = self._substitute_parameters(item.name, params)
                    logging.debug(f'generating {name}')
                    # update template if already exists, otherwise create a new one
                    template = model[name]
                    if template is None:
                        template = CardTemplate(model, name, None, None)

                    # replace all parameters and variables
                    template.front.replace_all(self._substitute_values(item.front, params, item.variables))
                    template.back.replace_all(self._substitute_values(item.back, params, item.variables))

                    # insert or update common blocks
                    self._insert_or_update_common_blocks(template)

                    # add generated template to anki note type
                    if template.new:
                        model.templates.append(template)
                        collector.was_added(template)

    @staticmethod
    def _insert_or_update_common_blocks(item: CardTemplate) -> None:
        # ... note that this includes any unsaved updates to common blocks
        for include in Datamodel.instance.includes:
            for side in item.sides:
                side.update(include)

    def _substitute_values(self, side: CardTemplateSide, params: list[Parameter], variables: list[Variable]) -> str:
        # first replace all parameters
        s = self._substitute_parameters(side.contents(), params)
        # ... then when all parameters replaced replace variables
        return self._substitute_variables(s, variables)

    def _substitute_parameters(self, s: str, params: list[Parameter]) -> str:
        for param in params:
            mapping = Settings.instance.mapping_start_marker + param.name + Settings.instance.mapping_end_marker
            while mapping in s:
                start = s.find(mapping)
                end = start + len(mapping)
                s = s[:start] + param.mapping + s[end:]

            variable = Settings.instance.parameter_start_marker + param.name + Settings.instance.parameter_end_marker
            while variable in s:
                start = s.find(variable)
                end = start + len(variable)
                s = s[:start] + param.value + s[end:]

        if Settings.instance.parameter_start_marker in s or Settings.instance.mapping_start_marker in s:
            return self._substitute_parameters(s, params)
        else:
            return s

    def _substitute_variables(self, s: str, variables: list[Variable]) -> str:
        for v in variables:
            variable = Settings.instance.variable_start_marker + v.name + Settings.instance.variable_end_marker
            while variable in s:
                start = s.find(variable)
                end = start + len(variable)
                s = s[:start] + v.value + s[end:]

        return self._substitute_variables(s, variables) if Settings.instance.variable_start_marker in s else s
