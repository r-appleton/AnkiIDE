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

    def adjust_to_block_contents(self, text: str, start: int, end: int) -> tuple[int, int, str]:
        whitespace = ''
        if start > 0:
            newline = text.rfind('\n', 0, start)
            if newline > -1:
                indent = start - newline - 1
                whitespace = ' ' * indent if indent > 0 else ''
        start += len(self.start_marker)
        end -= len(self.end_marker)
        # +1 to leave \n (if was a multi line definition)
        return (start + 1, end, whitespace) if text[start] == '\n' else (start, end, whitespace)
