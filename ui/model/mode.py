from enum import Enum
from typing import Callable

from model.text import EditableText
from model.side import CardTemplateSide


class ViewMode(Enum):
    CONTENT = (
        lambda x: True,
        lambda x: x.contents(),
        lambda x: True,
        lambda x: True)
    DIFFS = (
        lambda x: x is not None and x.dirty,
        lambda x: x.diffs().comparison if isinstance(x, EditableText) else '',
        lambda x: x.diffs().n > 0 if isinstance(x, CardTemplateSide) else x is not None and x.dirty,
        lambda x: False)

    def __init__(self,
                 editable_filter: Callable[[EditableText], bool],
                 content: Callable[[EditableText], str],
                 visible: Callable[[EditableText], bool],
                 enabled: Callable[[EditableText], bool]):
        self.editable_filter = editable_filter
        self.editor_content = content
        self.editor_visible = visible
        self.editor_enabled = enabled
