from model.dataloaders.dataloader import DataLoader, Transaction
from model.anki.note import NoteType
from model.list import DataItemList
from model.parameter import Parameter
from model.anki.styling import Styling
from model.anki.template import CardTemplate
from model.text import EditableText
from model.variable import Variable


class NullDataLoader(DataLoader):
    def version(self) -> int:
        return 1

    def models(self) -> list[NoteType]:
        return []

    def fields(self, model: NoteType) -> list[str]:
        return []

    def styling(self, model: NoteType) -> EditableText:
        return Styling(model)

    def templates(self, model: NoteType) -> DataItemList[CardTemplate]:
        return DataItemList()

    def parameters(self, template: CardTemplate) -> DataItemList[Parameter]:
        return DataItemList()

    def variables(self, template: CardTemplate) -> DataItemList[Variable]:
        return DataItemList()

    def transaction(self) -> Transaction:
        return Transaction()
