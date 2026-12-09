import ctypes
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
import re
import subprocess
import sys
import winreg

import pywintypes
import win32con
import win32file
from PySide6.QtCore import QSettings

from translations import LANGUAGES

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "MandoMeter"
RUN_COMMAND_LIMIT = 260


def windows_display_language() -> str:
    language_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
    return "ja" if language_id & 0x3FF == 0x11 else "en"


class TraySettings:
    def __init__(self, path: Path):
        self.path = path
        self._language: str | None = None
        self.initial_language_save_failed = False

    def _new_settings(self):
        return QSettings(str(self.path), QSettings.Format.IniFormat)

    @staticmethod
    def _check_status(settings) -> None:
        if settings.status() != QSettings.Status.NoError:
            raise OSError("設定ファイルを読み書きできませんでした。")

    def _read(self, key: str):
        try:
            settings = self._new_settings()
            settings.sync()
            self._check_status(settings)
            present = settings.contains(key)
            value = settings.value(key) if present else None
            self._check_status(settings)
            return present, value
        except Exception as error:
            if isinstance(error, OSError):
                raise
            raise OSError("設定ファイルを読み込めませんでした。") from error

    def _save(self, key: str, value) -> None:
        settings = self._new_settings()
        try:
            settings.sync()
            self._check_status(settings)
            existed = settings.contains(key)
            previous = settings.value(key) if existed else None
            self._check_status(settings)
        except Exception as error:
            raise OSError("設定ファイルを読み込めませんでした。") from error

        write_error = False
        try:
            settings.setValue(key, value)
            settings.sync()
            write_error = settings.status() != QSettings.Status.NoError
        except Exception:
            write_error = True
        if not write_error:
            return

        # QSettings keeps the first error on an instance. Use a fresh instance
        # to attempt a key-scoped rollback; disk recovery cannot be guaranteed
        # while the underlying write failure persists.
        try:
            if existed:
                settings.setValue(key, previous)
            else:
                settings.remove(key)
        except Exception:
            pass
        try:
            rollback = self._new_settings()
            if existed:
                rollback.setValue(key, previous)
            else:
                rollback.remove(key)
            rollback.sync()
        except Exception:
            pass
        raise OSError("設定を保存できませんでした。")

    def language(self, session: Path) -> str:
        if self._language is not None:
            return self._language
        try:
            present, saved = self._read("language")
        except OSError:
            present, saved = False, None
        if present and isinstance(saved, str) and saved in LANGUAGES:
            self._language = saved
            return saved
        legacy = self.path.is_file() or session.is_file() or session.with_suffix(".lock").is_file()
        chosen = "ja" if legacy else windows_display_language()
        self._language = chosen
        try:
            self.set_language(chosen)
        except OSError:
            self.initial_language_save_failed = True
        return chosen

    def set_language(self, language: str) -> None:
        self._save("language", language)
        self._language = language
        self.initial_language_save_failed = False

    def auto_refresh(self) -> bool:
        try:
            present, value = self._read("auto_refresh")
        except OSError:
            return False
        if not present:
            return True
        if isinstance(value, bool):
            return value
        if isinstance(value, int):
            return value == 1
        if isinstance(value, str):
            normalized = value.strip().casefold()
            return normalized in ("true", "1")
        return False

    def set_auto_refresh(self, enabled: bool) -> None:
        self._save("auto_refresh", bool(enabled))


class StartupState(Enum):
    UNREGISTERED = auto()
    CURRENT = auto()
    REPAIRABLE = auto()
    FOREIGN = auto()
    READ_ERROR = auto()


@dataclass(frozen=True)
class StartupRepair:
    command: str
    kind: int
    old_path: Path
    new_path: Path


def _file_attributes(path: str) -> int:
    # pywin32 may return -1 without raising when GetFileAttributes fails.
    # Capture the native last error immediately, before any other Win32 call.
    get_attributes = ctypes.WinDLL("kernel32", use_last_error=True).GetFileAttributesW
    get_attributes.argtypes = [ctypes.c_wchar_p]
    get_attributes.restype = ctypes.c_uint32
    ctypes.set_last_error(0)
    result = get_attributes(path)
    if result == 0xFFFFFFFF:
        raise ctypes.WinError(ctypes.get_last_error())
    return result


