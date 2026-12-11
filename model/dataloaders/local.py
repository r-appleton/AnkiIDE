from __future__ import annotations

import json
import logging
import sys
from json import JSONDecodeError
from pathlib import Path
from typing import TYPE_CHECKING, Self

from model.dataloaders.anki import AnkiDataLoader
from model.dataloaders.dataloader import DataLoader, Transaction
from model.list import DataItemList
from model.text import EditableText
from model.settings import Settings
from model.anki.side import CardTemplateSide
from model.anki.styling import Styling
from model.anki.template import CardTemplate
from model.variable import Variable
from ui.functions import unique
from model.parameter import Parameter

if TYPE_CHECKING:
    from model.anki.note import NoteType
    from model.datamodel import Datamodel


class LocalDataTransaction(Transaction):
    def __init__(self, dataloader: LocalDataLoader):
        self._dataloader = dataloader

    def __enter__(self) -> Self:
        self._data = {}
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        # --------------------------------------------------------
        # save json data to file
        # --------------------------------------------------------
        logging.debug(f'parameter data to save is:\n{json.dumps(self._data, indent=4, ensure_ascii=False)}')
        path = Path(Settings.instance.parameterised_config)
        with open(path, 'w', encoding='utf-8') as f:
            try:
                # noinspection PyTypeChecker
                json.dump(self._data, f, indent=4, ensure_ascii=False)
            except JSONDecodeError as x:
                msg = f'Cannot save parameterised template config to {path}\n{x}'
                logging.error(msg)
                sys.exit(1)
        self._dataloader.load()
        return False

    def save(self, model: NoteType) -> list[CardTemplate]:
        saved = []
        if model.parameterised and len(model.templates):
            if model.dirty:
                logging.debug(f'{model} saving parameterised data')
                self._data[model.name] = {'styling': model.styling.contents(), 'templates': {}}
                templates = self._data[model.name]['templates']
                for template in model.templates:
                    if not template.dirty:
                        # not changed, use original data
                        templates[template.name] = self._dataloader.data(model)['templates'][template.name]
                    else:
                        saved.append(template)
                        templates[template.name] = {}
                        templates[template.name]['front'] = self.__save_card_template_side(template.front)
                        templates[template.name]['back'] = self.__save_card_template_side(template.back)
                        templates[template.name]['params'] = self._save_parameters(template)
                        templates[template.name]['variables'] = self._save_variables(template)
                        logging.debug(f'{template} parameter data to be saved is\n{templates[template.name]['params']}')
                model.saved()
            else:
                # not changed, use original data
                self._data[model.name] = self._dataloader.data(model)
        return saved

    @staticmethod
    def __save_card_template_side(side: CardTemplateSide) -> str:
        # remove common block contents before saving (just leave markers)
        from model.datamodel import Datamodel
        for include in Datamodel.instance.includes:
            previous = []
            while side.contains(include):
                text = side.contents()
                start, end = side.get_block_position(text, include)
                # contains() finds block markers around empty content so check if this block was found before
                if start in previous:
                    # if we have then it means that all of the blocks have been processed
                    break
                previous.append(start)
                start, end, whitespace = include.adjust_to_block_contents(text, start, end)
                side.replace_all(text[:start] + whitespace + text[end:])
        contents = side.contents()
        side.saved()
        return contents

    @staticmethod
    def _save_parameters(template: CardTemplate) -> dict[str: list[str | list[list[[str | list[str]]]]]]:
        data = {'names': [], 'values': []}
        for param in template.parameters[:]:
            if param.deleted:
                template.parameters.remove(param)
            else:
                sets = param.expand()
                for i in range(0, len(sets)):
                    rows = []
                    for j in range(0, len(sets[i])):
                        rows.append([])
                        if len(data['names']) == j:
                            data['names'].append(sets[i][j].name)
                    for j in range(0, len(sets[i])):
                        values = []
                        for k in range(0, len(sets)):
                            values.append([sets[k][j].value, sets[k][j].mapping])
                        rows[j].extend(unique(values))
                    if rows not in data['values']:
                        data['values'].append(rows)
                param.saved()
        return data

    @staticmethod
    def _save_variables(template: CardTemplate) -> dict[str, str]:
        data = {}
        for v in template.variables[:]:
            if v.deleted:
                template.variables.remove(v)
            else:
                data[v.name] = v.value
                v.saved()
        return data


