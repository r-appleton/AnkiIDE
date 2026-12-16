import re
from pathlib import Path

from ui.widgets.texteditor.lsp.client import SingleLanguageClient
from model.language import Language

GLOBAL_SYMBOLS_FILE = 'untitled:/__card_symbols__.d.ts'


class JavascriptLanguageClient(SingleLanguageClient):
    """Manages one background LSP server process for javascript (which requires some special handling)."""

    def __init__(self, command: list[str], workspace_dir: Path, app_bin_dir: Path, parent=None):
        self._workspace_dir = workspace_dir
        self._resource_file_dir = app_bin_dir
        self._all_javascript_files = {}
        self._prepare_deno_workspace()
        init_options = {'enable': True, 'lint': False, 'unstable': False}
        super().__init__(Language.JAVASCRIPT, command, init_options, parent)

    def _on_initialised(self) -> None:
        # open a hidden virtual globals buffer so Deno loads DOM types (document, Audio, window, etc.)
        payload = {'textDocument': {'uri': '', 'languageId': 'typescript', 'version': 1, 'text': ''}}

        payload['textDocument']['uri'] = 'untitled:/__dom_globals__.d.ts'
        payload['textDocument']['text'] = '/// <reference lib="dom"/>\n/// <reference lib="dom.iterable"/>\n'
        self._send_notification('textDocument/didOpen', payload)

        payload['textDocument']['uri'] = GLOBAL_SYMBOLS_FILE
        payload['textDocument']['text'] = ''
        self._send_notification('textDocument/didOpen', payload)

        for defs in ['anki_globals.d.ts', 'anki_droid.d.ts']:
            extra_defs = self._resource_file_dir / defs
            if extra_defs.exists():
                payload['textDocument']['uri'] = 'untitled:/__' + defs
                payload['textDocument']['text'] = extra_defs.read_text(encoding='utf-8')
                self._send_notification('textDocument/didOpen', payload)

        super()._on_initialised()

    def _prepare_deno_workspace(self) -> None:
        if self._resource_file_dir.exists():
            dom_src = self._resource_file_dir / 'lib.dom.d.ts'
            cleaned = dom_src.read_text(encoding='utf-8').replace('/// <reference no-default-lib="true"/>', '')
            (self._workspace_dir / 'lib.dom.d.ts').write_text(cleaned, encoding='utf-8')

    def register_document(self, uri: str, lang: Language, text: str) -> None:
        super().register_document(uri, lang, text)
        self._all_javascript_files[uri] = text
        self._rebuild_cross_file_declarations(uri)

    def update_document(self, uri: str, text: str) -> None:
        super().update_document(uri, text)
        if uri != GLOBAL_SYMBOLS_FILE:
            self._rebuild_cross_file_declarations(uri)

    def _rebuild_cross_file_declarations(self, active_uri: str) -> None:
        """Extracts top-level functions and vars from all OTHER JS files as ambient globals in the active file."""
        decls = []
        for uri, code in self._all_javascript_files.items():
            if uri == active_uri:
                continue
            # match top-level function declarations: function myHelper(a, b)
            for match in re.finditer(r'^\s*(?:async\s+)?function\s+([a-zA-Z_$][\w$]*)\s*\(([^)]*)\)', code, re.M):
                fn_name, params = match.group(1), match.group(2).strip()
                # convert JS params to untyped TS params: (a, b) -> (a?: any, b?: any)
                if params:
                    param_list = ', '.join(f'{p.split("=")[0].strip()}?: any' for p in params.split(',') if p.strip())
                else:
                    param_list = ''
                decls.append(f'declare function {fn_name}({param_list}): any;')

            # match top-level const / let / var declarations
            for match in re.finditer(r'^\s*(?:const|let|var)\s+([a-zA-Z_$][\w$]*)', code, re.M):
                var_name = match.group(1)
                decls.append(f'declare var {var_name}: any;')

        self.update_document(GLOBAL_SYMBOLS_FILE, '\n'.join(decls) + '\n')
