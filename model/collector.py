from __future__ import annotations

from typing import Self, TypeVar, TYPE_CHECKING

from model.dataloaders.null import NullDataLoader

from model.anki.note import NoteType
from model.anki.styling import Styling
from model.anki.template import CardTemplateSide, CardTemplate
from model.text import EditableText
from model.files.textfile import TextFile

T = TypeVar('T')

if TYPE_CHECKING:
    from model.datastores.datastore import Datastore


class Collector[T]:
    def __init__(self, datastore: Datastore[T]):
        self._datastore = datastore
        self._was_dirty = False
        self._added: list[T] = []
        self._deleted: list[T] = []
        self._edited: list[T] = []

    def __str__(self) -> str:
        return f'{len(self.changes)} edited, {len(self.additions)} added, {len(self.deletions)} deleted'

    def __enter__(self) -> Self:
        self._was_dirty = self._datastore.dirty
        self._added = []
        self._deleted = []
        self._edited = []
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        print(f'    Note types updated: {len(self.changes)}')
        templates = []
        for model in self.changes:
            print(f'        {model}')
            templates.extend(model.templates)
        print()
        print(f'    Templates updated:  {len(templates)}')
        for template in templates:
            print(f'        {template.model} / {template}')
            for side in template.sides:
                print(f'            {side}')
        return False

    @property
    def additions(self) -> list[T]:
        return self._added

    @property
    def deletions(self) -> list[T]:
        return self._deleted

    @property
    def changes(self) -> list[T]:
        return self._edited

    def was_added(self, data: NoteType | CardTemplate | EditableText) -> None:
        self._append_data(self._added, data)

    def was_deleted(self, data: NoteType | CardTemplate | EditableText) -> None:
        self._append_data(self._deleted, data)

    def was_edited(self, data: NoteType | CardTemplate | EditableText) -> None:
        self._append_data(self._edited, data)

    @staticmethod
    def _append_data(data: list[NoteType | TextFile], item: NoteType | CardTemplate | EditableText) -> None:
        if isinstance(item, TextFile):
            if item not in data:
                data.append(item)
        elif isinstance(item, NoteType):
            if item not in data:
                data.append(NoteType(item.name, NullDataLoader()))
        elif isinstance(item, Styling):
            model = Collector._get_new_or_existing_model(data, item.model)
            model._styling = Styling(model, item.contents())
        elif isinstance(item, CardTemplate):
            model = Collector._get_new_or_existing_model(data, item.model)
            if item.name not in [t.name for t in model.templates]:
                t = CardTemplate(model, item.name, None, None, item.parameterised)
                if item.new:
                    # for new templates the new side information must be passed on
                    t.front.replace_all(item.front.contents())
                    t.back.replace_all(item.back.contents())
                model.add(t)
        elif isinstance(item, CardTemplateSide):
            model = Collector._get_new_or_existing_model(data, item.template.model)
            # if exists, update existing template
            for template in model.templates[:]:
                if template.name == item.template.name:
                    if item.name == 'Front':
                        back = template.back.contents()
                        t = CardTemplate(model, item.template.name, item.contents(), back, item.template.parameterised)
                    else:
                        front = template.front.contents()
                        t = CardTemplate(model, item.template.name, front, item.contents(), item.template.parameterised)
                    model.delete(template)
                    model.add(t)
                    return

            # else create new template, ensuring that the sides are marked as 'new'
            if item.name == 'Front':
                t = CardTemplate(model, item.template.name, None, None, item.template.parameterised)
                t.front.replace_all(item.contents())
            else:
                t = CardTemplate(model, item.template.name, None, None, item.template.parameterised)
                t.back.replace_all(item.contents())
            model.add(t)

    @staticmethod
    def _get_new_or_existing_model(data: list[NoteType], value: NoteType) -> NoteType:
        if value in data:
            return data[data.index(value)]
        else:
            model = NoteType(value.name, NullDataLoader())
            data.append(model)
            return model
