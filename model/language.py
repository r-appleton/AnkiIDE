from enum import Enum


class Language(Enum):
    CSS = ('css', {':', '-'})
    HTML = ('html', {'<', ' ', '/'})
    JAVASCRIPT = ('javascript', {'.'})
    TEXT = ('text', set())

    def __init__(self, name, triggers):
        self._name = name
        self.triggers = triggers

    def __str__(self) -> str:
        return self._name
