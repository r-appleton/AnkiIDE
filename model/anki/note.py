from functools import total_ordering
from typing import Self

from model.dataloaders.dataloader import DataLoader
from model.text import EditableText
from model.anki.styling import Styling
from model.anki.template import CardTemplate


@total_ordering
class NoteType:
    def __init__(self, name: str, dataloader: DataLoader):
        self.name = name
        self._dataloader = dataloader
        self._fields: list[str] | None = None
        self._templates: list[CardTemplate] | None = None
        self._styling: Styling | None = None

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return self.name

    def __hash__(self):
        return hash(self.name)

    def __eq__(self, other: Self) -> bool:
        return isinstance(other, NoteType) and self.name == other.name

    def __lt__(self, other: Self) -> bool:
        return self.name < other.name

    def __gt__(self, other: Self) -> bool:
        return self.name > other.name

    def __getitem__(self, name: str) -> CardTemplate | None:
        for template in self.templates:
            if template.name == name:
                return template
        return None

    @property
    def parameterised(self) -> bool:
        for template in self.templates:
            if template.parameterised:
                return True
        return False

    @property
    def new(self) -> bool:
        # styling will be new for a new note type
        # nb. new styling is never added to an existing note type
        return self.styling.new

    @property
    def dirty(self) -> bool:
        # card templates are always not dirty when first loaded
        if self._templates is not None:
            for template in self.templates:
                if template.dirty:
                    return True
        return self.styling.dirty

    @property
    def dataloader(self) -> DataLoader:
        return self._dataloader

    @property
    def fields(self) -> list[str]:
        if self._fields is None:
            self._fields = self._dataloader.fields(self)
        return self._fields

    @property
    def templates(self) -> list[CardTemplate]:
        if self._templates is None:
            self._templates = self._dataloader.templates(self)
        return self._templates

    @property
    def styling(self) -> EditableText:
        if self._styling is None:
            self._styling = self.dataloader.styling(self)
        return self._styling

    def revert(self) -> bool:
        if self.dirty:
            self._fields = None
            self._styling.revert()
            for template in self._templates[:]:
                # remove any new templates generated from parameters
                if template.new:
                    self.delete(template)
                else:
                    template.revert()
            return True
        return False

    def saved(self) -> None:
        self.styling.saved()
        for template in self._templates:
            template.saved()

    def add(self, template: CardTemplate) -> None:
        self._templates.append(template)

    def delete(self, template: CardTemplate) -> None:
        self._templates.remove(template)