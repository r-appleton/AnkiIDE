import logging
from typing import TypeVar

from PySide6.QtCore import QObject, Signal

from model.collector import Collector
from model.datastores.datastore import Datastore
from model.files.textfile import TextFile

T = TypeVar('T')


class GuiCollector(Collector[T], QObject):
    # raised when the dirty state changes
    dirty_state = Signal(bool)

    # raised when the content of a model object changes
    edited = Signal(object)

    # raised when new item added
    added = Signal(object)

    # raised when single item deleted
    deleted = Signal(object)

    # raised when many items have beeen added, edited or deleted
    changed = Signal(bool)

    def __init__(self, datastore: Datastore[T]):
        Collector.__init__(self, datastore)
        QObject.__init__(self)

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        logging.debug(f'{id(self)}: emiting signals')
        # nb. (unavoidably) the TextEditor can affect the datastore state as a result of the signals emitted
        has_changed = len(self.additions) > 0 or len(self.deletions) > 0

        for item in self.changes:
            self.edited.emit(item)

        for item in self.additions:
            self.added.emit(item)

        for item in self.deletions:
            self.deleted.emit(item)

        if has_changed:
            logging.debug(f'{id(self)}: emiting changed flag: True')
            self.changed.emit(True)

        if self._was_dirty != self._datastore.dirty:
            logging.debug(f'{id(self)}: emiting dirty flag: {self._datastore.dirty}')
            self.dirty_state.emit(self._datastore.dirty)

        return False
