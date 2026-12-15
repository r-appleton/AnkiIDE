import logging
import platform
import tempfile
from pathlib import Path

from PySide6.QtCore import Signal, QObject, Slot, QPoint
from PySide6.QtWidgets import QMessageBox, QProgressDialog

from application import Application
from model.text import EditableText
from model.settings import Settings
from model.anki.side import CardTemplateSide
from model.anki.styling import Styling
from model.files.textfile import TextFile
from singleton import QtSingleton
from ui.widgets.texteditor.lsp.client import SingleLanguageClient, _as_uri
from ui.widgets.texteditor.lsp.download import Download
from ui.widgets.texteditor.lsp.github import GitHubAsset
from ui.widgets.texteditor.lsp.javascript import JavascriptLanguageClient
from model.language import Language
from ui.widgets.texteditor.lsp.manifest import Manifest


class LspManager(QObject, metaclass=QtSingleton):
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

    completions_ready = Signal(str, list)  # (virtual_name, labels)
    folding_ranges_ready = Signal(str, list)  # (virtual_name, ranges)
    hover_tooltip_received = Signal(str, str, QPoint, int)  # (virtual_name, text, position, seq)

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._running = False
        self._workspace_dir = Path(tempfile.gettempdir()) / 'anki_ide'
        self._manifest = Manifest()
        self._servers = {}
        self._uri_to_name = {}  # uri -> filename

    def run(self):
        if not self._running:
            self._running = True
            self._workspace_dir.mkdir(parents=True, exist_ok=True)

            # note: if self._servers remains empty LSP is disabled
            if self._is_lsp_available():
                self._start_servers()

    def shutdown(self) -> None:
        for srv in self._servers.values():
            srv.stop()
        self._servers = {}
        self._running = False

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

    def _start_servers(self) -> None:
        cmds = self._resolve_platform_binaries()
        self._servers = {
            Language.HTML: SingleLanguageClient(Language.HTML, cmds[Language.HTML], parent=self),
            Language.CSS: SingleLanguageClient(Language.CSS, cmds[Language.CSS], parent=self),
            Language.JAVASCRIPT: JavascriptLanguageClient(cmds[Language.JAVASCRIPT], self._workspace_dir,
                                                          self._manifest.active_directory, parent=self)
        }

        for srv in self._servers.values():
            srv.completions_received.connect(self._forward_completions)
            srv.folding_ranges_received.connect(self._forward_folding)
            srv.hover_tooltip_received.connect(self._forward_hover)

    def _resolve_platform_binaries(self) -> dict[Language, list[str]]:
        # point to the local path of the embedded, standalone single-binary file
        if Application.instance.platform == 'windows-x64':
            return {
                Language.HTML: [str(self._manifest.active_directory / 'html-lsp'), '--stdio'],
                Language.CSS: [str(self._manifest.active_directory / 'css-lsp'), '--stdio'],
                Language.JAVASCRIPT: [str(self._manifest.active_directory / 'deno.exe'), 'lsp']
            }
        else:
            return {
                Language.HTML: [str(self._manifest.active_directory / 'html-lsp'), '--stdio'],
                Language.CSS: [str(self._manifest.active_directory / 'css-lsp'), '--stdio'],
                Language.JAVASCRIPT: [str(self._manifest.active_directory / 'js-lsp'), '--stdio']
            }

    def _is_lsp_available(self) -> bool:
        if not self._manifest.check_files_installed():
            msg = f"""<p>
                     The LSP servers are required for the following features:
                     <ul>
                       <li>code folding</li>
                       <li>hover tooltips</li>
                       <li>auto completion</li>
                     </ul>
                     {Application.instance.name} will still work without them, but with these features disabled."""
            asset, files = self._manifest.get_asset_details()
            if asset is None:
                # no binaries for this platform - warn LSP disabled
                QMessageBox.information(self.parent(),
                                        'Download LSP',
                                        f'<b>No LSP servers are available for this operating system.</b>{msg}')
                return False
            else:
                # allow user to download LSP binaries - if declined LSP remains disabled
                reply = QMessageBox.question(self.parent(),
                                             'Download LSP',
                                             f'<b>Download LSP servers from GitHub?</b>{msg}')
                if reply == QMessageBox.StandardButton.Yes:
                    # install is done on a background thread
                    download = Download(self._manifest, asset, files, self)
                    download.finished.connect(self._install_finished)
                    download.start()
                return False

        return True

    def _install_finished(self, status: bool) -> None:
        if status:
            self._start_servers()
            msg = f"""<p>
                     The LSP servers have been downloaded.
                     <p>
                     The following features are now available:
                     <ul>
                       <li>code folding</li>
                       <li>hover tooltips</li>
                       <li>auto completion</li>
                     </ul>
                     """
            QMessageBox.information(self.parent(), 'Download LSP', msg)
