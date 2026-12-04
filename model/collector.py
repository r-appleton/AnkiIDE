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
                template = CardTemplate(model, item.name, None, None, item.parameterised)
                model.templates.append(template)
        elif isinstance(item, CardTemplateSide):
            model = Collector._get_new_or_existing_model(data, item.template.model)
            for template in model.templates[:]:
                if template.name == item.template.name:
                    # update existing template
                    t = Collector._template_for_side(model, template, item)
                    model.templates.remove(template)
                    model.templates.append(t)
                    return
            # new template
            model.templates.append(Collector._template_for_side(model, None, item))

    @staticmethod
    def _template_for_side(model: NoteType, existing: CardTemplate | None, item: CardTemplateSide) -> CardTemplate:
        parameterised = item.template.parameterised
        if item.name == 'Front':
            back = None if existing is None else existing.back.contents()
            return CardTemplate(model, item.template.name, item.template.front.contents(), back, parameterised)
        else:
            front = None if existing is None else existing.front.contents()
            return CardTemplate(model, item.template.name, front, item.template.back.contents(), parameterised)

    @staticmethod
    def _get_new_or_existing_model(data: list[NoteType], value: NoteType) -> NoteType:
        if value in data:
            return data[data.index(value)]
        else:
            model = NoteType(value.name, NullDataLoader())
            data.append(model)
            return model