class LocalDataLoader(DataLoader):
    instance = None

    def __new__(cls):
        if cls.instance is None:
            LocalDataLoader.instance = super().__new__(cls)
        return cls.instance

    def __init__(self):
        self._data = {}
        self.load()
        self._delegate = AnkiDataLoader()

    def load(self) -> None:
        # --------------------------------------------------------
        # read data from json
        # --------------------------------------------------------
        filename = Settings.instance.parameterised_config
        if filename == '':
            logging.warning('no parameterised data config file has been set - no parameter data will be loaded')
        else:
            path = Path(filename)
            logging.debug(f'loading parameterised data from {path}')
            with open(path, 'r', encoding='utf-8') as f:
                try:
                    self._data = json.load(f)
                except JSONDecodeError as x:
                    msg = f'Cannot load parameterised template config from {path}\n{x}'
                    logging.error(msg)
                    sys.exit(1)

    def data(self, model: NoteType) -> dict:
        return self._data[model.name]

    def version(self) -> int:
        return 1

    def models(self) -> list[NoteType]:
        logging.debug('loading parameterised note types')
        from model.anki.note import NoteType
        return [NoteType(name, self) for name in self._data.keys()]

    def fields(self, model: NoteType) -> list[str]:
        return self._delegate.fields(model)

    def styling(self, model: NoteType) -> EditableText | None:
        logging.debug(f'{model} loading styling from parameterised data')
        # we only have styling for notes without parameterized cards
        return Styling(model, self._data[model.name]['styling'] if model.name in self._data else None)

    def templates(self, model: NoteType) -> DataItemList[CardTemplate]:
        logging.debug(f'{model} loading parameterised templates')
        found = DataItemList()
        if model.name in self._data:
            for name in self._data[model.name]['templates']:
                config = self._data[model.name]['templates'][name]
                template = CardTemplate(model, name, config['front'], config['back'], True)
                found.append(template)
        return found

    def parameters(self, template: CardTemplate) -> DataItemList[Parameter]:
        logging.debug(f'{template} loading parameters from parameterised data')
        parameters = DataItemList()
        # if new parameterised template no definition exists in the config file
        if template.model.name in self._data and template.name in self._data[template.model.name]['templates']:
            data = self._data[template.model.name]['templates'][template.name]['params']
            for values in data['values']:
                for i in range(0, len(data['names'])):
                    name = data['names'][i]
                    # it is assumed that the number of names and number of value sets matches
                    # (will do if saved from this tool)
                    for v in values[i]:
                        if i == 0:
                            # top-level parameter
                            # if value is a list it is a value + mapping pair
                            param = Parameter(None, name, v[0], v[1] if isinstance(v, list) else v)
                            parameters.append(param)
                        else:
                            for parent in parameters[-1].find(data['names'][i - 1]):
                                # if value is a list it is a value + mapping pair
                                Parameter(parent, name, v[0], v[1] if isinstance(v, list) else v)

        return parameters

    def variables(self, template: CardTemplate) -> DataItemList[Variable]:
        logging.debug(f'{template} loading variables from parameterised data')
        items = DataItemList()
        # if new parameterised template no variables exists in the config file
        if template.model.name in self._data and template.name in self._data[template.model.name]['templates']:
            for k, v in self._data[template.model.name]['templates'][template.name]['variables'].items():
                items.append(Variable(k, v))
        return items

    def transaction(self) -> Transaction:
        return LocalDataTransaction(self)
