"""Interface to GitHub re. downloading optional external AnkiIDE dependencies."""
import hashlib
from dataclasses import dataclass

from pathlib import Path
from typing import Callable, Any

import requests


@dataclass
class GitHubAsset:
    name: str
    tag: str
    sha256: str

    def __init__(self, name: str, tag: str, sha256: str):
        sha256 = sha256.lower()
        if len(sha256) != 64 or any(c not in '0123456789abcdef' for c in sha256):
            raise RuntimeError('A valid trusted SHA-256 checksum must be configured before installation.')
        self.name = name
        self.tag = tag
        self.sha256 = sha256


class GitHub:
    def __init__(self, user: str, repo: str):
        self._user = user
        self._repo = repo

    def download(self, download: GitHubAsset, dest: Path, callback: Callable[[int], None] = None) -> tuple[Path, str]:
        asset = self._get_asset_details(download.name, download.tag)
        zip_path = self._download_asset(download.name, asset['browser_download_url'], dest, callback)
        actual_sha256 = self._verify_downloaded_asset(zip_path, download.name, download.sha256)
        return zip_path, actual_sha256

    @staticmethod
    def calculate_sha256(path: Path) -> str:
        """Calculate the SHA-256 checksum of a file."""
        digest = hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b''):
                digest.update(chunk)
        return digest.hexdigest()

    def _get_asset_details(self, name: str, tag: str) -> Any:
        # locate the GitHub release.
        api_url = f'https://api.github.com/repos/{self._user}/{self._repo}/releases/tags/{tag}'
        response = requests.get(api_url, headers={'Accept': 'application/vnd.github+json'}, timeout=30)
        response.raise_for_status()
        release = response.json()

        asset = next((item for item in release['assets'] if item['name'] == name), None)
        if asset is None:
            raise RuntimeError(f'Release asset not found: {name}')
        return asset

    @staticmethod
    def _download_asset(name: str, url: str, dest_dir: Path, progress_callback: Callable[[int], None] = None) -> Path:
        zip_path = dest_dir / name
        with requests.get(url, stream=True, timeout=(30, 120)) as download:
            download.raise_for_status()
            total = int(download.headers.get('content-length', 0))
            downloaded = 0
            with zip_path.open('wb') as f:
                for chunk in download.iter_content(1024 * 1024):
                    if not chunk:
                        continue
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total:
                        progress_callback(int(downloaded * 100 / total))
        return zip_path

    def _verify_downloaded_asset(self, zip_path: Path, name: str, expected_sha256: str) -> str:
        # verify the downloaded archive.
        actual_sha256 = self.calculate_sha256(zip_path)
        if actual_sha256 != expected_sha256:
            msg = f'{name} checksum verification failed. The downloaded archive may have been modified.'
            raise RuntimeError(msg)
        return actual_sha256
