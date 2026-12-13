from functools import total_ordering
from typing import Self

from model.dataloaders.dataloader import DataLoader
from model.item import DataItem
from model.list import DataItemList
from model.text import EditableText
from model.anki.styling import Styling
from model.anki.template import CardTemplate


@total_ordering
class NoteType(DataItem):
    def __init__(self, name: str, dataloader: DataLoader, new: bool = False):
        super().__init__(new)
        self.name = name
        self._dataloader = dataloader
        self._fields: list[str] | None = None
        self._templates: DataItemList[CardTemplate] | None = None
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
    def dirty(self) -> bool:
        return super().dirty or self.styling.dirty or self.templates.dirty

    @property
    def dataloader(self) -> DataLoader:
        return self._dataloader

    @property
    def fields(self) -> list[str]:
        if self._fields is None:
            self._fields = self._dataloader.fields(self)
        return self._fields

    @property
    def templates(self) -> DataItemList[CardTemplate]:
        if self._templates is None:
            self._templates = self._dataloader.templates(self)
        return self._templates

    @property
    def styling(self) -> EditableText:
        if self._styling is None:
            self._styling = self.dataloader.styling(self)
        return self._styling

    def revert(self) -> bool:
        if super().revert():
            self._fields = None
            self._styling.revert()
            # also removes any new templates generated from parameters
            self._templates.revert()
            return True
        return False

    def saved(self) -> None:
        super().saved()
        self.styling.saved()
        self._templates.saved()
