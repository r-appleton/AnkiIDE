import json
import logging
import os
import platform
import sys
from json import JSONDecodeError
from pathlib import Path
from typing import Self, TypeVar, Type

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QWidget

APPNAME = 'Anki IDE'

T = TypeVar('T', bound=str | bool)


class SettingsProperty[T]:
    def __init__(self, key: str, default: T):
        self._key = key
        self._value = default

    @property
    def value(self) -> T:
        return self._value

    @value.setter
    def value(self, newvalue: T) -> None:
        self._value = newvalue

    def read(self, data: dict[str: str | bool]) -> None:
        if self._key in data:
            self._value = data[self._key]

    def write(self, data: dict[str: str | bool]) -> None:
        data[self._key] = self._value


class SettingsStringProperty(SettingsProperty[str]):
    def __init__(self, key: str, default: str):
        super().__init__(key, default)


class SettingsBooleanProperty(SettingsProperty[bool]):
    def __init__(self, key: str, default: bool):
        super().__init__(key, default)


class SettingsIntProperty(SettingsProperty[int]):
    def __init__(self, key: str, default: int):
        super().__init__(key, default)


class Settings:
    @staticmethod
    def settings_changed_signal(parent: QWidget) -> Signal:
        from ui.window.window import AnkiIdeMainWindow
        window = parent.window()
        if isinstance(window, AnkiIdeMainWindow):
            return window.settings

    instance = None

    def __new__(cls: Type[Self], filename: str, apply: bool):
        if cls.instance is None:
            Settings.instance = super().__new__(cls)
        return cls.instance

    def __init__(self, filename: str | None, apply: bool) -> None:
        userdir = self.get_user_data_dir()
        if filename is None:
            self.initialise_user_data_dir(userdir)
            self._filename = userdir / 'config.json'
        else:
            self._filename = Path(filename)

        self._data = {}
        self._logging = logging.getLevelName(logging.getLogger().getEffectiveLevel())
        self._apply = apply
        self._anki_connect_url = SettingsStringProperty('anki connect url', 'http://127.0.0.1:8765')
        self._includes_directory = SettingsStringProperty('includes directory', str(userdir / 'includes'))
        self._parameterised_config = SettingsStringProperty('parameterised config', str(userdir / 'parameterised.json'))
        self._parameter_start_marker = SettingsStringProperty('parameter start marker', '${')
        self._parameter_end_marker = SettingsStringProperty('parameter end marker', '}')
        self._mapping_start_marker = SettingsStringProperty('mapping start marker', '$${')
        self._mapping_end_marker = SettingsStringProperty('mapping end marker', '}')
        self._variable_start_marker = SettingsStringProperty('variable start marker', '%{')
        self._variable_end_marker = SettingsStringProperty('variable end marker', '}')
        self._editor_line_numbers = SettingsBooleanProperty('editor line numbers', True)
        self._editor_line_highlights = SettingsBooleanProperty('editor line highlights', True)
        self._editor_code_collapsing = SettingsBooleanProperty('editor code collapsing', True)
        self._editor_autoclose = SettingsBooleanProperty('editor auto close', True)
        self._editor_autocomplete = SettingsBooleanProperty('editor auto complete', True)
        self._editor_anki_field_complete = SettingsBooleanProperty('anki field complete', True)
        self._editor_hover_tooltips = SettingsBooleanProperty('editor hover tooltips', True)
        self._editor_autoindent = SettingsBooleanProperty('editor auto indent', True)
        self._editor_tab_indent = SettingsIntProperty('editor tab indent', 4)
        self._auto_update_include_changes = SettingsBooleanProperty('auto update changes', False)
        self._auto_delete_include_removal = SettingsBooleanProperty('auto delete include removal', False)
        self._editor_syntax_highlighting = SettingsBooleanProperty('syntax highlighting', True)
        self._editor_syntax_style = SettingsStringProperty('syntax highlighter style', 'default')
        self._theme = SettingsStringProperty('theme', 'auto')
        self._icon_foreground = SettingsStringProperty('icon foreground', '#1f1f1f')
        self._editor_foreground = SettingsStringProperty('editor foreground', '#000059')
        self._editor_background = SettingsStringProperty('editor background', '#f2f2f2')
        self._line_numbers_foreground = SettingsStringProperty('line numbers foreground', '#858585')
        self._line_numbers_background = SettingsStringProperty('line numbers background', '#dadada')
        self._code_expansion_foreground = SettingsStringProperty('line number arrows foreground', '#7e7e7e')
        self._code_expansion_background = SettingsStringProperty('line number arrows background', '#dadada')
        self._line_selection_foreground = SettingsStringProperty('line selection foreground', '#505050')
        self._line_selection_background = SettingsStringProperty('line selection background', '#d8d8d8')
        self._text_selection_foreground = SettingsStringProperty('text selection foreground', '#000000')
        self._text_selection_background = SettingsStringProperty('text selection background', '#ffcc66')
        self._filter_selection_foreground = SettingsStringProperty('filter selection foreground', '#000000')
        self._filter_selection_background = SettingsStringProperty('filter selection background', '#ffcc66')
        self._include_selection_foreground = SettingsStringProperty('include selection foreground', '#000000')
        self._include_selection_background = SettingsStringProperty('include selection background', '#ffcc66')
        self._hover_tooltip_foreground = SettingsStringProperty('hover tooltip foreground', '#505050')
        self._hover_tooltip_background = SettingsStringProperty('hover tooltip background', '#d8d8d8')
        self._hover_tooltip_highlight_foreground = SettingsStringProperty('hover highlight foreground', '#00007f')
        self._hover_tooltip_highlight_background = SettingsStringProperty('hover highlight background', '#55ffff')
        self._autocomplete_foreground = SettingsStringProperty('autocomplete foreground', '#222222')
        self._autocomplete_background = SettingsStringProperty('autocomplete background', '#efefef')
        self._autocomplete_alt_foreground = SettingsStringProperty('autocomplete alt foreground', '#00007f')

    def __str__(self) -> str:
        return str(self._filename)

    def __enter__(self) -> Self:
        with self._filename.open('r', encoding='utf-8') as f:
            try:
                self._data = json.load(f)
            except JSONDecodeError as x:
                logging.error(f'Cannot load settings from {self._filename}\n{x}')
                sys.exit(1)

        self._anki_connect_url.read(self._data)
        self._includes_directory.read(self._data)
        self._parameterised_config.read(self._data)
        self._parameter_start_marker.read(self._data)
        self._parameter_end_marker.read(self._data)
        self._mapping_start_marker.read(self._data)
        self._mapping_end_marker.read(self._data)
        self._variable_start_marker.read(self._data)
        self._variable_end_marker.read(self._data)
        self._editor_line_numbers.read(self._data)
        self._editor_line_highlights.read(self._data)
        self._editor_code_collapsing.read(self._data)
        self._editor_autoclose.read(self._data)
        self._editor_autocomplete.read(self._data)
        self._editor_anki_field_complete.read(self._data)
        self._editor_hover_tooltips.read(self._data)
        self._editor_autoindent.read(self._data)
        self._editor_tab_indent.read(self._data)
        self._auto_update_include_changes.read(self._data)
        self._auto_delete_include_removal.read(self._data)
        self._editor_syntax_highlighting.read(self._data)
        self._editor_syntax_style.read(self._data)
        self._theme.read(self._data)
        self._icon_foreground.read(self._data)
        self._editor_foreground.read(self._data)
        self._editor_background.read(self._data)
        self._line_numbers_foreground.read(self._data)
        self._line_numbers_background.read(self._data)
        self._code_expansion_foreground.read(self._data)
        self._code_expansion_background.read(self._data)
        self._line_selection_foreground.read(self._data)
        self._line_selection_background.read(self._data)
        self._text_selection_foreground.read(self._data)
        self._text_selection_background.read(self._data)
        self._filter_selection_foreground.read(self._data)
        self._filter_selection_background.read(self._data)
        self._include_selection_foreground.read(self._data)
        self._include_selection_background.read(self._data)
        self._hover_tooltip_foreground.read(self._data)
        self._hover_tooltip_highlight_foreground.read(self._data)
        self._autocomplete_foreground.read(self._data)
        self._autocomplete_background.read(self._data)
        self._autocomplete_alt_foreground.read(self._data)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        return False

    @property
    def apply(self) -> bool:
        return self._apply

    @apply.setter
    def apply(self, state: bool) -> None:
        self._apply = state

    @property
    def logging(self) -> str:
        return self._logging

    @logging.setter
    def logging(self, logging_level: str) -> None:
        self._logging = logging_level

    @property
    def anki_connect_url(self) -> str:
        return self._anki_connect_url.value

    @anki_connect_url.setter
    def anki_connect_url(self, url: str) -> None:
        self._anki_connect_url.value = url

    @property
    def includes_directory(self) -> str:
        return self._includes_directory.value

    @includes_directory.setter
    def includes_directory(self, dirname: str) -> None:
        self._includes_directory.value = dirname

    @property
    def parameterised_config(self) -> str:
        return self._parameterised_config.value

    @parameterised_config.setter
    def parameterised_config(self, dirname: str) -> None:
        self._parameterised_config.value = dirname

    @property
    def parameter_start_marker(self) -> str:
        return self._parameter_start_marker.value

    @parameter_start_marker.setter
    def parameter_start_marker(self, value: str) -> None:
        self._parameter_start_marker.value = value

    @property
    def parameter_end_marker(self) -> str:
        return self._parameter_end_marker.value

    @parameter_end_marker.setter
    def parameter_end_marker(self, value: str) -> None:
        self._parameter_end_marker.value = value

    @property
    def mapping_start_marker(self) -> str:
        return self._mapping_start_marker.value

    @mapping_start_marker.setter
    def mapping_start_marker(self, value: str) -> None:
        self._mapping_start_marker.value = value

    @property
    def mapping_end_marker(self) -> str:
        return self._mapping_end_marker.value

    @mapping_end_marker.setter
    def mapping_end_marker(self, value: str) -> None:
        self._mapping_end_marker.value = value

    @property
    def variable_start_marker(self) -> str:
        return self._variable_start_marker.value

    @variable_start_marker.setter
    def variable_start_marker(self, value: str) -> None:
        self._variable_start_marker.value = value

    @property
    def variable_end_marker(self) -> str:
        return self._variable_end_marker.value

    @variable_end_marker.setter
    def variable_end_marker(self, value: str) -> None:
        self._variable_end_marker.value = value

    @property
    def editor_line_numbers(self) -> bool:
        return self._editor_line_numbers.value

    @editor_line_numbers.setter
    def editor_line_numbers(self, value: bool) -> None:
        self._editor_line_numbers.value = value

    @property
    def editor_line_highlights(self) -> bool:
        return self._editor_line_highlights.value

    @editor_line_highlights.setter
    def editor_line_highlights(self, value: bool) -> None:
        self._editor_line_highlights.value = value

    @property
    def editor_code_collapsing(self) -> bool:
        return self._editor_code_collapsing.value

    @editor_code_collapsing.setter
    def editor_code_collapsing(self, value: bool) -> None:
        self._editor_code_collapsing.value = value

    @property
    def editor_autoclose(self) -> bool:
        return self._editor_autoclose.value

    @editor_autoclose.setter
    def editor_autoclose(self, value: bool) -> None:
        self._editor_autoclose.value = value

    @property
    def editor_autocomplete(self) -> bool:
        return self._editor_autocomplete.value

    @editor_autocomplete.setter
    def editor_autocomplete(self, value: bool) -> None:
        self._editor_autocomplete.value = value

    @property
    def anki_field_complete(self) -> bool:
        return self._editor_anki_field_complete.value

    @anki_field_complete.setter
    def anki_field_complete(self, value: bool) -> None:
        self._editor_anki_field_complete.value = value

    @property
    def editor_hover_tooltips(self) -> bool:
        return self._editor_hover_tooltips.value

    @editor_hover_tooltips.setter
    def editor_hover_tooltips(self, value: bool) -> None:
        self._editor_hover_tooltips.value = value

    @property
    def editor_autoindent(self) -> bool:
        return self._editor_autoindent.value

    @editor_autoindent.setter
    def editor_autoindent(self, value: bool) -> None:
        self._editor_autoindent.value = value

    @property
    def editor_tab_indent(self) -> int:
        return self._editor_tab_indent.value

    @editor_tab_indent.setter
    def editor_tab_indent(self, value: int) -> None:
        self._editor_tab_indent.value = value

    @property
    def auto_update_include_changes(self) -> bool:
        return self._auto_update_include_changes.value

    @auto_update_include_changes.setter
    def auto_update_include_changes(self, state: bool) -> None:
        self._auto_update_include_changes.value = state

    @property
    def auto_delete_include_removal(self) -> bool:
        return self._auto_delete_include_removal.value

    @auto_delete_include_removal.setter
    def auto_delete_include_removal(self, state: bool) -> None:
        self._auto_delete_include_removal.value = state

    @property
    def editor_syntax_highlighting(self) -> bool:
        return self._editor_syntax_highlighting.value

    @editor_syntax_highlighting.setter
    def editor_syntax_highlighting(self, state: bool) -> None:
        self._editor_syntax_highlighting.value = state

    @property
    def editor_syntax_highlight_style(self) -> str:
        return self._editor_syntax_style.value

    @editor_syntax_highlight_style.setter
    def editor_syntax_highlight_style(self, value: str) -> None:
        self._editor_syntax_style.value = value

    @property
    def theme(self) -> str:
        return self._theme.value

    @theme.setter
    def theme(self, value: str) -> None:
        self._theme.value = value

    @property
    def icon_foreground(self) -> QColor:
        return QColor(self._icon_foreground.value)

    @icon_foreground.setter
    def icon_foreground(self, colour: QColor) -> None:
        self._icon_foreground.value = colour.name()

    @property
    def editor_foreground(self) -> QColor:
        return QColor(self._editor_foreground.value)

    @editor_foreground.setter
    def editor_foreground(self, colour: QColor) -> None:
        self._editor_foreground.value = colour.name()

    @property
    def editor_background(self) -> QColor:
        return QColor(self._editor_background.value)

    @editor_background.setter
    def editor_background(self, colour: QColor) -> None:
        self._editor_background.value = colour.name()

    @property
    def line_numbers_foreground(self) -> QColor:
        return QColor(self._line_numbers_foreground.value)

    @line_numbers_foreground.setter
    def line_numbers_foreground(self, colour: QColor) -> None:
        self._line_numbers_foreground.value = colour.name()

    @property
    def line_numbers_background(self) -> QColor:
        return QColor(self._line_numbers_background.value)

    @line_numbers_background.setter
    def line_numbers_background(self, colour: QColor) -> None:
        self._line_numbers_background.value = colour.name()

    @property
    def code_expansion_foreground(self) -> QColor:
        return QColor(self._code_expansion_foreground.value)

    @code_expansion_foreground.setter
    def code_expansion_foreground(self, colour: QColor) -> None:
        self._code_expansion_foreground.value = colour.name()

    @property
    def code_expansion_background(self) -> QColor:
        return QColor(self._code_expansion_background.value)

    @code_expansion_background.setter
    def code_expansion_background(self, colour: QColor) -> None:
        self._code_expansion_background.value = colour.name()

    @property
    def line_selection_foreground(self) -> QColor:
        return QColor(self._line_selection_foreground.value)

    @line_selection_foreground.setter
    def line_selection_foreground(self, colour: QColor) -> None:
        self._line_selection_foreground.value = colour.name()

    @property
    def line_selection_background(self) -> QColor:
        return QColor(self._line_selection_background.value)

    @line_selection_background.setter
    def line_selection_background(self, colour: QColor) -> None:
        self._line_selection_background.value = colour.name()

    @property
    def text_selection_foreground(self) -> QColor:
        return QColor(self._text_selection_foreground.value)

    @text_selection_foreground.setter
    def text_selection_foreground(self, colour: QColor) -> None:
        self._text_selection_foreground.value = colour.name()

    @property
    def text_selection_background(self) -> QColor:
        return QColor(self._text_selection_background.value)

    @text_selection_background.setter
    def text_selection_background(self, colour: QColor) -> None:
        self._text_selection_background.value = colour.name()

    @property
    def filter_selection_foreground(self) -> QColor:
        return QColor(self._filter_selection_foreground.value)

    @filter_selection_foreground.setter
    def filter_selection_foreground(self, colour: QColor) -> None:
        self._filter_selection_foreground.value = colour.name()

    @property
    def filter_selection_background(self) -> QColor:
        return QColor(self._filter_selection_background.value)

    @filter_selection_background.setter
    def filter_selection_background(self, colour: QColor) -> None:
        self._filter_selection_background.value = colour.name()

    @property
    def include_selection_foreground(self) -> QColor:
        return QColor(self._include_selection_foreground.value)

    @include_selection_foreground.setter
    def include_selection_foreground(self, colour: QColor) -> None:
        self._include_selection_foreground.value = colour.name()

    @property
    def include_selection_background(self) -> QColor:
        return QColor(self._include_selection_background.value)

    @include_selection_background.setter
    def include_selection_background(self, colour: QColor) -> None:
        self._include_selection_background.value = colour.name()

    @property
    def hover_tooltip_foreground(self) -> QColor:
        return QColor(self._hover_tooltip_foreground.value)

    @hover_tooltip_foreground.setter
    def hover_tooltip_foreground(self, colour: QColor) -> None:
        self._hover_tooltip_foreground.value = colour.name()

    @property
    def hover_tooltip_background(self) -> QColor:
        return QColor(self._hover_tooltip_background.value)

    @hover_tooltip_background.setter
    def hover_tooltip_background(self, colour: QColor) -> None:
        self._hover_tooltip_background.value = colour.name()

    @property
    def hover_tooltip_highlight_foreground(self) -> QColor:
        return QColor(self._hover_tooltip_highlight_foreground.value)

    @hover_tooltip_highlight_foreground.setter
    def hover_tooltip_highlight_foreground(self, colour: QColor) -> None:
        self._hover_tooltip_highlight_foreground.value = colour.name()

    @property
    def hover_tooltip_highlight_background(self) -> QColor:
        return QColor(self._hover_tooltip_highlight_background.value)

    @hover_tooltip_highlight_background.setter
    def hover_tooltip_highlight_background(self, colour: QColor) -> None:
        self._hover_tooltip_highlight_background.value = colour.name()

    @property
    def autocomplete_foreground(self) -> QColor:
        return QColor(self._autocomplete_foreground.value)

    @autocomplete_foreground.setter
    def autocomplete_foreground(self, colour: QColor) -> None:
        self._autocomplete_foreground.value = colour.name()

    @property
    def autocomplete_background(self) -> QColor:
        return QColor(self._autocomplete_background.value)

    @autocomplete_background.setter
    def autocomplete_background(self, colour: QColor) -> None:
        self._autocomplete_background.value = colour.name()

    @property
    def autocomplete_alt_foreground(self) -> QColor:
        return QColor(self._autocomplete_alt_foreground.value)

    @autocomplete_alt_foreground.setter
    def autocomplete_alt_foreground(self, colour: QColor) -> None:
        self._autocomplete_alt_foreground.value = colour.name()

    def save(self) -> None:
        self._anki_connect_url.write(self._data)
        self._includes_directory.write(self._data)
        self._parameterised_config.write(self._data)
        self._parameter_start_marker.write(self._data)
        self._parameter_end_marker.write(self._data)
        self._mapping_start_marker.write(self._data)
        self._mapping_end_marker.write(self._data)
        self._variable_start_marker.write(self._data)
        self._variable_end_marker.write(self._data)
        self._editor_line_numbers.write(self._data)
        self._editor_line_highlights.write(self._data)
        self._editor_code_collapsing.read(self._data)
        self._editor_autoclose.write(self._data)
        self._editor_autocomplete.write(self._data)
        self._editor_anki_field_complete.read(self._data)
        self._editor_hover_tooltips.write(self._data)
        self._editor_autoindent.write(self._data)
        self._editor_tab_indent.write(self._data)
        self._auto_update_include_changes.write(self._data)
        self._auto_delete_include_removal.write(self._data)
        self._editor_syntax_highlighting.write(self._data)
        self._editor_syntax_style.write(self._data)
        self._theme.write(self._data)
        self._icon_foreground.write(self._data)
        self._editor_foreground.write(self._data)
        self._editor_background.write(self._data)
        self._line_numbers_foreground.write(self._data)
        self._line_numbers_background.write(self._data)
        self._code_expansion_foreground.write(self._data)
        self._code_expansion_background.write(self._data)
        self._line_selection_foreground.write(self._data)
        self._line_selection_background.write(self._data)
        self._text_selection_foreground.write(self._data)
        self._text_selection_background.write(self._data)
        self._filter_selection_foreground.write(self._data)
        self._filter_selection_background.write(self._data)
        self._include_selection_foreground.write(self._data)
        self._include_selection_background.write(self._data)
        self._hover_tooltip_foreground.write(self._data)
        self._hover_tooltip_highlight_foreground.write(self._data)
        self._autocomplete_foreground.write(self._data)
        self._autocomplete_background.write(self._data)
        self._autocomplete_alt_foreground.write(self._data)

        with self._filename.open('w', encoding='utf-8') as f:
            # noinspection PyTypeChecker
            json.dump(self._data, f, indent=4)

        if logging.getLogger().level != self._logging:
            logging.getLogger().setLevel(self._logging)
            logging.info(f'logging now at: {logging.getLevelName(logging.getLogger().getEffectiveLevel())}')

    @staticmethod
    def get_user_data_dir() -> Path:
        system = platform.system()
        if system == 'Windows':
            return Path(os.environ['LOCALAPPDATA']) / APPNAME
        elif system == 'Linux':
            return Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share')) / 'anki-ide'
        elif system == 'Darwin':
            return Path.home() / 'Library/Application Support' / APPNAME
        else:
            raise RuntimeError('Unsupported operating system')

    @staticmethod
    def initialise_user_data_dir(base: Path) -> None:
        base.mkdir(parents=True, exist_ok=True)
        (base / 'includes').mkdir(parents=True, exist_ok=True)

        # create empty json data files
        config = base / 'config.json'
        if not config.exists():
            config.write_text(json.dumps({}), encoding='utf-8')

        parameterised = base / 'parameterised.json'
        if not parameterised.exists():
            parameterised.write_text(json.dumps({}), encoding='utf-8')
