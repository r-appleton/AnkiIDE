import logging

from pygments.styles import get_all_styles
import qdarktheme
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QWidget, QTabWidget, QVBoxLayout

from application import Application
from model.settings import Settings
from ui.window.settings.builder import GridLayoutBuilder


class DialogSettings(QDialog):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(Application.instance.name + ' Settings')
        self.resize(550, 100)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        tabs = QTabWidget()
        tabs.addTab(self._get_basic_settings(), 'Basic')
        tabs.addTab(self._get_editor_settings(), 'Editor')
        tabs.addTab(self._get_colour_settings(), 'Colours')

        layout = QVBoxLayout()
        layout.addWidget(tabs)
        layout.addWidget(buttons)
        self.setLayout(layout)

    @staticmethod
    def _get_basic_settings() -> QWidget:
        levels = [logging.getLevelName(level) for level in [logging.WARNING, logging.INFO, logging.DEBUG]]

        builder = GridLayoutBuilder()
        builder.add_text('Anki Connect URL', 'anki_connect_url', span=4)
        builder.add_text('Common Blocks directory', 'includes_directory', span=5)
        builder.add_text('Parameterised data', 'parameterised_config', span=5)
        builder.new_row(offset=2)
        builder.add_lable('Parameter')
        builder.add_lable('Parameter mapping')
        builder.add_lable('Variable')
        builder.add_lable(' ')
        builder.add_combobox('Logging level', 'logging', levels)
        builder.add_boolean('Can save changes?', 'apply')
        builder.new_column(offset=1)
        builder.new_row(offset=4)
        builder.add_lable('start')
        builder.add_text(None, 'parameter_start_marker')
        builder.add_text(None, 'mapping_start_marker')
        builder.add_text(None, 'variable_start_marker')
        builder.new_column(offset=2)
        builder.new_row(offset=4)
        builder.add_lable('end')
        builder.add_text(None, 'parameter_end_marker')
        builder.add_text(None, 'mapping_end_marker')
        builder.add_text(None, 'variable_end_marker')
        return builder.build()

    @staticmethod
    def _get_editor_settings() -> QWidget:
        builder = GridLayoutBuilder()
        builder.add_boolean('Use syntax highlighting?', 'editor_syntax_highlighting')
        builder.add_boolean('Number lines?', 'editor_line_numbers')
        builder.add_boolean('Highlight current line?', 'editor_line_highlights')
        builder.add_boolean('Allow code collapsing?', 'editor_code_collapsing')
        builder.add_boolean('Show hover tooltips?', 'editor_hover_tooltips')
        builder.add_boolean('Auto close brackets?', 'editor_autoclose')
        builder.add_boolean('Auto complete code?', 'editor_autocomplete')
        builder.add_boolean('Auto complete Anki fields?', 'anki_field_complete')
        builder.add_boolean('Auto indent?', 'editor_autoindent')
        builder.add_int('Indent size', 'editor_tab_indent')
        builder.new_column()
        builder.add_boolean('Auto update include changes?', 'auto_update_include_changes')
        builder.add_boolean('Auto delete common block use?', 'auto_delete_include_removal')
        return builder.build()

    @staticmethod
    def _get_colour_settings() -> QWidget:
        styles = [style for style in get_all_styles()]

        builder = GridLayoutBuilder()
        builder.add_combobox('Theme', 'theme', qdarktheme.get_themes())
        builder.new_row()
        builder.add_lable(' ')  # force row to occupy some space
        builder.new_row()
        builder.add_lable('Icons')
        builder.add_lable('Text and background')
        builder.add_lable('Current line')
        builder.add_lable('Highlighted')
        builder.add_lable('Filter')
        builder.add_lable('Common blocks')
        builder.new_column(offset=1)
        builder.new_row(offset=3)
        builder.add_lable('foreground')
        builder.add_colour(None, 'icon_foreground')
        builder.add_colour(None, 'editor_foreground')
        builder.add_colour(None, 'line_selection_foreground')
        builder.add_colour(None, 'text_selection_foreground')
        builder.add_colour(None, 'filter_selection_foreground')
        builder.add_colour(None, 'include_selection_foreground')
        builder.new_column(offset=1)
        builder.new_row(offset=3)
        builder.add_lable('background')
        builder.new_row()
        builder.add_colour(None, 'editor_background')
        builder.add_colour(None, 'line_selection_background')
        builder.add_colour(None, 'text_selection_background')
        builder.add_colour(None, 'filter_selection_background')
        builder.add_colour(None, 'include_selection_background')

        builder.new_column(offset=1)
        builder.add_combobox('Syntax highlighter style', 'editor_syntax_highlight_style', styles, span=4)
        builder.new_row(offset=3)
        builder.add_lable('Line numbers')
        builder.add_lable('Code collapsing')
        builder.add_lable('Hover tooltips')
        builder.add_lable('Hover tooltip highlights')
        builder.add_lable('Auto complete list')
        builder.add_lable('Auto complete list (alt)')
        builder.new_column(offset=1)
        builder.new_row(offset=3)
        builder.add_lable('foreground')
        builder.add_colour(None, 'line_numbers_foreground')
        builder.add_colour(None, 'code_expansion_foreground')
        builder.add_colour(None, 'hover_tooltip_foreground')
        builder.add_colour(None, 'hover_tooltip_highlight_foreground')
        builder.add_colour(None, 'autocomplete_foreground')
        builder.add_colour(None, 'autocomplete_alt_foreground')
        builder.new_column(offset=1)
        builder.new_row(offset=3)
        builder.add_lable('background')
        builder.add_colour(None, 'line_numbers_background')
        builder.add_colour(None, 'code_expansion_background')
        builder.add_colour(None, 'hover_tooltip_background')
        builder.add_colour(None, 'hover_tooltip_highlight_background')
        builder.add_colour(None, 'autocomplete_background')
        return builder.build()

    def accept(self) -> None:
        Settings.instance.save()
        super().accept()
        Settings.settings_changed_signal(self.parent()).emit(True)
