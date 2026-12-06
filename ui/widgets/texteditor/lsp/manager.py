import platform
import tempfile
from pathlib import Path

from PySide6.QtCore import Signal, QObject, Slot, QPoint

from model.text import EditableText
from model.settings import Settings
from model.anki.side import CardTemplateSide
from model.anki.styling import Styling
from model.files.textfile import TextFile
from ui.widgets.texteditor.lsp.client import SingleLanguageClient, _as_uri
from ui.widgets.texteditor.lsp.javascript import JavascriptLanguageClient
from model.language import Language


class LspManager(QObject):
    """routes HTML, CSS, and cross-file JS requests to the proper background server."""

    @staticmethod
    def is_lsp_required() -> bool:
        ### Tests if any features require lsp to be running"""
        autocomplete = Settings.instance.editor_autocomplete
        line_numbers = Settings.instance.editor_line_numbers
        code_folding = Settings.instance.editor_code_collapsing
        hover_tooltips = Settings.instance.editor_hover_tooltips
        return autocomplete or line_numbers or code_folding or hover_tooltips

    @staticmethod
    def lsp_name(data: EditableText) -> str:
        if isinstance(data, CardTemplateSide):
            return data.fullname()
        elif isinstance(data, TextFile):
            return data.filename
        elif isinstance(data, Styling):
            return str(data)

    instance = None

    def __new__(cls, bin_dir: str, dom_dts_dir: str):
        if cls.instance is None:
            LspManager.instance = super().__new__(cls)
        return cls.instance

    completions_ready = Signal(str, list)  # (virtual_name, labels)
    folding_ranges_ready = Signal(str, list)  # (virtual_name, ranges)
    hover_tooltip_received = Signal(str, str, QPoint, int)  # (virtual_name, text, position, seq)

    def __init__(self, bin_dir: str, dom_dts_dir: str, parent: QObject | None = None):
        super().__init__(parent)
        self._workspace_dir = Path(tempfile.gettempdir()) / 'anki_ide'
        self._dom_dts_dir = Path(dom_dts_dir)
        self._bin_dir = bin_dir
        self._servers = {}
        self._uri_to_name = {}  # uri -> filename

    def run(self):
        if not len(self._servers):
            self._workspace_dir.mkdir(parents=True, exist_ok=True)

            cmds = self._resolve_platform_binaries(Path(self._bin_dir))
            self._servers = {
                Language.HTML: SingleLanguageClient(Language.HTML, cmds['html'], parent=self),
                Language.CSS: SingleLanguageClient(Language.CSS, cmds['css'], parent=self),
                Language.JAVASCRIPT: JavascriptLanguageClient(cmds['js'], self._workspace_dir, self._dom_dts_dir,
                                                              parent=self)
            }

            for srv in self._servers.values():
                srv.completions_received.connect(self._forward_completions)
                srv.folding_ranges_received.connect(self._forward_folding)
                srv.hover_tooltip_received.connect(self._forward_hover)

    def shutdown(self) -> None:
        for srv in self._servers.values():
            srv.stop()

    def is_registered(self, filename: str) -> bool:
        return _as_uri(self._workspace_dir / filename) in self._uri_to_name

    def register_buffer(self, filename: str, lang: Language, text: str) -> None:
        if lang in self._servers:
            self._servers[lang].register_document(self._get_uri(filename), lang, text)

    def update_buffer(self, filename: str, lang: Language, text: str) -> None:
        if lang in self._servers:
            self._servers[lang].update_document(self._get_uri(filename), text)

    def request_completions(self, filename: str, lang: Language, line: int, char: int, trigger: str = None) -> None:
        if lang in self._servers:
            self._servers[lang].request_completions(self._get_uri(filename), line, char, trigger)

    def request_folding_ranges(self, filename: str, lang: Language) -> None:
        if lang in self._servers:
            uri = self._get_uri(filename)
            self._servers[lang].request_folding_ranges(uri)

    def request_hover_tooltip(self, filename: str, lang: Language, line: int, char: int, pos: QPoint, seq: int) -> None:
        if lang in self._servers:
            uri = self._get_uri(filename)
            self._servers[lang].request_hover_tooltip(uri, line, char, pos, seq)

    def _get_uri(self, filename: str) -> str:
        uri = _as_uri(self._workspace_dir / filename)
        self._uri_to_name[uri] = filename
        return uri

    @Slot(str, list)
    def _forward_completions(self, uri: str, labels: list):
        name = self._uri_to_name.get(uri)
        if name:
            self.completions_ready.emit(name, labels)

    @Slot(str, list)
    def _forward_folding(self, uri: str, ranges: list) -> None:
        name = self._uri_to_name.get(uri)
        if name:
            self.folding_ranges_ready.emit(name, ranges)

    @Slot(str, list)
    def _forward_hover(self, uri: str, markdown: str, pos: QPoint, seq: int) -> None:
        name = self._uri_to_name.get(uri)
        if name:
            self.hover_tooltip_received.emit(name, markdown, pos, seq)

    @staticmethod
    def _resolve_platform_binaries(bin_dir: Path) -> dict[str, list[str]]:
        sys_type = platform.system()
        # point to the local path of the embedded, standalone single-binary file
        if sys_type == 'Windows':
            d = 'win'
        elif sys_type == 'Darwin':
            d = 'mac-arm' if platform.machine() == 'arm64' else 'mac-x64'
        else:
            d = 'linux'

        return {
            'html': [str(bin_dir / d / 'html-lsp'), '--stdio'],
            'css': [str(bin_dir / d / 'css-lsp'), '--stdio'],
            'js': [str(bin_dir / d / 'deno.exe'), 'lsp']
        }
