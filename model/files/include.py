from typing import Self

from model.files.fileloader import FileLoader
from model.settings import Settings
from model.files.textfile import TextFile


class Include(TextFile):
    @staticmethod
    def fileloader() -> FileLoader:
        d = Settings.instance.includes_directory
        if d is None or d == '':
            raise RuntimeError('The includes directory has not been set')
        return FileLoader(d)

    def __init__(self, filename: str, contents: str | None = None):
        super().__init__(filename, contents)
        tagname = filename.replace('.', '_').upper()
        self.start_marker = f'<!-- {tagname}_START -->'
        self.end_marker = f'<!-- {tagname}_END -->'
        self.is_javascript = filename.endswith('.js')

    def __eq__(self, other: Self) -> bool:
        return isinstance(other, Include) and self.filename == other.filename

    def shared_block(self, indent: int = 0) -> str:
        whitespace = ' ' * indent if indent > 0 else ''
        lines = [whitespace + self.start_marker]
        if self.is_javascript:
            lines.append(whitespace + '<script>')
        for line in self.contents().splitlines():
            lines.append(whitespace + line)
        if self.is_javascript:
            lines.append(whitespace + '</script>')
        lines.append(whitespace + self.end_marker)
        return '\n'.join(lines)

    def remove_block_contents(self, text: str, start: int, end: int) -> str:
        if start > 0 and text[start + len(self.start_marker)] == '\n':
            # test if is multi-line block, indented
            newline = text.rfind('\n', 0, start)
            indent = start - newline - 1 if newline > -1 else start
            if indent > 0:
                return f'{self.start_marker}\n{' ' * indent}{self.end_marker}'
            else:
                return f'{self.start_marker}\n{self.end_marker}'
        else:
            return f'{self.start_marker}{self.end_marker}'
