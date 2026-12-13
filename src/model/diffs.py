import difflib
from dataclasses import dataclass


@dataclass
class Diffs:
    n: int
    comparison: str

    def __init__(self, original: str, current: str):
        if original == current:
            self.n = 0
            self.comparison = ''
        else:
            matcher = difflib.SequenceMatcher(None, original, current)
            self.n = sum(tag != 'equal' for tag, _, _, _, _ in matcher.get_opcodes())

            diffs = difflib.unified_diff(
                original.splitlines(keepends=True),
                current.splitlines(keepends=True),
                fromfile='old',
                tofile='new')
            self.comparison = ''.join(diffs)
