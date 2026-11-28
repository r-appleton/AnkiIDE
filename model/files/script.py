from model.dataloaders.anki import AnkiDataLoader
from model.files.fileloader import FileLoader
from model.files.textfile import TextFile


class Script(TextFile):
    @staticmethod
    def fileloader() -> FileLoader:
        return FileLoader(AnkiDataLoader.anki('getMediaDirPath'), '*.js')

    def __init__(self, filename: str, contents: str | None = None):
        super().__init__(filename, contents)
