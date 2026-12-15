import os
import platform
from pathlib import Path

from singleton import Singleton


class Application(metaclass=Singleton):
    def __init__(self):
        system = platform.system()
        machine = platform.machine().lower()
        if system == 'Windows':
            self._user_dir = Path(os.environ['LOCALAPPDATA']) / self.name
            self._platform = 'windows-x64' if machine in ('amd64', 'x86_64') else None
        elif system == 'Linux':
            self._user_dir = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share')) / 'anki-ide'
            self._platform = 'linux-x64' if machine in ('amd64', 'x86_64') else None
        elif system == 'Darwin':
            self._user_dir = Path.home() / 'Library/Application Support' / self.name
            self._platform = 'macos-x64' if machine == 'amd64' else None
        else:
            raise RuntimeError('Unsupported operating system')

        self._user_dir.mkdir(parents=True, exist_ok=True)
        self._bin_dir = self._user_dir / 'bin'
        self._bin_dir.mkdir(parents=True, exist_ok=True)

    @property
    def name(self) -> str:
        return 'Anki IDE'

    @property
    def platform(self) -> str | None:
        return self._platform

    def get_user_data_dir(self) -> Path:
        return self._user_dir

    def get_binary_dir(self) -> Path:
        return self._bin_dir
