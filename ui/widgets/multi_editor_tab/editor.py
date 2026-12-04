import logging
from typing import TypeVar

from PySide6.QtCore import SignalInstance

from model.datamodel import Datamodel
from model.files.textfile import TextFile
from model.anki.note import NoteType
from ui.model.mode import ViewMode

T = TypeVar('T')


class Editor:
    # placeholders: subclasses must define the actual Signals (because only 1 superclass can derive from QObject)
    # mode_changed means that the editor mode has been changed: required for action state management
    mode_changed = SignalInstance()
    # data_item_changed means that the editor is showing a different data item: required for action state management
    data_item_changed = SignalInstance()

    def __init__(self, mode: ViewMode):
        self._mode = mode
        self._data = None
        self._datastore = Datamodel.instance.datastore(None)
        self._datastore.collector.edited.connect(self._collection_edited)

    @property
    def mode(self) -> ViewMode:
        return self._mode

    @mode.setter
    def mode(self, mode: ViewMode) -> None:
        if mode != self._mode:
            self._mode = mode
            self._mode_set()
            self.mode_changed.emit()

    @property
    def data(self) -> T:
        return self._data

    @data.setter
    def data(self, data: T | None) -> None:
        logging.debug(f'setting editor data = {data}')
        if self._data is None and data is None:
            # no change
            pass
        elif (self._data is None or data is None) or (self._data != data):
            datastore = Datamodel.instance.datastore(data)
            if datastore != self._datastore:
                # nb. datastore Collectors are all the same type, but not the same instance
                self._datastore.collector.edited.disconnect(self._collection_edited)
                self._datastore = datastore
                self._datastore.collector.edited.connect(self._collection_edited)

            self._data = data
            self._data_set()
            self.data_item_changed.emit(self)

    def _collection_edited(self, data: NoteType | TextFile) -> None:
        if self._data_matches(data):
            self._data_edited()

    def _data_matches(self, data: NoteType | TextFile) -> bool:
        if self._data is None or self._data == data:
            return True

        # check if editor data item is styling, card template or card template side belonging to this note type
        if isinstance(data, NoteType):
            if self._data == data.styling:
                return True
            for template in data.templates:
                if self._data == template:
                    return True
                for side in template.sides:
                    if self._data == side:
                        return True

        return False

    def _mode_set(self) -> None:
        # the data item is to be displayed in a different mode (diffs vs content)
        pass

    def _data_set(self) -> None:
        # a different data item is to be displayed
        pass

    def _data_edited(self) -> None:
        # the displayed data item was changed outside of the editor, eg. by undoing all changes
        pass
