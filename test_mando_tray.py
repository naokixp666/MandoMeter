import ast
import asyncio
import ctypes
import errno
from datetime import datetime
from decimal import Decimal
import os
from pathlib import Path
import re
import sys
from string import Formatter
import subprocess
import socket
import time
from tempfile import TemporaryDirectory
from threading import Event
from urllib.parse import urlsplit
import unittest
from unittest.mock import patch, Mock
import winreg

import pywintypes
import win32con

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import QEvent, QPoint, QRect, QSize, Qt, QThread, QSettings
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon

from mando_meter import CommunicationTimeout, ReauthorizationRequired, check_usage, login_callback
from mando_tray import (
    GRAY, GREEN, RED, YELLOW, REFRESH_INTERVAL_MS, DisplayState, TrayController,
    failure_status, popup_position, quota_colors, quota_icon,
    acquire_tray_lock, release_tray_lock, main,
)
from translations import TRANSLATIONS, message, translate
from tray_settings import RUN_KEY, RUN_NAME, StartupRepair, StartupState, TraySettings, WindowsStartup


class TrayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def memory_settings_factory(self, initial=None, *, failed_writes=0, read_error=False):
        state = {"values": dict(initial or {}), "failed_writes": failed_writes}

        class MemorySettings:
            Format = QSettings.Format
            Status = QSettings.Status

            def __init__(self, *_args):
                self._status = QSettings.Status.NoError
                self.dirty = False

            def sync(self):
                if self._status != QSettings.Status.NoError:
                    return
                if read_error and not self.dirty:
                    self._status = QSettings.Status.AccessError
                elif self.dirty and state["failed_writes"]:
                    state["failed_writes"] -= 1
                    self._status = QSettings.Status.AccessError
                self.dirty = False

            def status(self):
                return self._status

            def contains(self, key):
                return key in state["values"]

            def value(self, key):
                return state["values"].get(key)

            def setValue(self, key, value):
                state["values"][key] = value
                self.dirty = True

            def remove(self, key):
                state["values"].pop(key, None)
                self.dirty = True

        return MemorySettings, state

    def wait_for(self, condition):
        for _ in range(200):
            if condition():
                return
            QTest.qWait(10)
        self.fail("Qt condition timed out")

    def test_tray_lock_acquire_compete_release_and_mode_separation(self):
        regular = self.folder / "tray-instance.lock"
        test = self.folder / "tray-instance-test.lock"
        first = acquire_tray_lock(regular)
        self.addCleanup(first.close)
        self.assertIsNotNone(first)
        self.assertEqual(regular.stat().st_size, 0)
        self.assertIsNone(acquire_tray_lock(regular))
        test_lock = acquire_tray_lock(test)
        self.addCleanup(test_lock.close)
        self.assertIsNotNone(test_lock)
        self.assertIsNone(acquire_tray_lock(test))
        release_tray_lock(test_lock)
        release_tray_lock(first)
        second = acquire_tray_lock(regular)
        self.addCleanup(second.close)
        self.assertIsNotNone(second)
        release_tray_lock(second)
        self.assertTrue(regular.exists())
        final_lock = acquire_tray_lock(regular)
        self.addCleanup(final_lock.close)
        self.assertIsNotNone(final_lock)

    def test_tray_lock_excludes_another_process_and_releases(self):
        lock_path = self.folder / "tray-instance.lock"
        lock = acquire_tray_lock(lock_path)
        self.addCleanup(lock.close)
        script = (
            "from pathlib import Path; from mando_tray import acquire_tray_lock, release_tray_lock; "
            "import sys; lock=acquire_tray_lock(Path(sys.argv[1])); "
            "print('blocked' if lock is None else 'acquired', flush=True); "
            "release_tray_lock(lock) if lock is not None else None"
        )
        python = Path(sys.executable)
        command = [str(python), "-B", "-c", script, str(lock_path)]
        blocked = subprocess.run(command, capture_output=True, text=True, timeout=10, check=True)
        self.assertEqual(blocked.stdout.strip(), "blocked")
        release_tray_lock(lock)
        acquired = subprocess.run(command, capture_output=True, text=True, timeout=10, check=True)
        self.assertEqual(acquired.stdout.strip(), "acquired")

    def test_main_exits_quietly_on_lock_conflict(self):
        with (
            patch("mando_tray.sys.argv", ["run_tray.pyw"]),
            patch("mando_tray.QApplication", Mock()),
            patch("mando_tray.session_path", return_value=self.folder / "session.dpapi"),
            patch("mando_tray.acquire_tray_lock", return_value=None),
            patch("mando_tray.TraySettings") as settings,
            patch("mando_tray.TrayController") as controller,
            patch("mando_tray.QMessageBox.warning") as warning,
        ):
            self.assertEqual(main(), 0)
        settings.assert_not_called()
        controller.assert_not_called()
        warning.assert_not_called()

    def test_main_reports_lock_error_without_constructing_tray(self):
        for language, expected_message in (
            ("ja", "MandoMeter の起動ロックを取得できませんでした。"),
            ("en", "Could not acquire the MandoMeter instance lock."),
        ):
            with self.subTest(language=language):
                with (
                    patch("mando_tray.sys.argv", ["run_tray.pyw"]),
                    patch("mando_tray.windows_display_language", return_value=language),
                    patch("mando_tray.QApplication", Mock()),
                    patch("mando_tray.session_path", return_value=self.folder / "session.dpapi"),
                    patch("mando_tray.acquire_tray_lock", side_effect=OSError(errno.EIO, "private path")),
                    patch("mando_tray.TraySettings") as settings,
                    patch("mando_tray.TrayController") as controller,
                    patch("mando_tray.QMessageBox.warning") as warning,
                ):
                    self.assertEqual(main(), 1)
                settings.assert_not_called()
                controller.assert_not_called()
                warning.assert_called_once_with(None, "MandoMeter", expected_message)

    def controller(self, fetch, *, startup=None):
        settings = TraySettings(self.folder / "settings.ini")
        settings.set_language("ja")
        controller = TrayController(
            self.app, self.folder / "session.dpapi", settings,
            startup=startup, fetch=fetch,
        )

        def cleanup():
            controller.stop_worker()
            controller.tray.hide()
            controller.window.close()
            controller.deleteLater()
            QTest.qWait(1)

        self.addCleanup(cleanup)
        return controller

    def test_icon_colors_and_display(self):
        for value, expected in (
            (None, GRAY), (0, RED), (19, RED), (20, YELLOW),
            (49, YELLOW), (50, GREEN), (100, GREEN),
        ):
            with self.subTest(value=value):
                self.assertEqual(quota_colors(value)[0], expected)
                icon = quota_icon(value)
                self.assertFalse(icon.isNull())
                self.assertEqual(icon.pixmap(16, 16).toImage().pixelColor(8, 1).name(), expected)

        state = DisplayState(Decimal("49.9"), datetime.now(), "取得済み")
        self.assertEqual(state.remaining_display, 49)
        self.assertEqual(state.used_display, 51)
        self.assertIn("残り利用枠：49％", state.tooltip())
        self.assertIn("使用率：51％", state.tooltip())

    def test_clicks_refresh_and_failed_values_are_cleared(self):
        calls = []

        async def fetch(_path, *, allow_browser):
            self.assertFalse(allow_browser)
            self.assertNotEqual(QThread.currentThread(), self.app.thread())
            calls.append(True)
            if len(calls) == 2:
                raise CommunicationTimeout("通信タイムアウト")
            return Decimal("21")

        controller = self.controller(fetch)
        self.assertFalse(controller.window.isVisible())
        controller.tray.activated.emit(QSystemTrayIcon.ActivationReason.Trigger)
        self.assertTrue(controller.window.isVisible())
        controller.window.refresh.click()
        self.wait_for(lambda: controller.worker is None)
        self.assertEqual(controller.window.remaining.text(), "21％")
        self.assertEqual(controller.window.bar.value(), 79)
        self.assertIsNotNone(controller.state.last_success)
        succeeded_at = controller.state.last_success

        controller.refresh_action.trigger()
        self.wait_for(lambda: controller.worker is None)
        self.assertEqual(len(calls), 2)
        self.assertEqual(controller.window.remaining.text(), "—")
        self.assertIsNone(controller.state.remaining)
        self.assertEqual(controller.state.last_success, succeeded_at)
        self.assertIn("通信タイムアウト", controller.tray.toolTip())
        self.assertIn("最終成功", controller.tray.toolTip())
        self.assertNotIn("21％", controller.tray.toolTip())

    def test_no_overlapping_refresh_and_shutdown_waits_for_cleanup(self):
        entered, cleaned = Event(), Event()
        calls = []

        async def fetch(_path, *, allow_browser):
            calls.append(allow_browser)
            entered.set()
            try:
                await asyncio.Event().wait()
            finally:
                await asyncio.sleep(0.03)
                cleaned.set()

        controller = self.controller(fetch)
        with patch.object(self.app, "quit") as quit_app:
            controller.start_refresh()
            self.wait_for(entered.is_set)
            original = controller.worker
            controller.start_refresh()
            controller.start_auth()
            self.assertIs(controller.worker, original)
            controller.request_exit()
            self.assertFalse(quit_app.called)
            self.wait_for(lambda: controller.worker is None)
            self.assertTrue(cleaned.is_set())
            self.assertFalse(controller.timer.isActive())
            quit_app.assert_called_once()
        self.assertEqual(calls, [False])

    def test_cancel_interactive_callback_cleans_up_before_worker_exit(self):
        # Real loopback listener, simulated OS browser dispatch only.
        # No authentication request, account credentials or external network.
        for shutdown in ("tray", "about_to_quit"):
            with self.subTest(shutdown=shutdown):
                entered = Event()
                observed = {}
                url = "https://mcp.desktopcommander.app/authorize?state=unit-test-state"

                async def fetch(_path, *, allow_browser):
                    self.assertTrue(allow_browser)
                    with login_callback() as (uri, open_login, receive_code):
                        observed["port"] = urlsplit(uri).port
                        await open_login(url)
                        entered.set()
                        await receive_code()

                controller = self.controller(fetch)
                with (
                    patch("mando_meter.os.startfile") as launch,
                    patch.object(self.app, "quit") as quit_app,
                ):
                    controller.start_auth()
                    self.wait_for(entered.is_set)
                    start = time.monotonic()
                    if shutdown == "tray":
                        controller.request_exit()
                        self.assertFalse(quit_app.called)
                    else:
                        controller.stop_worker()
                    self.wait_for(lambda: controller.worker is None)
                    elapsed = time.monotonic() - start
                    print(f"Simulated interactive shutdown ({shutdown}): {elapsed:.3f}s")
                    self.assertLess(elapsed, 5)
                    launch.assert_called_once_with(url, "open")
                    with self.assertRaises(OSError):
                        with socket.create_connection(("127.0.0.1", observed["port"]), timeout=0.5):
                            self.fail("OAuth callback listener remained open")
                    if shutdown == "tray":
                        quit_app.assert_called_once()

    def test_automatic_refresh_and_settings_are_reloaded(self):
        calls = []

        async def fetch(_path, *, allow_browser):
            calls.append(allow_browser)
            return Decimal("71")

        controller = self.controller(fetch)
        self.assertEqual(controller.timer.interval(), REFRESH_INTERVAL_MS)
        self.assertTrue(controller.auto_action.isChecked())
        controller.timer.setInterval(40)
        controller.start()
        self.wait_for(lambda: len(calls) >= 2 and controller.worker is None)
        controller.auto_action.trigger()
        self.assertFalse(controller.timer.isActive())
        self.assertFalse(TraySettings(self.folder / "settings.ini").auto_refresh())
        calls_at_stop = len(calls)
        QTest.qWait(90)
        self.assertEqual(len(calls), calls_at_stop)
        controller.auto_action.trigger()
        self.assertTrue(TraySettings(self.folder / "settings.ini").auto_refresh())

    def test_authentication_requires_an_explicit_click(self):
        calls = []

        async def fetch(_path, *, allow_browser):
            calls.append(allow_browser)
            if not allow_browser:
                raise ReauthorizationRequired("アクセストークンが期限切れです。")
            return Decimal("21")

        controller = self.controller(fetch)
        controller.start_refresh()
        self.wait_for(lambda: controller.worker is None)
        controller.show_usage()
        self.assertTrue(controller.window.authenticate.isVisible())
        self.assertEqual(controller.window.status.text(), "認証が必要")
        self.assertIn("期限切れ", controller.window.detail.text())
        self.assertEqual(calls, [False])
        controller.window.authenticate.click()
        self.wait_for(lambda: controller.worker is None)
        self.assertEqual(calls, [False, True])
        self.assertFalse(controller.window.authenticate.isVisible())

    def test_real_backend_without_credentials_does_not_open_browser(self):
        with patch("mando_meter.login_callback") as browser:
            controller = self.controller(check_usage)
            controller.start_refresh()
            self.wait_for(lambda: controller.worker is None)
            self.assertEqual(controller.window.status.text(), "認証が必要")
            self.assertIn("認証情報がありません", controller.window.detail.text())
            browser.assert_not_called()

    def test_popup_toggle_escape_and_frameless_flags(self):
        controller = self.controller(None)
        flags = controller.window.windowFlags()
        self.assertEqual(controller.window.windowType(), Qt.WindowType.Tool)
        self.assertTrue(flags & Qt.WindowType.FramelessWindowHint)
        self.assertFalse(flags & Qt.WindowType.WindowMinimizeButtonHint)
        self.assertFalse(flags & Qt.WindowType.WindowCloseButtonHint)
        self.assertFalse(controller.window.isVisible())

        controller.tray.activated.emit(QSystemTrayIcon.ActivationReason.Trigger)
        self.assertTrue(controller.window.isVisible())
        controller.tray.activated.emit(QSystemTrayIcon.ActivationReason.DoubleClick)
        self.assertFalse(controller.window.isVisible())
        controller.tray.activated.emit(QSystemTrayIcon.ActivationReason.Trigger)
        QTest.keyClick(controller.window.refresh, Qt.Key.Key_Escape)
        self.assertFalse(controller.window.isVisible())
        self.assertFalse(controller.closing)

    def test_focus_loss_outside_and_tray_click_order(self):
        controller = self.controller(None)
        anchor = QRect(300, 300, 20, 20)
        trigger = QSystemTrayIcon.ActivationReason.Trigger
        with patch.object(controller.tray, "geometry", return_value=anchor), patch("mando_tray.QCursor") as cursor:
            controller.tray.activated.emit(trigger)
            cursor.pos.return_value = anchor.center()
            self.app.sendEvent(controller.window, QEvent(QEvent.Type.WindowDeactivate))
            self.assertTrue(controller.window.isVisible())
            self.assertTrue(controller.dismiss_timer.isActive())
            with patch("mando_tray.win32api.GetAsyncKeyState", return_value=-32768):
                controller.dismiss_after_tray_press()
            self.assertTrue(controller.dismiss_timer.isActive())
            with patch("mando_tray.win32api.GetAsyncKeyState", return_value=0):
                controller.dismiss_after_tray_press()
            self.assertTrue(controller.window.isVisible())
            self.assertTrue(controller.dismiss_timer.isActive())

            controller.tray.activated.emit(trigger)
            self.assertFalse(controller.window.isVisible())
            self.assertFalse(controller.dismiss_timer.isActive())
            controller.tray.activated.emit(trigger)
            self.assertTrue(controller.window.isVisible())

            cursor.pos.return_value = QPoint(30, 30)
            self.app.sendEvent(controller.window, QEvent(QEvent.Type.WindowDeactivate))
            self.assertFalse(controller.window.isVisible())

            controller.tray.activated.emit(trigger)
            controller.tray.activated.emit(QSystemTrayIcon.ActivationReason.Context)
            self.assertFalse(controller.window.isVisible())
            controller.menu.actions()[0].trigger()
            self.wait_for(controller.window.isVisible)
            self.assertFalse(controller.closing)

    def test_popup_stays_inside_secondary_work_area(self):
        area = QRect(-1280, -180, 1280, 840)
        size = QSize(354, 250)
        for anchor in (
            QRect(-18, 700, 16, 16), QRect(-1280, -200, 20, 20),
            QRect(-1300, 250, 18, 18), QRect(),
        ):
            with self.subTest(anchor=anchor):
                self.assertTrue(area.contains(QRect(popup_position(anchor, area, size), size)))
        self.assertEqual(popup_position(QRect(-20, 660, 16, 16), area, size).y(), 402)
        self.assertEqual(popup_position(QRect(-1260, -200, 16, 16), area, size).y(), -176)

    def test_bar_fill_and_gradient_follow_the_latest_usage(self):
        controller = self.controller(None)
        controller.show_usage()
        bar = controller.window.bar
        track = "#404b5e"
        for usage in (10, 50, 79, 100, 0, None):
            with self.subTest(usage=usage):
                controller.state = DisplayState(remaining=None if usage is None else Decimal(100 - usage))
                controller.render()
                image = bar.grab().toImage()
                middle = image.height() // 2
                pixels = [image.pixelColor(x, middle).name() for x in range(image.width())]
                target = image.width() * (usage or 0) / 100
                filled = sum(color != track for color in pixels)
                self.assertAlmostEqual(filled, target, delta=2)
                if usage:
                    self.assertNotEqual(pixels[4], pixels[int(target) - 5])
                self.assertEqual(bar.height(), 9)
                self.assertEqual(bar.value(), -1 if usage is None else usage)

    def test_hidden_popup_keeps_refreshing_and_reopens_with_latest_value(self):
        calls = []

        async def fetch(_path, *, allow_browser):
            calls.append(allow_browser)
            return Decimal(100 - len(calls))

        controller = self.controller(fetch)
        controller.timer.setInterval(50)
        controller.start()
        controller.show_usage()
        self.wait_for(lambda: controller.state.remaining is not None)
        QTest.keyClick(controller.window, Qt.Key.Key_Escape)
        self.assertFalse(controller.window.isVisible())
        first = controller.state.remaining
        self.wait_for(lambda: controller.state.remaining < first and controller.worker is None)
        self.assertTrue(controller.timer.isActive())
        self.assertFalse(controller.window.isVisible())
        controller.show_usage()
        self.assertEqual(controller.window.remaining.text(), f"{controller.state.remaining_display}％")
        self.assertTrue(all(not allow for allow in calls))

    def test_unexpected_error_details_are_not_displayed(self):
        status, detail = failure_status(RuntimeError("unit-test-secret"))
        self.assertEqual(status, "利用枠取得失敗")
        self.assertNotIn("unit-test-secret", detail)

    def test_startup_uses_only_the_mandometer_value_and_quotes_paths(self):
        root = self.folder / "Program Files"
        root.mkdir()
        launcher = root / "run tray.pyw"
        launcher.touch()
        python = root / "python.exe"
        pythonw = python.with_name("pythonw.exe")
        pythonw.touch()
        with patch("tray_settings.sys.executable", str(python)):
            startup = WindowsStartup(launcher)
        self.assertEqual(startup.command, f'"{pythonw}" "{launcher}"')
        self.assertEqual(startup.command, subprocess.list2cmdline([str(pythonw), str(launcher)]))

        with patch("tray_settings.winreg") as registry:
            read_key = registry.OpenKey.return_value.__enter__.return_value
            write_key = registry.CreateKeyEx.return_value.__enter__.return_value
            registry.QueryValueEx.side_effect = FileNotFoundError
            self.assertFalse(startup.is_enabled())
            startup.set_enabled(True)
            registry.CreateKeyEx.assert_called_once_with(
                registry.HKEY_CURRENT_USER, RUN_KEY, 0, registry.KEY_SET_VALUE,
            )
            registry.SetValueEx.assert_called_once_with(
                write_key, RUN_NAME, 0, registry.REG_SZ, startup.command,
            )

            registry.QueryValueEx.side_effect = None
            registry.QueryValueEx.return_value = startup.command, registry.REG_SZ
            startup.set_enabled(False)
            registry.DeleteValue.assert_called_once_with(read_key, RUN_NAME)
            registry.QueryValueEx.return_value = "other installation", registry.REG_SZ
            with self.assertRaises(OSError):
                startup.set_enabled(False)
            self.assertEqual(registry.DeleteValue.call_count, 1)


    def test_frozen_startup_uses_only_the_exe_and_leaves_python_registration_alone(self):
        folder = self.folder / "Program Files"
        folder.mkdir()
        exe = folder / "MandoMeter.exe"
        exe.touch()
        with patch("tray_settings.sys.frozen", True, create=True), patch("tray_settings.sys.executable", str(exe)):
            startup = WindowsStartup(self.folder / "missing.pyw")
        self.assertEqual(startup.command, f'"{exe}"')

        with patch("tray_settings.winreg") as registry:
            registry.QueryValueEx.return_value = '"pythonw.exe" "run_tray.pyw"', registry.REG_SZ
            with self.assertRaises(OSError):
                startup.set_enabled(True)
            registry.SetValueEx.assert_not_called()
            registry.DeleteValue.assert_not_called()

            registry.QueryValueEx.side_effect = FileNotFoundError
            startup.set_enabled(True)
            key = registry.CreateKeyEx.return_value.__enter__.return_value
            registry.SetValueEx.assert_called_once_with(key, RUN_NAME, 0, registry.REG_SZ, startup.command)

    def startup_repair_fixture(self, name="MandoMeter.exe", *, frozen=True):
        executable = self.folder / name
        executable.touch()
        launcher = self.folder / "run_tray.pyw"
        with (
            patch("tray_settings.sys.frozen", frozen, create=True),
            patch("tray_settings.sys.executable", str(executable)),
        ):
            startup = WindowsStartup(launcher)
        old = Path(r"C:\旧 フォルダー\MANDOMETER.EXE")
        command = subprocess.list2cmdline([str(old)])
        return startup, StartupRepair(command, winreg.REG_SZ, old, executable.resolve())

    def test_startup_registration_classifies_registry_and_command_forms(self):
        startup, candidate = self.startup_repair_fixture()
        python, _ = self.startup_repair_fixture("python.exe", frozen=False)
        renamed, _ = self.startup_repair_fixture("Renamed.exe")
        foreign_commands = (
            python.command, candidate.command + " --extra", str(candidate.old_path),
            subprocess.list2cmdline([str(candidate.new_path).upper()]),
            r'"C:\MandoMeter.exe"', r'C:\folder\..\MandoMeter.exe',
            r'C:\folder\\MandoMeter.exe', r'C:\folder.\MandoMeter.exe',
            r'C:\NUL\MandoMeter.exe', r'C:\%TEMP%\MandoMeter.exe',
            r'\\server\share\MandoMeter.exe', r'\\?\C:\MandoMeter.exe',
            r'C:MandoMeter.exe', r'C:/MandoMeter.exe', r'C:\Other.exe',
            "C:\\" + "a" * 250 + r"\MandoMeter.exe",
        )
        with (
            patch("tray_settings.winreg.OpenKey"),
            patch("tray_settings.winreg.QueryValueEx") as query,
            patch("tray_settings.winreg.SetValueEx") as write,
            patch("tray_settings.missing_local_executable", return_value=True) as missing,
        ):
            query.side_effect = FileNotFoundError
            self.assertEqual(startup.registration_state(), (StartupState.UNREGISTERED, None))
            query.side_effect = PermissionError
            self.assertEqual(startup.registration_state(), (StartupState.READ_ERROR, None))
            query.side_effect = None
            query.return_value = startup.command, winreg.REG_SZ
            self.assertEqual(startup.registration_state(), (StartupState.CURRENT, None))
            self.assertEqual(python.registration_state(), (StartupState.FOREIGN, None))
            query.return_value = candidate.command, winreg.REG_SZ
            self.assertEqual(renamed.registration_state(), (StartupState.FOREIGN, None))
            self.assertEqual(startup.registration_state(), (StartupState.REPAIRABLE, candidate))
            missing.assert_called_once_with(candidate.old_path)
            missing.reset_mock()
            for command in foreign_commands:
                with self.subTest(command=command):
                    query.return_value = command, winreg.REG_SZ
                    self.assertEqual(startup.registration_state(), (StartupState.FOREIGN, None))
            query.return_value = candidate.command, winreg.REG_EXPAND_SZ
            self.assertEqual(startup.registration_state(), (StartupState.FOREIGN, None))
            missing.assert_not_called()
            write.assert_not_called()

    def test_startup_repair_requires_confirmed_absence_on_accessible_fixed_drive(self):
        startup, candidate = self.startup_repair_fixture()
        directory = win32con.FILE_ATTRIBUTE_DIRECTORY
        for drive, failure, reparse, expected in (
            (win32con.DRIVE_FIXED, 2, False, StartupState.REPAIRABLE),
            (win32con.DRIVE_FIXED, None, False, StartupState.FOREIGN),
            (win32con.DRIVE_FIXED, 5, False, StartupState.FOREIGN),
            (win32con.DRIVE_FIXED, 3, False, StartupState.FOREIGN),
            (win32con.DRIVE_FIXED, 2, True, StartupState.FOREIGN),
            (win32con.DRIVE_REMOTE, 2, False, StartupState.FOREIGN),
            (win32con.DRIVE_REMOVABLE, 2, False, StartupState.FOREIGN),
            (win32con.DRIVE_NO_ROOT_DIR, 2, False, StartupState.FOREIGN),
        ):
            with self.subTest(drive=drive, failure=failure, reparse=reparse):
                def attributes(path):
                    if path == str(candidate.old_path):
                        if failure is not None:
                            raise ctypes.WinError(failure)
                        return win32con.FILE_ATTRIBUTE_NORMAL
                    if reparse and path == str(candidate.old_path.parent):
                        return directory | win32con.FILE_ATTRIBUTE_REPARSE_POINT
                    return directory

                with (
                    patch.object(startup, "_read_registration", return_value=(candidate.command, candidate.kind)),
                    patch("tray_settings.win32file.GetDriveType", return_value=drive),
                    patch("tray_settings._file_attributes", side_effect=attributes),
                ):
                    self.assertIs(startup.registration_state()[0], expected)

    def test_startup_repair_real_filesystem_missing_executable(self):
        from tray_settings import missing_local_executable
        with TemporaryDirectory() as temp:
            old = Path(temp).resolve() / "MandoMeter.exe"
            old.touch()
            self.assertFalse(missing_local_executable(old))
            old.unlink()
            self.assertTrue(missing_local_executable(old))

    def test_startup_repair_writes_only_mandometer_and_verifies_registration(self):
        startup, candidate = self.startup_repair_fixture()
        expected = candidate.command, candidate.kind
        with (
            patch("tray_settings.winreg.OpenKey") as open_key,
            patch("tray_settings.winreg.QueryValueEx",
                  side_effect=[expected, expected, (startup.command, winreg.REG_SZ)]) as query,
            patch("tray_settings.winreg.SetValueEx") as write,
            patch("tray_settings.winreg.DeleteValue") as delete,
            patch("tray_settings.missing_local_executable", return_value=True),
        ):
            startup.repair(candidate)
        key = open_key.return_value.__enter__.return_value
        self.assertEqual(query.call_count, 3)
        for call in query.call_args_list:
            self.assertEqual(call.args, (key, RUN_NAME))
        self.assertEqual(open_key.call_args_list[0].args, (
            winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE,
        ))
        write.assert_called_once_with(key, RUN_NAME, 0, winreg.REG_SZ, startup.command)
        delete.assert_not_called()

    def test_startup_repair_aborts_when_registration_or_files_change(self):
        for failure in ("command", "kind", "last_read", "old_file", "current_file", "length"):
            with self.subTest(failure=failure):
                startup, candidate = self.startup_repair_fixture()
                expected = candidate.command, candidate.kind
                readings = [expected, expected]
                if failure == "command":
                    readings[0] = ("other", candidate.kind)
                elif failure == "kind":
                    readings[0] = (candidate.command, winreg.REG_EXPAND_SZ)
                elif failure == "last_read":
                    readings[1] = ("other", candidate.kind)
                elif failure == "current_file":
                    candidate.new_path.unlink()
                elif failure == "length":
                    startup.command = "x" * 261
                with (
                    patch("tray_settings.winreg.OpenKey"),
                    patch("tray_settings.winreg.QueryValueEx", side_effect=readings),
                    patch("tray_settings.winreg.SetValueEx") as write,
                    patch("tray_settings.missing_local_executable", return_value=failure != "old_file"),
                ):
                    with self.assertRaises(OSError):
                        startup.repair(candidate)
                    write.assert_not_called()

    def test_startup_repair_write_or_verification_failure_does_not_retry(self):
        startup, candidate = self.startup_repair_fixture()
        expected = candidate.command, candidate.kind
        for write_error, verification in (
            (PermissionError, expected), (None, expected), (None, PermissionError),
        ):
            with self.subTest(write_error=write_error, verification=verification):
                with (
                    patch("tray_settings.winreg.OpenKey"),
                    patch("tray_settings.winreg.QueryValueEx", side_effect=[expected, expected, verification]),
                    patch("tray_settings.winreg.SetValueEx", side_effect=write_error) as write,
                    patch("tray_settings.missing_local_executable", return_value=True),
                ):
                    with self.assertRaises(OSError):
                        startup.repair(candidate)
                    write.assert_called_once()

    def test_startup_repair_menu_is_visible_only_for_candidates(self):
        _, candidate = self.startup_repair_fixture()
        test_controller = self.controller(None)
        self.assertFalse(test_controller.repair_action.isVisible())
        self.assertFalse(test_controller.startup_action.isEnabled())
        self.assertFalse(test_controller.startup_action.isChecked())
        for state in StartupState:
            with self.subTest(state=state):
                repair = candidate if state is StartupState.REPAIRABLE else None
                startup = Mock(spec=WindowsStartup)
                startup.registration_state.return_value = state, repair
                controller = self.controller(None, startup=startup)
                self.assertEqual(controller.repair_action.isVisible(), repair is not None)
                self.assertEqual(controller.startup_action.isEnabled(), state in (
                    StartupState.CURRENT, StartupState.UNREGISTERED,
                ))
                self.assertEqual(controller.startup_action.isChecked(), state is StartupState.CURRENT)
                startup.repair.assert_not_called()

    def test_startup_repair_confirmation_and_result_in_both_languages(self):
        _, candidate = self.startup_repair_fixture()
        yes, no = QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.No
        for language, menu, question, warning_text, buttons in (
            ("ja", "Windows の自動起動先を修復", "現在のアプリの場所に自動起動先を変更しますか？",
             "Windows の自動起動先を修復できませんでした。", ("はい", "いいえ")),
            ("en", "Repair Windows startup registration",
             "Would you like to update the startup registration to the current location?",
             "Could not repair the Windows startup registration.", ("Yes", "No")),
        ):
            for result, failed in ((no, False), (QMessageBox.StandardButton.NoButton, False),
                                   (yes, False), (yes, True)):
                with self.subTest(language=language, result=result, failed=failed):
                    startup = Mock(spec=WindowsStartup)
                    startup.registration_state.side_effect = [
                        (StartupState.REPAIRABLE, candidate),
                        (StartupState.READ_ERROR if failed else StartupState.CURRENT, None),
                    ]
                    if failed:
                        startup.repair.side_effect = OSError
                    controller = self.controller(None, startup=startup)
                    controller.language_actions[language].trigger()
                    self.assertEqual(controller.repair_action.text(), menu)

                    def respond(dialog):
                        self.assertEqual(dialog.textFormat(), Qt.TextFormat.PlainText)
                        self.assertIn(question, dialog.text())
                        self.assertIn(str(candidate.old_path), dialog.text())
                        self.assertIn(str(candidate.new_path), dialog.text())
                        self.assertEqual(dialog.defaultButton(), dialog.button(no))
                        self.assertEqual(dialog.escapeButton(), dialog.button(no))
                        self.assertEqual((dialog.button(yes).text(), dialog.button(no).text()), buttons)
                        return result

                    with (
                        patch.object(QMessageBox, "exec", new=respond),
                        patch.object(QMessageBox, "warning") as warning,
                    ):
                        controller.repair_action.trigger()
                    if result != yes:
                        startup.repair.assert_not_called()
                        self.assertTrue(controller.repair_action.isVisible())
                    else:
                        startup.repair.assert_called_once_with(candidate)
                        self.assertFalse(controller.repair_action.isVisible())
                    self.assertEqual(controller.startup_action.isChecked(), result == yes and not failed)
                    self.assertEqual(controller.startup_action.isEnabled(), result == yes and not failed)
                    if failed:
                        warning.assert_called_once_with(controller.window, "MandoMeter", warning_text)
                    else:
                        warning.assert_not_called()

    def test_first_launch_uses_windows_display_language(self):
        for language in ("ja", "en"):
            with self.subTest(language=language), patch(
                "tray_settings.windows_display_language", return_value=language
            ) as detect:
                settings = TraySettings(self.folder / f"{language}.ini")
                session = self.folder / f"{language}.dpapi"
                self.assertEqual(settings.language(session), language)
                detect.assert_called_once()

    def test_legacy_settings_and_credentials_keep_japanese(self):
        for marker in ("settings", "credentials", "lock"):
            with self.subTest(marker=marker), patch("tray_settings.windows_display_language") as detect:
                path = self.folder / f"{marker}.ini"
                session = self.folder / f"{marker}.dpapi"
                settings = TraySettings(path)
                if marker == "settings":
                    settings.set_auto_refresh(False)
                elif marker == "credentials":
                    session.touch()
                else:
                    session.with_suffix(".lock").touch()
                self.assertEqual(settings.language(session), "ja")
                if marker == "settings":
                    self.assertFalse(settings.auto_refresh())
                detect.assert_not_called()

    def test_language_preference_survives_a_restart(self):
        path = self.folder / "preferences.ini"
        session = self.folder / "session.dpapi"
        with patch("tray_settings.windows_display_language", return_value="en"):
            self.assertEqual(TraySettings(path).language(session), "en")
        session.with_suffix(".lock").touch()
        with patch("tray_settings.windows_display_language", return_value="ja") as detect:
            self.assertEqual(TraySettings(path).language(session), "en")
            TraySettings(path).set_language("ja")
            self.assertEqual(TraySettings(path).language(session), "ja")
            detect.assert_not_called()

    def test_auto_refresh_parses_only_supported_values_without_rewriting_invalid_data(self):
        cases = (
            (True, True), (False, False), (1, True), (0, False),
            ("true", True), ("1", True), (" TRUE ", True),
            ("false", False), ("0", False), (" False ", False),
            ("", False), ("  ", False), ("yes", False), ("2", False),
            (2, False), (-1, False), ([], False), ({"enabled": True}, False),
        )
        missing = TraySettings(self.folder / "missing.ini")
        self.assertTrue(missing.auto_refresh())

        for index, (value, expected) in enumerate(cases):
            with self.subTest(value=value):
                path = self.folder / f"refresh-{index}.ini"
                writer = QSettings(str(path), QSettings.Format.IniFormat)
                writer.setValue("auto_refresh", value)
                writer.sync()
                self.assertEqual(TraySettings(path).auto_refresh(), expected)

        invalid_path = self.folder / "invalid-refresh.ini"
        writer = QSettings(str(invalid_path), QSettings.Format.IniFormat)
        writer.setValue("auto_refresh", "perhaps")
        writer.sync()
        self.assertFalse(TraySettings(invalid_path).auto_refresh())
        reader = QSettings(str(invalid_path), QSettings.Format.IniFormat)
        reader.sync()
        self.assertEqual(reader.value("auto_refresh"), "perhaps")

    def test_auto_refresh_read_error_is_off(self):
        fake_settings, _ = self.memory_settings_factory(read_error=True)
        with patch("tray_settings.QSettings", fake_settings):
            self.assertFalse(TraySettings(self.folder / "unreadable.ini").auto_refresh())

    def test_setting_save_failure_rolls_back_only_the_target_and_allows_retry(self):
        for key, old_value, new_value in (
            ("auto_refresh", True, False),
            ("auto_refresh", False, True),
            ("language", "ja", "en"),
            ("language", None, "en"),
        ):
            with self.subTest(key=key, old_value=old_value):
                initial = {"unrelated": "keep"}
                if old_value is not None:
                    initial[key] = old_value
                fake_settings, state = self.memory_settings_factory(initial, failed_writes=1)
                settings = TraySettings(self.folder / f"rollback-{key}-{old_value}.ini")
                with patch("tray_settings.QSettings", fake_settings):
                    with self.assertRaises(OSError):
                        if key == "auto_refresh":
                            settings.set_auto_refresh(new_value)
                        else:
                            settings.set_language(new_value)
                    self.assertEqual(state["values"].get(key), old_value)
                    self.assertEqual(key in state["values"], old_value is not None)
                    self.assertEqual("unrelated" in state["values"], True)
                    self.assertEqual(state["values"].get("unrelated"), "keep")

                    if key == "auto_refresh":
                        settings.set_auto_refresh(new_value)
                        self.assertEqual(state["values"][key], new_value)
                    else:
                        settings.set_language(new_value)
                        self.assertEqual(state["values"][key], new_value)

    def test_setting_read_error_prevents_any_write(self):
        fake_settings, state = self.memory_settings_factory({"other": "untouched"}, read_error=True)
        settings = TraySettings(self.folder / "read-error.ini")
        with patch("tray_settings.QSettings", fake_settings):
            with self.assertRaises(OSError):
                settings.set_auto_refresh(False)
        self.assertEqual(state["values"], {"other": "untouched"})

    def test_failed_auto_refresh_save_keeps_menu_value_and_timer_state(self):
        for current, timer_active in ((True, True), (False, False)):
            with self.subTest(current=current):
                controller = self.controller(None)
                controller.auto_refresh = current
                controller.auto_action.setChecked(current)
                if timer_active:
                    controller.timer.start()
                else:
                    controller.timer.stop()
                with patch.object(controller.settings, "set_auto_refresh", side_effect=OSError), \
                     patch("mando_tray.QMessageBox.warning") as warning:
                    controller.auto_action.trigger()
                self.assertEqual(controller.auto_refresh, current)
                self.assertEqual(controller.auto_action.isChecked(), current)
                self.assertEqual(controller.timer.isActive(), timer_active)
                warning.assert_called_once()

    def test_same_controller_can_save_after_settings_store_recovers(self):
        controller = self.controller(None)
        fake_settings, state = self.memory_settings_factory(
            {"language": "ja", "auto_refresh": True}, failed_writes=1,
        )
        controller.auto_refresh = True
        controller.auto_action.setChecked(True)
        controller.timer.start()
        with patch("tray_settings.QSettings", fake_settings):
            with patch("mando_tray.QMessageBox.warning") as warning:
                controller.auto_action.trigger()
                self.assertTrue(controller.auto_refresh)
                self.assertTrue(controller.auto_action.isChecked())
                self.assertTrue(controller.timer.isActive())
                warning.assert_called_once()

            controller.auto_action.trigger()
            self.assertFalse(controller.auto_refresh)
            self.assertFalse(controller.auto_action.isChecked())
            self.assertFalse(controller.timer.isActive())
        self.assertFalse(state["values"]["auto_refresh"])

    def test_failed_language_save_keeps_display_and_menu_selection_in_both_languages(self):
        for original, requested, expected_warning in (
            ("ja", "en", "言語設定を保存できませんでした。"),
            ("en", "ja", "Could not save the language setting."),
        ):
            with self.subTest(language=original):
                controller = self.controller(None)
                if original == "en":
                    controller.set_language("en")
                with patch.object(controller.settings, "set_language", side_effect=OSError), \
                     patch("mando_tray.QMessageBox.warning") as warning:
                    controller.language_actions[requested].trigger()
                self.assertEqual(controller.language, original)
                self.assertTrue(controller.language_actions[original].isChecked())
                self.assertFalse(controller.language_actions[requested].isChecked())
                warning.assert_called_once_with(
                    controller.window, "MandoMeter", expected_warning,
                )

    def test_initial_language_save_failure_warns_once_and_main_continues(self):
        for language, expected_warning in (
            ("ja", "言語設定を保存できませんでした。"),
            ("en", "Could not save the language setting."),
        ):
            with self.subTest(language=language):
                fake_settings, _ = self.memory_settings_factory(failed_writes=1)
                app = Mock()
                app.exec.return_value = 0
                controller = Mock()
                controller.language = language
                controller.window = object()

                def make_controller(_app, path, settings, _startup):
                    controller.language = settings.language(path)
                    return controller

                with (
                    patch("mando_tray.sys.argv", ["run_tray.pyw"]),
                    patch("mando_tray.windows_display_language", return_value=language),
                    patch("tray_settings.windows_display_language", return_value=language),
                    patch("mando_tray.QApplication", return_value=app),
                    patch("mando_tray.session_path", return_value=self.folder / f"{language}.dpapi"),
                    patch("mando_tray.acquire_tray_lock", return_value=object()),
                    patch("mando_tray.release_tray_lock"),
                    patch("mando_tray.QSystemTrayIcon.isSystemTrayAvailable", return_value=True),
                    patch("mando_tray.WindowsStartup", return_value=None),
                    patch("mando_tray.TrayController", side_effect=make_controller) as make,
                    patch("tray_settings.QSettings", fake_settings),
                    patch("mando_tray.QMessageBox.warning") as warning,
                ):
                    self.assertEqual(main(), 0)
                make.assert_called_once()
                controller.start.assert_called_once()
                warning.assert_called_once_with(
                    None, "MandoMeter", expected_warning,
                )

    def test_successful_setting_saves_are_read_by_new_instances(self):
        path = self.folder / "persisted.ini"
        settings = TraySettings(path)
        settings.set_auto_refresh(False)
        settings.set_language("en")
        reloaded = TraySettings(path)
        self.assertFalse(reloaded.auto_refresh())
        self.assertEqual(reloaded.language(self.folder / "missing.dpapi"), "en")

    def test_switch_from_japanese_to_english_at_runtime(self):
        controller = self.controller(None)
        controller.show_usage()
        controller.language_actions["en"].trigger()
        self.assertTrue(controller.window.isVisible())
        self.assertEqual(controller.window.remaining_caption.text(), "Remaining quota")
        self.assertEqual(controller.window.refresh.text(), "Refresh")
        self.assertEqual(controller.show_action.text(), "Show usage")
        self.assertEqual(controller.exit_action.text(), "Exit")
        self.assertIn("No data", controller.tray.toolTip())
        self.assertTrue(controller.language_actions["en"].isChecked())
        self.assertFalse(controller.language_actions["ja"].isChecked())

    def test_switch_from_english_to_japanese_at_runtime(self):
        controller = self.controller(None)
        controller.language_actions["en"].trigger()
        controller.language_actions["ja"].trigger()
        self.assertEqual(controller.refresh_action.text(), "今すぐ更新")
        self.assertEqual(controller.window.used_caption.text(), "使用率")
        self.assertEqual(controller.window.status.text(), "未取得")
        self.assertTrue(controller.language_actions["ja"].isChecked())
        self.assertFalse(controller.language_actions["en"].isChecked())

    def test_language_changes_keep_quota_time_and_error_details(self):
        controller = self.controller(None)
        updated = datetime(2026, 7, 17, 9, 5)
        controller.state = DisplayState(Decimal("21"), updated, "取得済み")
        controller.render()
        previous_icon = controller.tray.icon().pixmap(16, 16).toImage()
        controller.language_actions["en"].trigger()
        self.assertEqual(controller.window.remaining.text(), "21%")
        self.assertEqual(controller.window.used.text(), "79%")
        self.assertIn("Last updated", controller.window.timestamp.text())
        self.assertIn("09:05", controller.window.timestamp.text())
        self.assertIn("Remaining quota: 21%", controller.tray.toolTip())
        self.assertEqual(controller.window.bar.value(), 79)
        self.assertEqual(controller.tray.icon().pixmap(16, 16).toImage(), previous_icon)
        self.assertEqual(controller.state.last_success, updated)
        controller.state = DisplayState(
            last_success=updated, status="通信タイムアウト",
            error=CommunicationTimeout(message("通信タイムアウト: {kind} ({stage})。",
                                               kind="ReadTimeout", stage=message("取得"))),
        )
        controller.render()
        self.assertIn("ReadTimeout (retrieval)", controller.window.detail.text())
        controller.language_actions["ja"].trigger()
        self.assertIn("ReadTimeout (取得)", controller.window.detail.text())
        self.assertIn("最終成功", controller.window.timestamp.text())

    def test_translation_keys_and_placeholders(self):
        en = TRANSLATIONS["en"]
        root = Path(__file__).resolve().parent
        sources = [ast.parse((root / name).read_text(encoding="utf-8"))
                   for name in ("mando_tray.py", "mando_meter.py", "oauth_session.py")]
        for module in sources:
            for node in ast.walk(module):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    name = node.func.id
                    if name in ("translate", "tr", "message", "CheckFailed", "CredentialError",
                                "ConnectionFailed", "NetworkInterrupted", "ReauthorizationRequired"):
                        index = int(name == "translate")
                        if len(node.args) > index:
                            source = node.args[index]
                            if isinstance(source, ast.Constant) and isinstance(source.value, str):
                                self.assertIn(source.value, en)
        for node in ast.walk(sources[0]):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if re.search(r"[ぁ-んァ-ン一-龥]", node.value) and node.value != "言語 / Language":
                    self.assertIn(node.value, en)
        for source, target in en.items():
            keys = lambda value: {key for _, key, _, _ in Formatter().parse(value) if key}
            self.assertEqual(keys(source), keys(target), source)
        with self.assertRaises(KeyError):
            translate("en", "missing translation")

if __name__ == "__main__":
    unittest.main()
