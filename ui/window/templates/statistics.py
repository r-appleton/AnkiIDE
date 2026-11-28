from PySide6.QtCore import QObject

from model.datastores.collection import Collection
from model.datamodel import Datamodel
from ui.abstract_action import AbstractStatisticsAction


class CardTemplateStatisticsAction(AbstractStatisticsAction):
    def __init__(self, collection: Collection, parent: QObject | None = None):
        super().__init__('Display card template statistics', parent)
        self._collection = collection

    def _stats(self) -> str:
        data = self._collection.stats(Datamodel.instance.includes.data)
        s = [
            f'    Note types:                  {data.total_models}',
            f'    Card templates - total:      {data.total_templates}',
            f'    Card templates - not saved:  {data.changed_templates}',
            '',
            f'    Common block uses - total:   {data.total_injections}',
            f'    Common block uses - new:     {data.new_injections}',
            f'    Common block uses - deleted: {data.deleted_injections}'
        ]
        return '\n'.join(s)
