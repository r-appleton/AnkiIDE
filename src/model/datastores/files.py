import logging
from typing import Self

from typing_extensions import TypeVar

from model.collector import Collector
from model.datastores.datastore import Datastore
from model.files.textfile import TextFile

T = TypeVar('T', bound=TextFile)


class FileManager(Datastore[T]):
    def __init__(self, collector: type(Collector), context: str, datatype: type(T)):
        super().__init__(collector)
        self._context = context
        self._fileloader = datatype.fileloader()
        self._datatype = datatype

    def __enter__(self) -> Self:
        super().__enter__()
        # --------------------------------------------------------
        # load data from files
        # --------------------------------------------------------
        for text, filename in self._fileloader:
            file = self._datatype(filename, text)
            self.data.append(file)
        self.data.sort()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        return False

    @property
    def datatype(self) -> type(T):
        return self._datatype

    def find(self, text) -> list[T]:
        results = []
        for file in self.data:
            logging.debug(f'find: processing {file}')
            if file.find(text):
                results.append(file)
        return results

    def replace(self, old_text: str, new_text: str) -> None:
        with self._collector as collector:
            for file in self.data:
                logging.debug(f'replace: processing {file}')
                if file.replace(old_text, new_text):
                    collector.was_edited(file)
            logging.debug(f'... collector: {collector}')

    def append(self, file: T) -> None:
        logging.debug(f'adding {file} {self._context}')
        with self._collector as collector:
            self.data.append(file)
            self._collector.was_added(file)
            logging.debug(f'... collector: {collector}')

    def recover(self, file: T) -> None:
        logging.debug(f'recovering {file} {self._context}')
        if file in self._deleted:
            with self.collector as collector:
                self._deleted.remove(file)
                file.revert()
                self.data.append(file)
                self.data.sort()
                collector.was_added(file)

    def remove(self, file: T) -> None:
        logging.debug(f'deleting {file} {self._context}')
        with self._collector as collector:
            self.data.remove(file)
            # this marks the item as dirty, so appears in deleted list
            file.delete()
            collector.was_deleted(file)
            if not file.new:
                # actual file deletion is done on saving
                self._deleted.append(file)
            self.data.sort()
            logging.debug(f'... collector: {collector}')

    def revert(self) -> None:
        logging.debug(f'reverting {self._context} changes')
        with self._collector as collector:
            if self.dirty:
                for file in self.data:
                    logging.debug(f'revert: processing {file}')
                    if file.new:
                        # need to remove any unsaved new items
                        self.data.remove(file)
                        collector.was_deleted(file)
                    elif file.revert():
                        collector.was_edited(file)
                if len(self._deleted) > 0:
                    for file in self._deleted:
                        file.revert()
                        self.data.append(file)
                        collector.was_added(file)
                    self._deleted = []
                self.data.sort()
            logging.debug(f'... collector: {collector}')

    def apply(self) -> None:
        # --------------------------------------------------------
        # apply changes and delete data files for deleted includes
        # --------------------------------------------------------
        logging.debug(f'saving {self._context} changes')
        with self._collector as collector:
            for file in self.data:
                if self._fileloader.save(file):
                    collector.was_edited(file)
            logging.debug(f'... collector: {collector}')

        for include in self._deleted:
            self._fileloader.delete(include)
        self._deleted = []
