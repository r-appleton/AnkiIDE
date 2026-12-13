from enum import Enum

from PySide6.QtGui import QIcon

from ui.theme import ThemeManager


class Icon(Enum):
    ABOUT = 'help.svg'
    BACK = 'arrow_back.svg'
    BLOCKS = 'code_blocks.svg'
    BLOCK_DELETE = 'delete_forever.svg'
    BLOCK_INSERT = 'attach_file.svg'
    BLOCK_NEW = 'new_window.svg'
    CARDS = 'playing_cards.svg'
    COMOBO_DOWN = 'arrow_drop_down.svg'
    COMPARE = 'difference.svg'
    COPY = 'content_copy.svg'
    CSS = 'css.svg'
    CUT = 'content_cut.svg'
    DELETE = 'delete.svg'
    EXTENSION = 'extension.svg'
    FORWARD = 'arrow_forward.svg'
    HIGHLIGHT = 'highlighter.svg'
    HOME = 'home.svg'
    JAVASCRIPT = 'javascript.svg'
    PARAMETER = 'parameter.svg'
    PARAMETER_COPY = 'note_stack.svg'
    PARAMETER_EDIT = 'parameter_edit.svg'
    PASTE = 'content_paste.svg'
    REDO = 'redo.svg'
    REGENERATE = 'manufacturing.svg'
    REPLACE = 'find_replace.svg'
    REVERT = 'replay.svg'
    RUBBER = 'ink_eraser.svg'
    SAVE = 'save.svg'
    SEARCH = 'search.svg'
    SETTINGS = 'settings.svg'
    STATISTICS = 'analytics.svg'
    TEMPLATE = 'apps_plus.svg'
    TREEVIEW_COLLAPSE = 'collapse.svg'
    TREEVIEW_EXPAND = 'expand.svg'
    TREEVIEW_EXPAND_ALL = 'expand_all.svg'
    UNDO = 'undo.svg'
    UPDATE = 'system_update_alt.svg'

    def __init__(self, filename: str):
        self.filename = filename

    @property
    def icon(self) -> QIcon:
        return QIcon(ThemeManager.pixmap(self.filename))
