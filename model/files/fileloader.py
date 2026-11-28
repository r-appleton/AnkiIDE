import logging
from pathlib import Path
from typing import Self, Generator

from model.files.textfile import TextFile


class FileLoader:
    def __init__(self, d: str, pattern: str | None = '*'):
        self._dir = Path(d)
        self._pattern = pattern

    def __enter__(self) -> Self:
        # Path.glob()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        return False

    def __iter__(self) -> Generator[tuple[str, str], tuple[str, str], None]:
        for file in self._dir.glob(self._pattern):
            text = file.read_text(encoding='utf-8')
            logging.debug(f'read {len(text):,} characters from {file.name}')
            yield text, file.name

    def delete(self, f: TextFile) -> bool:
        path = self._dir / f.filename
        if path.exists():
            path.unlink()
            return True
        return False

    def save(self, f: TextFile) -> bool:
        if f.dirty:
            path = self._dir / f.filename
            path.write_text(f.contents(), encoding='utf-8')
            f.saved()
            return True
        return False