def missing_local_executable(path: Path) -> bool:
    root = Path(path.anchor)
    directory = win32con.FILE_ATTRIBUTE_DIRECTORY
    reparse = win32con.FILE_ATTRIBUTE_REPARSE_POINT
    try:
        if win32file.GetDriveType(str(root)) != win32con.DRIVE_FIXED:
            return False
        parent = root
        for part in path.parts[1:]:
            attributes = _file_attributes(str(parent))
            if not attributes & directory or attributes & reparse:
                return False
            child = parent / part
            try:
                _file_attributes(str(child))
            except OSError as error:
                # Probe one component of a known directory at a time. An
                # unavailable path or a reparse point is not proof of absence.
                return error.winerror == 2 and (
                    _file_attributes(str(parent)) & (directory | reparse)
                ) == directory
            parent = child
    except (OSError, pywintypes.error):
        return False
    return False


class WindowsStartup:
    def __init__(self, launcher: Path):
        running = Path(sys.executable)
        executable = running.resolve()
        self.repairable_exe = (
            getattr(sys, "frozen", False)
            and running.name.lower() == executable.name.lower() == "mandometer.exe"
        )
        if getattr(sys, "frozen", False):
            self.command_paths = (executable,)
        else:
            self.command_paths = (executable.with_name("pythonw.exe"), launcher.resolve())
        self.command = subprocess.list2cmdline([str(path) for path in self.command_paths])

    def _read_registration(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
                return winreg.QueryValueEx(key, RUN_NAME)
        except FileNotFoundError:
            return None

    def _repair_candidate(self, value, kind) -> StartupRepair | None:
        if not self.repairable_exe or kind != winreg.REG_SZ or not isinstance(value, str):
            return None
        if len(value) > RUN_COMMAND_LIMIT:
            return None
        raw = value[1:-1] if value.startswith('"') and value.endswith('"') else value
        if value != subprocess.list2cmdline([raw]):
            return None
        if not re.fullmatch(r'[A-Za-z]:\\[^<>:"/|?*%\x00-\x1f]+', raw):
            return None
        for part in raw[3:].split("\\"):
            if not part or part.endswith((" ", ".")) or re.fullmatch(
                r"(?i)(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[0-9¹²³]|LPT[0-9¹²³])",
                part.split(".", 1)[0].rstrip(" "),
            ):
                return None
        old_path = Path(raw)
        current = self.command_paths[0]
        if old_path.name.lower() != "mandometer.exe" or old_path == current:
            return None
        if not missing_local_executable(old_path):
            return None
        return StartupRepair(value, kind, old_path, current)

    def registration_state(self) -> tuple[StartupState, StartupRepair | None]:
        try:
            registration = self._read_registration()
        except OSError:
            return StartupState.READ_ERROR, None
        if registration is None:
            return StartupState.UNREGISTERED, None
        value, kind = registration
        if kind == winreg.REG_SZ and value == self.command:
            return StartupState.CURRENT, None
        candidate = self._repair_candidate(value, kind)
        if candidate is not None:
            return StartupState.REPAIRABLE, candidate
        return StartupState.FOREIGN, None

    def repair(self, confirmed: StartupRepair) -> None:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE,
        ) as key:
            expected = (confirmed.command, confirmed.kind)
            registration = winreg.QueryValueEx(key, RUN_NAME)
            if (
                registration != expected
                or not confirmed.new_path.is_file()
                or len(self.command) > RUN_COMMAND_LIMIT
                or self._repair_candidate(*registration) != confirmed
            ):
                raise OSError("Startup repair conditions changed")
            # Windows has no compare-and-set for this value. Keep the final
            # comparison next to the write and use the same key handle.
            if winreg.QueryValueEx(key, RUN_NAME) != expected:
                raise OSError("Startup registration changed")
            winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, self.command)
        if self._read_registration() != (self.command, winreg.REG_SZ):
            raise OSError("Could not verify the startup registration")

    def registered_command(self) -> str | None:
        registration = self._read_registration()
        if registration is None:
            return None
        value, kind = registration
        if kind != winreg.REG_SZ or value != self.command:
            raise OSError("MandoMeter の自動起動に別の登録が見つかりました。")
        return value

    def is_enabled(self) -> bool:
        return self.registered_command() is not None

    def set_enabled(self, enabled: bool) -> None:
        registered = self.is_enabled()
        if enabled == registered:
            return
        if enabled:
            if not all(path.is_file() for path in self.command_paths):
                raise OSError("自動起動用の起動ファイルが見つかりません。")
            if len(self.command) > RUN_COMMAND_LIMIT:
                raise OSError("自動起動用のパスが長すぎます。")
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, self.command)
        else:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, RUN_NAME)
