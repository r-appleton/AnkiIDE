"""Download optional external Anki IDE dependencies (in a background thread)."""
import os
import shutil
import stat
import tempfile
import zipfile

from pathlib import Path

from PySide6.QtCore import QThread, QObject, Signal

from application import Application
from ui.widgets.texteditor.lsp.github import GitHubAsset, GitHub
from ui.widgets.texteditor.lsp.manifest import Manifest


class Download(QThread):
    progress = Signal(int)
    finished = Signal(bool)

    def __init__(self, manifest: Manifest, asset: GitHubAsset, files: list[str], parent: QObject | None = None):
        super().__init__(parent)
        self.setObjectName(asset.name)
        self._github = GitHub('r-appleton', 'AnkiIDE')
        self._manifest = manifest
        self._asset = asset
        self._files = files

    def run(self) -> None:
        try:
            self._install()
            self.finished.emit(True)
        except RuntimeError as x:
            logging.exception(f'Could not download {self._asset.name}')
            self.finished.emit(False)

    def _install(self) -> None:
        """Download, verify and atomically activate dependencies."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # download into a temporary directory.
            callback = lambda p: self.progress.emit(p)
            zip_path, actual_sha256 = self._github.download(self._asset, Path(temp_dir), callback)

            # prepare a unique version directory.
            versions_dir = Application.instance.get_binary_dir() / 'versions'
            versions_dir.mkdir(parents=True, exist_ok=True)

            version_id = f'{self._asset.tag}-{actual_sha256[:16]}'
            final_dir = versions_dir / version_id

            # check whether or not this version is already completely installed.
            installation_valid = final_dir.is_dir() and all((final_dir / name).is_file() for name in self._files)

            # extract and validate before activation
            if not installation_valid:
                # remove an incomplete installation
                if final_dir.exists():
                    shutil.rmtree(final_dir)

                staging_dir = Path(tempfile.mkdtemp(prefix='install-', dir=versions_dir))
                try:
                    with zipfile.ZipFile(zip_path) as archive:
                        self._validate_archive(archive)
                        archive.extractall(staging_dir)

                    # verify all files staged
                    self._verify_files_present(staging_dir)

                    # publish the completed directory - this is on the same filesystem
                    os.replace(staging_dir, final_dir)
                finally:
                    if staging_dir.exists():
                        shutil.rmtree(staging_dir, ignore_errors=True)

            # verify all files installed
            self._verify_files_present(final_dir)

            # activate the new version with one atomic manifest replacement.
            checksums = {name: GitHub.calculate_sha256(final_dir / name) for name in self._files}
            self._manifest.switch_active_directory(self._asset.tag, actual_sha256, f'versions/{version_id}', checksums)

    def _validate_archive(self, archive: zipfile.ZipFile) -> None:
        """Validate ZIP contents before extraction."""
        names = archive.namelist()
        if len(names) != len(self._files):
            raise RuntimeError('Unexpected number of files in dependency archive.')
        if set(names) != set(self._files):
            raise RuntimeError('Unexpected files in dependency archive: ' + ', '.join(names))

        for info in archive.infolist():
            name = info.filename
            if Path(name).name != name or '/' in name or '\\' in name or not name:
                raise RuntimeError(f'Invalid archive path: {name}')
            if info.is_dir():
                raise RuntimeError(f'Invalid archive entry (directory): {name}')

            # check linux file attributes only for linux-created ZIP entries.
            if info.create_system == 3:
                # reject directories and symbolic links.
                mode = info.external_attr >> 16
                if stat.S_ISLNK(mode):
                    raise RuntimeError(f'Invalid archive entry (symbolic link): {name}')
                if stat.S_IFMT(mode) not in (0, stat.S_IFREG):
                    raise RuntimeError(f'Unexpected archive entry type: {name}')

    def _verify_files_present(self, d: Path) -> None:
        for name in self._files:
            if not (d / name).is_file():
                raise RuntimeError(f'Missing dependency: {name}')
