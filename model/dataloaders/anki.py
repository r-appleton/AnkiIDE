from __future__ import annotations

import json
import logging
import sys
import urllib.error
import urllib.request
from typing import TYPE_CHECKING

from model.dataloaders.dataloader import DataLoader, Transaction
from model.list import DataItemList
from model.text import EditableText
from model.parameter import Parameter
from model.settings import Settings
from model.anki.styling import Styling
from model.anki.template import CardTemplate
from model.variable import Variable

if TYPE_CHECKING:
    from model.anki.note import NoteType


class AnkiDataLoaderTransaction(Transaction):
    def save(self, model: NoteType) -> list[CardTemplate]:
        saved = []
        if model.dirty:
            logging.debug(f'{model} saving data to Anki')
            # note that AnkiConnect only updates cards and sides included in the update request
            data = {}
            for template in model.templates:
                if template.dirty:
                    saved.append(template)
                    if template.new:
                        # add new template (generated from parameters)
                        params = {'name': template.name}
                        for side in [template.front, template.back]:
                            params[side.name] = side.contents()
                            side.saved()
                        AnkiDataLoader.anki('modelTemplateAdd', {'modelName': model.name, 'template': params})
                    else:
                        data[template.name] = {}
                        for side in [template.front, template.back]:
                            if side.dirty:
                                data[template.name][side.name] = side.contents()
                                side.saved()

            AnkiDataLoader.anki('updateModelTemplates', {'model': {'name': model.name, 'templates': data}})
            if model.styling.dirty:
                params = {'model': {'name': model.name, 'css': model.styling.contents()}}
                AnkiDataLoader.anki('updateModelStyling', params)
                model.styling.saved()
        return saved


class AnkiDataLoader(DataLoader):
    @staticmethod
    def anki(action: str, params=None):
        # ============================================================
        # AnkiConnect
        # ============================================================
        # ANKICONNECT_URL = "http://127.0.0.1:8765"
        url = Settings.instance.anki_connect_url
        request = {'action': action, 'version': 6}

        if params is not None:
            request['params'] = params

        req = urllib.request.Request(
            url,
            data=json.dumps(request).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
        )

        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
        except urllib.error.URLError as x:
            print(f'ERROR: Cannot connect to AnkiConnect at {url}', file=sys.stderr)
            print(f'Details: {x}', file=sys.stderr)
            print('Make sure Anki Desktop is running and AnkiConnect is installed.', file=sys.stderr)
            sys.exit(1)

        if result.get('error') is not None:
            raise RuntimeError(result['error'])

        return result['result']

    def version(self) -> int:
        return self.anki('version')

    def models(self) -> list[NoteType]:
        logging.debug('loading Anki note types')
        from model.anki.note import NoteType
        return [NoteType(name, self) for name in self.anki('modelNames')]

    def fields(self, model: NoteType) -> list[str]:
        logging.debug(f'{model} loading fields from Anki')
        return [name for name in self.anki('modelFieldNames', {'modelName': model.name})]

    def styling(self, model: NoteType) -> EditableText:
        logging.debug(f'{model} loading styling from Anki')
        styling = self.anki('modelStyling', {'modelName': model.name})['css']
        return Styling(model, styling)

    def templates(self, model: NoteType) -> DataItemList[CardTemplate]:
        logging.debug(f'{model} loading Anki templates')
        data = self.anki('modelTemplates', {'modelName': model.name})
        templates = DataItemList()
        templates.extend([CardTemplate(model, name, sides['Front'], sides['Back']) for name, sides in data.items()])
        return templates

    def parameters(self, template: CardTemplate) -> DataItemList[Parameter]:
        return DataItemList()

    def variables(self, template: CardTemplate) -> DataItemList[Variable]:
        return DataItemList()

    def transaction(self) -> Transaction:
        return AnkiDataLoaderTransaction()
