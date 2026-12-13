from model.editable import Editable
from model.language import Language


class EditableText(Editable[str]):
    def __init__(self, language: Language, contents: str | None = None):
        super().__init__('' if contents is None else contents, True if contents is None else False)
        self._language = language

    @property
    def language(self) -> Language:
        return self._language

    def contents(self) -> str:
        return self._current_contents

    def find(self, text: str) -> bool:
        return self._current_contents.find(text) != -1

    def replace(self, old_text: str, new_text: str) -> bool:
        if old_text != new_text:
            return self.replace_all(self._current_contents.replace(old_text, new_text))
        return False

    def replace_all(self, text: str) -> bool:
        if self._current_contents != text:
            self._current_contents = text
            return True
        return False
