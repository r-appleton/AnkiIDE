import logging
from typing import Self, Any, Type

from model.datastores.collection import Collection
from model.collector import Collector
from model.dataloaders.anki import AnkiDataLoader
from model.dataloaders.local import LocalDataLoader
from model.datastores.datastore import Datastore
from model.datastores.null import NullDatastore
from model.text import EditableText
from model.datastores.files import FileManager
from model.files.include import Include
from model.datastores.includes import IncludeManager
from model.note import NoteType
from model.files.script import Script
from model.side import CardTemplateSide
from model.files.stylesheet import Stylesheet
from model.styling import Styling
from model.template import CardTemplate


class Datamodel:
    instance = None

    def __new__(cls: Type[Self], collector: type(Collector)):
        if cls.instance is None:
            Datamodel.instance = super().__new__(cls)
        return cls.instance

    def __init__(self, collector: type(Collector)):
        self.null = NullDatastore(collector)
        # TBD (feature): only GUI uses parameterised, stylesheets and scripts
        self.collection = Collection(collector, AnkiDataLoader())
        self.parameterised = Collection(collector, LocalDataLoader())
        self.includes = IncludeManager(collector)
        self.stylesheets = FileManager(collector, 'stylesheet', Stylesheet)
        self.scripts = FileManager(collector, 'script', Script)

        logging.debug(f'collection collector={id(self.collection.collector)}')
        logging.debug(f'parameterised collector={id(self.parameterised.collector)}')
        logging.debug(f'includes collector={id(self.includes.collector)}')
        logging.debug(f'stylesheets collector={id(self.stylesheets.collector)}')
        logging.debug(f'scripts collector={id(self.scripts.collector)}')

    def __enter__(self) -> Self:
        for datastore in [self.collection, self.parameterised, self.includes, self.stylesheets, self.scripts]:
            datastore.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        result = False
        for datastore in self.datastores:
            result = result or datastore.__exit__(exc_type, exc_val, exc_tb)
        return result

    @property
    def datastores(self) -> list[Datastore[Any]]:
        return [self.collection, self.parameterised, self.includes, self.stylesheets, self.scripts]

    @property
    def dirty(self) -> bool:
        for datastore in self.datastores:
            if datastore.dirty:
                return True
        return False

    def datastore(self, data: NoteType | CardTemplate | EditableText) -> Datastore[Any]:
        if data is None:
            return self.null
        elif isinstance(data, NoteType):
            for template in data.templates:
                if template.parameterised:
                    return self.parameterised
            return self.collection
        elif isinstance(data, Styling):
            for template in data.model.templates:
                if template.parameterised:
                    return self.parameterised
            return self.collection
        elif isinstance(data, CardTemplate):
            return self.parameterised if data.parameterised else self.collection
        elif isinstance(data, CardTemplateSide):
            return self.parameterised if data.template.parameterised else self.collection
        elif isinstance(data, Include):
            return self.includes
        elif isinstance(data, Stylesheet):
            return self.stylesheets
        elif isinstance(data, Script):
            return self.scripts
        else:
            return self.null

    def revert(self) -> None:
        for datastore in self.datastores:
            if datastore.dirty:
                datastore.revert()

    def apply(self) -> None:
        for datastore in [self.collection, self.includes, self.stylesheets, self.scripts]:
            if datastore.dirty:
                datastore.apply()
        if self.parameterised.dirty:
            self.parameterised.apply()
