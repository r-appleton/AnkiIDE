import logging
import os
from pathlib import Path

from PySide6.QtCore import Slot, QObject, Signal, QPoint

from model.language import Language
from ui.widgets.texteditor.lsp.worker import Worker


def _as_uri(path: Path) -> str:
    return f'untitled:/{os.path.basename(path.resolve().as_posix())}'


class SingleLanguageClient(QObject):
    """Manages one background LSP server process (HTML, CSS, or JS)."""
    completions_received = Signal(str, list)  # (uri, labels)
    folding_ranges_received = Signal(str, list)  # (uri, ranges)
    hover_tooltip_received = Signal(str, str, QPoint, int)  # (virtual_name, text, position, seq)

    def __init__(self, language: Language, command: list[str], init_options: dict = None, parent=None):
        super().__init__(parent)
        self._language = language
        self._request_id = 0
        self._initialize_request_id = None
        self._is_initialized = False

        self._doc_versions = {}  # uri -> int
        self._pending_requests = {}  # req_id -> (method, uri, trigger_char / point)
        self._pending_files = []  # (uri, lang, text) : queue files if editors try to load too early

        self._worker = Worker(command, self)
        self._worker.message_received.connect(self._on_message)

        # handshake sequence: register the flat memory workspace context root
        self._initialize_request_id = self._send_request('initialize', {
            'processId': os.getpid(),
            'rootUri': None,
            'capabilities': {
                'textDocument': {
                    'completion': {'completionItem': {'snippetSupport': False}},
                    'foldingRange': {'lineFoldingOnly': True},
                    'hover': {'contentFormat': ['markdown', 'plaintext']},
                }
            },
            'initializationOptions': init_options or {}
        })
        self._send_notification('initialized', {})

    def stop(self) -> None:
        self._worker.stop()

    def register_document(self, uri: str, lang: Language, text: str) -> None:
        """Registers a file or queues it if the server is still booting up."""
        if self._is_initialized:
            self._doc_versions[uri] = 1
            self._send_notification('textDocument/didOpen', {
                'textDocument': {'uri': uri, 'languageId': str(lang), 'version': 1, 'text': text}
            })
        else:
            self._pending_files.append((uri, lang, text))

    def update_document(self, uri: str, text: str) -> None:
        if self._is_initialized:
            self._doc_versions[uri] = self._doc_versions.get(uri, 1) + 1
            self._send_notification('textDocument/didChange', {
                'textDocument': {'uri': uri, 'version': self._doc_versions[uri]},
                'contentChanges': [{'text': text}]
            })
        else:
            # update queued initial text if not yet opened
            self._pending_files = [(u, l, text if u == uri else t) for (u, l, t) in self._pending_files]

    def request_completions(self, uri: str, line: int, char: int, trigger: str | None) -> None:
        if self._is_initialized:
            payload = {'textDocument': {'uri': uri}, 'position': {'line': line, 'character': char}}
            if trigger is not None:
                payload['context'] = {'triggerKind': 2, 'triggerCharacter': trigger}
            self._send_request('textDocument/completion', payload, meta=('completion', uri, trigger))

    def request_folding_ranges(self, uri: str) -> None:
        if self._is_initialized:
            self._send_request('textDocument/foldingRange', {'textDocument': {'uri': uri}}, meta=('folding', uri, None))

    def request_hover_tooltip(self, uri: str, line: int, char: int, pos: QPoint, seq: int) -> None:
        if self._is_initialized:
            payload = {'textDocument': {'uri': uri}, 'position': {'line': line, 'character': char}}
            self._send_request('textDocument/hover', payload, meta=('hover', uri, (pos, seq)))

    @Slot(dict)
    def _on_message(self, msg: dict) -> None:
        # check if this payload is the response matching our initialize request ID
        if 'id' in msg and msg['id'] == self._initialize_request_id:
            self._is_initialized = True
            self._on_initialised()
            return

        # handle standard incoming autocompletion arrays
        # (matching response to tracked request)
        if 'id' in msg and msg['id'] in self._pending_requests:
            req_type, uri, extra_info = self._pending_requests.pop(msg['id'])
            result = msg.get('result')
            if result is None:
                return

            if req_type == 'completion':
                items = result.get('items', result) if isinstance(result, dict) else result
                if isinstance(items, list):
                    # filter out kind == 1 (LSP CompletionItemKind.Text = plain word tokens in file)
                    # real properties/methods/variables have kinds like 2 (Method), 3 (Function), 5 (Field),
                    # 6 (Variable), 10 (Property)
                    if extra_info == '.':
                        valid_kinds = {2, 3, 4, 5, 10}
                        labels = [i['label'] for i in items if 'label' in i and i.get('kind') in valid_kinds]
                    else:
                        labels = [i['label'] for i in items if 'label' in i]
                    self.completions_received.emit(uri, labels)
            elif req_type == 'folding':
                # returns list of dicts: [{'startLine': 0, 'endLine': 5, ...}, ...]
                if isinstance(result, list):
                    self.folding_ranges_received.emit(uri, result)
            elif req_type == 'hover':
                if 'contents' in result:
                    text = self._extract_hover_markdown(result['contents'])
                    if text.strip():
                        pos, seq = extra_info
                        self.hover_tooltip_received.emit(uri, text, pos, seq)

    def _on_initialised(self) -> None:
        # send the mandatory secondary 'initialized' phase verification notification
        self._send_notification('initialized', {})

        # flush out any in-memory files that were waiting in the queue
        for uri, lang, text in self._pending_files:
            self.register_document(uri, lang, text)
        self._pending_files.clear()
        logging.info(f'[LSP Handshake Status]: {self._language} client fully initialized.')

    def _send_request(self, method: str, params: dict, meta: tuple = None) -> int:
        self._request_id += 1
        if meta:
            self._pending_requests[self._request_id] = meta
        self._worker.send_payload({'jsonrpc': '2.0', 'id': self._request_id, 'method': method, 'params': params})
        return self._request_id

    def _send_notification(self, method: str, params: dict) -> None:
        self._worker.send_payload({'jsonrpc': '2.0', 'method': method, 'params': params})

    @staticmethod
    def _extract_hover_markdown(contents: str) -> str:
        # standard MarkupContent: {'kind': 'markdown', 'value': '...'}
        if isinstance(contents, dict):
            return contents.get('value', '')
        if isinstance(contents, str):
            return contents
        # legacy MarkedString[] format (sometimes returned by CSS/HTML servers)
        if isinstance(contents, list):
            blocks = []
            for item in contents:
                if isinstance(item, str):
                    blocks.append(item)
                elif isinstance(item, dict):
                    val = item.get('value', '')
                    lang = item.get('language')
                    blocks.append(f'```{lang}\n{val}\n```' if lang else val)
            return '\n\n---\n\n'.join(blocks)
        return ''