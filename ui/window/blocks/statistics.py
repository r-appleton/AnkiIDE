from PySide6.QtCore import QObject

from model.datamodel import Datamodel
from ui.abstract_action import AbstractStatisticsAction
from ui.widgets.listview_files import FilesListView


class IncludesStatisticsAction(AbstractStatisticsAction):
    def __init__(self, listview: FilesListView, parent: QObject | None = None):
        super().__init__('Display common block statistics', parent)
        self._listview = listview

    def _stats(self) -> str:
        data = Datamodel.instance.includes.stats
        s = [
            f'    Common blocks - total:     {data.total_includes}',
            f'    Common blocks - new:       {data.new_includes}',
            f'    Common blocks - not saved: {data.changed_includes}',
        ]
        item = self._listview.selected
        if item is not None:
            data = Datamodel.instance.collection.stats([item])
            s.append('')
            s.append(f'    {item} uses:')
            s.append(f'        total:   {data.total_injections}')
            s.append(f'        new:     {data.new_injections}')
            s.append(f'        deleted: {data.deleted_injections}')

        return '\n'.join(s)