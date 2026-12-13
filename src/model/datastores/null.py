from typing import Any

from model.collector import Collector
from model.datastores.datastore import Datastore


class NullDatastore(Datastore[Any]):
    def __init__(self, collector: type(Collector)):
        super().__init__(collector)

    def find(self, text) -> list[Any]:
        return []

    def replace(self, old_text: str, new_text: str) -> None:
        pass

    def revert(self) -> None:
        pass

    def apply(self) -> None:
        pass
