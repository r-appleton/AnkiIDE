import json
import logging
import os
import tempfile
from pathlib import Path

from application import Application
from ui.widgets.texteditor.lsp.github import GitHub, GitHubAsset

DEPENDENCY_VERSION = '1.0.0'

DEPENDENCIES = {
    'windows-x64': {
        'tag': 'lsp-windows-2.0.0',
        'asset': 'lsp-windows-dependencies-2.0.0.zip',
        'sha256': '609392b5c42979d574f8471e6f3372098840c9f408ca8f117123408deb73730a',
        'files': [
            'deno.exe',
            'css-lsp.exe',
            'html-lsp.exe',
            'lib.dom.d.ts',
            'anki_globals.d.ts',
            'anki_droid.d.ts'
        ]
    }
}


class Manifest:
    """Records details of lsp binaries installation."""

    def __init__(self):
        self._filename = Application.instance.get_binary_dir() / 'manifest.json'
        self._active_directory = None
        self._files = {}

        if self._filename.is_file():
            try:
                manifest = json.loads(self._filename.read_text(encoding='utf-8'))
                self._files = manifest.get('files', {})
                directory = manifest.get('install_dir')
                if directory:
                    path = Application.instance.get_binary_dir() / directory

                    # only allow directories inside of the binary directory.
                    if path.parent.resolve() == (Application.instance.get_binary_dir() / 'versions').resolve():
                        self._active_directory = path
                        logging.info(f'LSP active dir is: {self._active_directory}')
            except (OSError, ValueError, TypeError):
                logging.exception('Error reading LSP installation manifest')

    @property
    def active_directory(self) -> Path | None:
        """Return the directory containing the active LSP binaries."""
        return self._active_directory

    def switch_active_directory(self, tag: str, sha256: str, install_dir: str, checksums: dict[str, str]) -> None:
        """Atomically replace the active installation manifest."""
        manifest = {
            'version': DEPENDENCY_VERSION,
            'platform': Application.instance.platform,
            'release_tag': tag,
            'sha256': sha256,
            'install_dir': install_dir,
            'files': checksums
        }

        binary_dir = Application.instance.get_binary_dir()
        fd, temporary_name = tempfile.mkstemp(prefix='manifest-', suffix='.tmp', dir=binary_dir)
        temporary_path = Path(temporary_name)
        try:
            with os.fdopen(fd, 'w', encoding="utf-8") as f:
                # noinspection PyTypeChecker
                json.dump(manifest, f, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporary_path, self._filename)
            self._active_directory = Application.instance.get_binary_dir() / install_dir
            logging.info(f'changed LSP active dir to: {self._active_directory}')
            self._files = checksums
        finally:
            if temporary_path.exists():
                temporary_path.unlink()

    def check_files_installed(self) -> bool:
        """Return True if all required LSP binaries are installed, and checksums match."""
        if Application.instance.platform not in DEPENDENCIES or self.active_directory is None:
            return False

        for name in self._files:
            path = self.active_directory / name
            if not path.is_file():
                return False
            if GitHub.calculate_sha256(path) != self._files[name]:
                return False

        return True

    @staticmethod
    def get_asset_details() -> tuple[GitHubAsset | None, list[str]]:
        if Application.instance.platform not in DEPENDENCIES:
            return None, []
        else:
            dependency = DEPENDENCIES[Application.instance.platform]
            return GitHubAsset(dependency['asset'], dependency['tag'], dependency['sha256']), dependency['files']
