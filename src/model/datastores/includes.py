from dataclasses import dataclass

from model.collector import Collector
from model.datastores.files import FileManager
from model.files.include import Include


@dataclass
class IncludeManagerStats:
    total_includes: int
    new_includes: int
    changed_includes: int


class IncludeManager(FileManager[Include]):
    def __init__(self, collector: type(Collector)):
        super().__init__(collector, 'common block', Include)

    @property
    def stats(self) -> IncludeManagerStats:
        stats = IncludeManagerStats(len(self.data), 0, 0)

        for include in self.data:
            if include.dirty:
                stats.changed_includes += 1
            if include.new:
                stats.new_includes += 1

        return stats
