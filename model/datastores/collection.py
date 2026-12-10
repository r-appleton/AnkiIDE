import logging
from dataclasses import dataclass
from typing import Self

from model.collector import Collector
from model.dataloaders.anki import DataLoader
from model.datastores.datastore import Datastore
from model.anki.note import NoteType
from model.files.include import Include
from model.anki.side import CardTemplateSide


@dataclass
class CollectionStats:
    total_models: int
    changed_models: int
    total_templates: int
    changed_templates: int
    new_injections: int
    deleted_injections: int
    total_injections: int


class Collection(Datastore[NoteType]):
    def __init__(self, collector: type(Collector), dataloader: DataLoader):
        super().__init__(collector)
        self._dataloader = dataloader
        self.version = None

    def __enter__(self) -> Self:
        # --------------------------------------------------------
        # connect to Anki and get models
        # --------------------------------------------------------
        self.version = self._dataloader.version()
        self.data = sorted(self._dataloader.models())
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        return False

    def _process(self, context: str, fn) -> None:
        logging.debug(f'{context}: processing collection')
        with self._collector as collector:
            for model in self.data:
                logging.debug(f'{context}: processing {model}')
                for template in model.templates:
                    logging.debug(f'{context}: processing {template.model} / {template}')
                    for side in template.sides:
                        logging.debug(f'{context}: processing {side.template.model} / {side.template} / {side}')
                        if fn(side):
                            collector.was_edited(side)
            logging.debug(f'... collector: {collector}')

    @property
    def dataloader(self) -> DataLoader:
        return self._dataloader

    def stats(self, includes: list[Include]) -> CollectionStats:
        stats = CollectionStats(0, 0, 0, 0, 0, 0, 0)
        for model in self.data:
            stats.total_models += 1
            if model.dirty:
                stats.changed_models += 1

            for template in model.templates:
                stats.total_templates += 1
                if template.dirty:
                    stats.changed_templates += 1

                for side in template.sides:
                    for include in includes:
                        if side.contains(include):
                            stats.total_injections += 1
                            if not side.contained(include):
                                stats.new_injections += 1
                        else:
                            if side.contained(include):
                                stats.deleted_injections += 1

        return stats

    def uses(self, include: Include) -> list[CardTemplateSide]:
        # --------------------------------------------------------
        # find all cards which use the included block
        # --------------------------------------------------------
        results = []
        for model in self.data:
            for template in model.templates:
                for side in template.sides:
                    logging.debug(f'uses: processing {side.template.model} / {side.template} / {side}')
                    if side.contains(include):
                        results.append(side)
        return results

    def find(self, text) -> list[NoteType | CardTemplateSide]:
        # --------------------------------------------------------
        # find text in all card templates
        # --------------------------------------------------------
        results = []
        for model in self.data:
            logging.debug(f'find: processing {model}')
            if model.styling.find(text):
                results.append(model)
            for template in model.templates:
                for side in template.sides:
                    logging.debug(f'find: processing {side.template.model} / {side.template} / {side}')
                    if side.find(text):
                        results.append(side)
        return results

    def replace(self, old_text: str, new_text: str) -> None:
        # --------------------------------------------------------
        # replace text in all card templates
        # --------------------------------------------------------
        self._process('replace', lambda side: side.replace(old_text, new_text))

    def update(self, include: Include) -> None:
        # --------------------------------------------------------
        # update shared block in all card templates
        # --------------------------------------------------------
        self._process('update', lambda side: side.update(include))

    def revert(self) -> None:
        logging.debug('reverting card template changes')
        with self._collector as collector:
            if self.dirty:
                for model in self.data[:]:
                    if model.new:
                        logging.debug(f'revert: deleting new note type {model}')
                        self.data.remove(model)
                        collector.was_deleted(model)
                    else:
                        logging.debug(f'revert: processing {model}')
                        if model.styling.revert():
                            collector.was_edited(model.styling)
                        for template in model.templates[:]:
                            logging.debug(f'revert: processing {template.model} / {template}')
                            # remove any new templates generated from parameters
                            if template.new:
                                model.delete(template)
                                collector.was_deleted(template)
                            elif template.dirty:
                                for side in template.sides:
                                    logging.debug(f'revert: processing {side.template.model} / {side.template} / {side}')
                                    if side.revert():
                                        collector.was_edited(side)
                                # may still need to restore original parameters and variables
                                if template.revert():
                                    collector.was_edited(template)
            logging.debug(f'... collector: {collector}')

    def apply(self) -> None:
        # --------------------------------------------------------
        # apply changes and notify card templates that were saved
        # --------------------------------------------------------
        logging.debug('saving card template changes')
        with self._collector as collector:
            with self._dataloader.transaction() as transaction:
                for model in self.data:
                    for template in transaction.save(model):
                        collector.was_edited(template)
                    model.revert()
            logging.debug(f'... collector: {collector}')
