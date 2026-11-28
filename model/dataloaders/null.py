from model.dataloaders.dataloader import DataLoader, Transaction
from model.note import NoteType
from model.parameter import Parameter
from model.styling import Styling
from model.template import CardTemplate
from model.text import EditableText


class NullDataLoader(DataLoader):
    def version(self) -> int:
        return 1

    def models(self) -> list[NoteType]:
        return []

    def fields(self, model: NoteType) -> list[str]:
        return []

    def styling(self, model: NoteType) -> EditableText:
        return Styling(model)

    def templates(self, model: NoteType) -> list[CardTemplate]:
        return []

    def parameters(self, template: CardTemplate) -> list[Parameter]:
        return []

    def transaction(self) -> Transaction:
        return Transaction()
