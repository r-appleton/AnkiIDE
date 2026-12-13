from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING, Self

from model.list import DataItemList
from model.parameter import Parameter
from model.anki.styling import Styling
from model.anki.template import CardTemplate
from model.variable import Variable

if TYPE_CHECKING:
    from model.anki.note import NoteType


# class to enable data to be saved at once or note type by note type
# .... difference between Anki and parameterised data
class Transaction:
    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        return False

    @abstractmethod
    def save(self, model: NoteType) -> list[CardTemplate]:
        pass


class DataLoader:
    @abstractmethod
    def version(self) -> int:
        pass

    @abstractmethod
    def models(self) -> list[NoteType]:
        pass

    @abstractmethod
    def fields(self, model: NoteType) -> list[str]:
        pass

    @abstractmethod
    def styling(self, model: NoteType) -> Styling:
        pass

    @abstractmethod
    def templates(self, model: NoteType) -> DataItemList[CardTemplate]:
        pass

    @abstractmethod
    def parameters(self, template: CardTemplate) -> DataItemList[Parameter]:
        pass

    @abstractmethod
    def variables(self, template: CardTemplate) -> DataItemList[Variable]:
        pass

    @abstractmethod
    def transaction(self) -> Transaction:
        pass
