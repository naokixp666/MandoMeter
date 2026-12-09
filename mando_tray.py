import argparse
import asyncio
import errno
import msvcrt
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import logging
from pathlib import Path
import sys
from threading import Lock

import pywintypes
import win32api
import win32con
from win32com.shell import shell
from PySide6.QtCore import QEvent, QObject, QPoint, QRect, QSize, Qt, QThread, QTimer, Slot
from PySide6.QtGui import QActionGroup, QColor, QCursor, QFont, QFontMetrics, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication, QDialog, QHBoxLayout, QLabel, QMenu, QMessageBox, QProgressBar,
    QPushButton, QSystemTrayIcon, QVBoxLayout,
)

from mando_meter import (
    CheckFailed, CommunicationTimeout, ConnectionFailed, NetworkInterrupted,
    ReauthorizationRequired, RefreshFailed, check_usage,
)
from oauth_session import CredentialError, session_path
from tray_settings import StartupState, TraySettings, WindowsStartup, windows_display_language
from translations import LANGUAGES, error_detail, translate


APP_USER_MODEL_ID = "MandoMeter.DesktopCommander.Usage"
APP_ICON_PATH = Path(__file__).resolve().parent / "assets" / "MandoMeter.ico"
REFRESH_INTERVAL_MS = 5 * 60 * 1000


def acquire_tray_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.open("a+b")
    try:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            if error.errno == errno.EACCES:
                lock.close()
                return None
            raise
    except BaseException:
        lock.close()
        raise
    return lock


def release_tray_lock(lock):
    try:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
    finally:
        lock.close()
TRAY_DISMISS_DELAY_MS = 120
GRAY = "#515967"
RED = "#b72d49"
YELLOW = "#f1cc63"
GREEN = "#74d8a4"
WHITE = "#ffffff"
INK = "#13212b"


def quota_colors(remaining: int | None) -> tuple[str, str]:
    if remaining is None:
        return GRAY, WHITE
    if remaining < 20:
        return RED, WHITE
    if remaining < 50:
        return YELLOW, INK
    return GREEN, INK


def quota_icon(remaining: int | None) -> QIcon:
    background, foreground = quota_colors(remaining)
    text = "–" if remaining is None else str(remaining)
    return badge_icon(text, background, foreground)


def badge_icon(text: str, background: str, foreground: str) -> QIcon:
    icon = QIcon()
    for size in (16, 20, 24, 32, 48, 64):
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(background))
        painter.drawRoundedRect(0, 0, size, size, size / 5, size / 5)

        font = QFont("Segoe UI")
        font.setWeight(QFont.Weight.Bold)
        pixels = round(size * 0.81)
        font.setPixelSize(pixels)
        while QFontMetrics(font).horizontalAdvance(text) > size - 2:
            pixels -= 1
            font.setPixelSize(pixels)
        painter.setFont(font)
        painter.setPen(QColor(foreground))
        painter.drawText(QRect(0, 0, size, size), Qt.AlignmentFlag.AlignCenter, text)
        painter.end()
        icon.addPixmap(pixmap)
    return icon


def usage_bar_style(used: int) -> str:
    stops = []
    for position in (0, 0.25, 0.5, 0.75, 1):
        # CodexMeter interpolates hue from green at 0% to red at 85%.
        hue = (1 - min(used * position, 85) / 85) / 3
        color = QColor.fromHsvF(hue, 0.68, 0.92).name()
        stops.append(f"stop: {position:g} {color}")
    return (
        "QProgressBar { background: #404b5e; border: 0; border-radius: 4px; }"
        "QProgressBar::chunk { border-radius: 4px; "
        f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, {', '.join(stops)}); }}"
    )


def primary_mouse_down() -> bool:
    swapped = win32api.GetSystemMetrics(win32con.SM_SWAPBUTTON)
    button = win32con.VK_RBUTTON if swapped else win32con.VK_LBUTTON
    return bool(win32api.GetAsyncKeyState(button) & 0x8000)


def popup_position(anchor: QRect, area: QRect, size: QSize) -> QPoint:
    gap = 8
    right = area.x() + area.width() - size.width()
    bottom = area.y() + area.height() - size.height()
    x, y = right - gap, bottom - gap
    if anchor.isValid():
        x = anchor.center().x() - size.width() // 2
        above = anchor.y() - size.height() - gap
        below = anchor.y() + anchor.height() + gap
        y = above if above >= area.y() else below
    return QPoint(max(area.x(), min(x, right)), max(area.y(), min(y, bottom)))


@dataclass
class DisplayState:
    remaining: Decimal | None = None
    last_success: datetime | None = None
    status: str = "未取得"
    detail: str = ""
    auth_required: bool = False
    error: Exception | None = None

    @property
    def remaining_display(self) -> int | None:
        # Floor a fractional remainder so the icon and its warning thresholds agree.
        return None if self.remaining is None else int(self.remaining)

    @property
    def used_display(self) -> int | None:
        if self.remaining is None:
            return None
        used = 100 - self.remaining
        whole = int(used)
        return whole + int(used != whole)

    def tooltip(self, language="ja") -> str:
        lines = ["MandoMeter"]
        if self.remaining is not None:
            for caption, value in (("残り利用枠", self.remaining_display), ("使用率", self.used_display)):
                percent = translate(language, "{value}％", value=value)
                lines.append(translate(language, "{label}：{value}",
                                       label=translate(language, caption), value=percent))
        if self.status != "取得済み":
            lines.append(translate(language, self.status))
        event = "最終更新" if self.status == "取得済み" else "最終成功"
        if self.last_success is not None:
            fmt = "%H:%M" if self.last_success.date() == datetime.now().date() else "%m/%d %H:%M"
            stamp = self.last_success.strftime(fmt)
        else:
            stamp = translate(language, "なし")
        lines.append(translate(language, "{label}：{value}", label=translate(language, event), value=stamp))
        return "\n".join(lines)


class RefreshThread(QThread):
    def __init__(self, path: Path, allow_browser: bool, *, language="ja", fetch=check_usage, parent=None):
        super().__init__(parent)
        self.path = path
        self.allow_browser = allow_browser
        self.fetch = fetch
        self.language = language
        self.result: Decimal | None = None
        self.error: Exception | None = None
        self._lock = Lock()
        self._cancelled = False
        self._loop: asyncio.AbstractEventLoop | None = None
        self._task: asyncio.Task | None = None

    async def _refresh(self):
        with self._lock:
            if self._cancelled:
                return
            self._loop = asyncio.get_running_loop()
            self._task = asyncio.current_task()
        try:
            if self.fetch is check_usage:
                self.result = await check_usage(
                    self.path, allow_browser=self.allow_browser, browser_language=self.language,
                )
            else:
                self.result = await self.fetch(self.path, allow_browser=self.allow_browser)
        finally:
            with self._lock:
                self._task = None
                self._loop = None

    def run(self):
        try:
            asyncio.run(self._refresh())
        except asyncio.CancelledError:
            pass
        except Exception as error:
            self.error = error

    def cancel(self):
        with self._lock:
            if self._cancelled:
                return
            self._cancelled = True
            if self._loop is not None:
                self._loop.call_soon_threadsafe(self._task.cancel)


PANEL_STYLE = """
QDialog { background: #171d27; color: #f5f7fa; }
QLabel { color: #f5f7fa; }
QLabel#title { font-size: 19px; font-weight: 700; }
QLabel#caption, QLabel#timestamp, QLabel#detail { color: #c4cbd7; }
QLabel#status { font-weight: 700; }
QLabel#value { font-size: 32px; font-weight: 700; }
QLabel#used { font-size: 24px; font-weight: 700; }
QPushButton {
    background: #2e3c51; color: #ffffff; padding: 6px 12px;
    border: 1px solid #4c5b70; border-radius: 5px;
}
QPushButton:hover { background: #3c4c65; }
QPushButton:focus { border-color: #b2ccff; }
QPushButton:disabled { background: #202835; color: #aab4c1; }
"""


class UsageWindow(QDialog):
    WIDTH = 354

    def __init__(self):
        super().__init__(
            None,
            Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint,
        )
        self.setWindowTitle("MandoMeter")
        self.setFixedWidth(self.WIDTH)
        self.setStyleSheet(PANEL_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)
        layout.addWidget(self.label("Desktop Commander", "title"))

        numbers = QHBoxLayout()
        self.remaining_caption, self.remaining = self.add_metric(numbers, "value")
        self.used_caption, self.used = self.add_metric(numbers, "used")
        layout.addLayout(numbers)
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(9)
        layout.addWidget(self.bar)

        self.timestamp = self.label("", "timestamp")
        layout.addWidget(self.timestamp)
        self.status = self.label("", "status")
        layout.addWidget(self.status)
        self.detail = self.label("", "detail")
        self.detail.setWordWrap(True)
        layout.addWidget(self.detail)

        buttons = QHBoxLayout()
        self.refresh = QPushButton()
        self.authenticate = QPushButton()
        buttons.addWidget(self.refresh)
        buttons.addWidget(self.authenticate)
        buttons.addStretch()
        layout.addLayout(buttons)

    def reject(self):
        self.hide()

    @staticmethod
    def label(text: str, name: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName(name)
        return label

    def add_metric(self, row: QHBoxLayout, name: str) -> tuple[QLabel, QLabel]:
        column = QVBoxLayout()
        column.setSpacing(1)
        caption = self.label("", "caption")
        column.addWidget(caption)
        value = self.label("—", name)
        column.addWidget(value)
        column.addStretch()
        row.addLayout(column, 1)
        return caption, value

    def render(self, state: DisplayState, busy: bool, language="ja"):
        for caption, number, source, value in (
            (self.remaining_caption, self.remaining, "残り利用枠", state.remaining_display),
            (self.used_caption, self.used, "使用率", state.used_display),
        ):
            label = translate(language, source)
            caption.setText(label)
            number.setAccessibleName(label)
            number.setText("—" if value is None else translate(language, "{value}％", value=value))
        self.bar.setAccessibleName(translate(language, "使用量"))
        self.refresh.setText(translate(language, "更新"))
        self.authenticate.setText(translate(language, "ブラウザーで認証"))
        remaining = state.remaining_display
        self.bar.setStyleSheet(usage_bar_style(state.used_display or 0))
        if remaining is None:
            self.bar.reset()
        else:
            self.bar.setValue(state.used_display)
        time_label = "最終更新" if state.status == "取得済み" else "最終成功"
        stamp = "—" if state.last_success is None else state.last_success.strftime("%Y/%m/%d %H:%M")
        self.timestamp.setText(f"{translate(language, time_label)}  {stamp}")
        self.status.setText(translate(language, state.status))
        if state.error is not None:
            detail = failure_status(state.error, language)[1]
        else:
            detail = translate(language, state.detail) if state.detail else ""
        self.detail.setText(detail)
        self.detail.setVisible(bool(detail))
        self.refresh.setEnabled(not busy)
        self.authenticate.setVisible(state.auth_required)
        self.authenticate.setEnabled(not busy)


def failure_status(error: Exception | None, language="ja") -> tuple[str, str]:
    for kind, title in (
        (ReauthorizationRequired, "認証が必要"),
        (RefreshFailed, "認証更新失敗"),
        (NetworkInterrupted, "ネットワーク切断"),
        (ConnectionFailed, "サーバー接続失敗"),
        (CommunicationTimeout, "通信タイムアウト"),
        (CredentialError, "認証情報エラー"),
    ):
        if isinstance(error, kind):
            return translate(language, title), error_detail(language, error)
    if isinstance(error, CheckFailed):
        title = "認証失敗" if str(error).startswith("認証失敗") else "利用枠取得失敗"
        return translate(language, title), error_detail(language, error)
    return translate(language, "利用枠取得失敗"), translate(
        language, "処理を完了できませんでした（{kind}）。", kind=type(error).__name__,
    )


class TrayController(QObject):
    def __init__(self, app, path, settings, startup, *, fetch=check_usage):
        super().__init__(app)
        self.app = app
        self.path = path
        self.settings = settings
        self.startup = startup
        self.fetch = fetch
        self.worker: RefreshThread | None = None
        self.closing = False
        self.state = DisplayState()
        self.language = settings.language(path)
        self.auto_refresh = settings.auto_refresh()
        self.startup_unavailable = False
        self.startup_repair = None

        self.window = UsageWindow()
        self.window.setWindowIcon(app.windowIcon())
        self.dismiss_timer = QTimer(self)
        self.dismiss_timer.setSingleShot(True)
        self.dismiss_timer.setInterval(TRAY_DISMISS_DELAY_MS)
        self.dismiss_timer.timeout.connect(self.dismiss_after_tray_press)
        self.tray_press_held = False
        self.window.refresh.clicked.connect(self.start_refresh)
        self.window.authenticate.clicked.connect(self.start_auth)
        self.tray = QSystemTrayIcon(self)
        self.tray.activated.connect(self.activate)
        self.window.installEventFilter(self)

        self.menu = QMenu()
        self.show_action = self.menu.addAction("", self.show_usage_from_menu)
        self.refresh_action = self.menu.addAction("", self.start_refresh)
        self.auto_action = self.menu.addAction("")
        self.auto_action.setCheckable(True)
        self.auto_action.setChecked(self.auto_refresh)
        self.auto_action.triggered.connect(self.set_auto_refresh)
        self.startup_action = self.menu.addAction("")
        self.startup_action.setCheckable(True)
        self.startup_action.triggered.connect(self.set_startup)
        self.repair_action = self.menu.addAction("", self.repair_startup)
        self.update_startup_menu()
        language_menu = self.menu.addMenu("言語 / Language")
        self.language_group = QActionGroup(self)
        self.language_actions = {}
        for code, label in LANGUAGES.items():
            action = language_menu.addAction(label)
            action.setCheckable(True)
            self.language_group.addAction(action)
            self.language_actions[code] = action
            action.triggered.connect(lambda checked, code=code: self.set_language(code) if checked else None)
        self.menu.addSeparator()
        self.exit_action = self.menu.addAction("", self.request_exit)
        self.translate_menu()
        self.tray.setContextMenu(self.menu)

        self.timer = QTimer(self)
        self.timer.setInterval(REFRESH_INTERVAL_MS)
        self.timer.timeout.connect(self.start_refresh)
        app.aboutToQuit.connect(self.stop_worker)
        self.render()

    def translate_menu(self):
        self.show_action.setText(translate(self.language, "利用状況を表示"))
        self.refresh_action.setText(translate(self.language, "今すぐ更新"))
        self.auto_action.setText(translate(self.language, "自動更新"))
        self.translate_startup_menu()
        self.exit_action.setText(translate(self.language, "終了"))
        self.language_actions[self.language].setChecked(True)

    def set_language(self, language):
        if language == self.language:
            return
        try:
            self.settings.set_language(language)
        except OSError:
            self.language_actions[self.language].setChecked(True)
            QMessageBox.warning(self.window, "MandoMeter", translate(self.language, "言語設定を保存できませんでした。"))
            return
        self.language = language
        self.translate_menu()
        self.render()

    def start(self):
        self.tray.show()
        if self.auto_refresh:
            self.timer.start()
        QTimer.singleShot(0, self.start_refresh)

    def render(self):
        icon = quota_icon(self.state.remaining_display)
        self.tray.setIcon(icon)
        self.tray.setToolTip(self.state.tooltip(self.language))
        self.window.render(self.state, self.worker is not None or self.closing, self.language)
        if self.window.isVisible():
            self.position_usage()
        self.refresh_action.setEnabled(self.worker is None and not self.closing)

    @Slot()
    def start_refresh(self):
        self._start_refresh(allow_browser=False)

    @Slot()
    def start_auth(self):
        self._start_refresh(allow_browser=True)

    def _start_refresh(self, *, allow_browser):
        if self.worker is not None or self.closing:
            return
        self.worker = RefreshThread(
            self.path, allow_browser, language=self.language, fetch=self.fetch, parent=self,
        )
        self.worker.finished.connect(self.finish_refresh, Qt.ConnectionType.QueuedConnection)
        self.state.status = "認証中" if allow_browser else "更新中"
        self.state.detail = "ブラウザーでログイン・認可を完了してください。" if allow_browser else ""
        self.state.error = None
        self.render()
        self.worker.start()

    @Slot()
    def finish_refresh(self):
        worker = self.worker
        if worker is None:
            return
        worker.wait()
        self.worker = None
        result, error = worker.result, worker.error
        worker.deleteLater()

        if self.closing:
            self.app.quit()
            return
        if result is not None:
            self.state = DisplayState(result, datetime.now(), "取得済み")
        else:
            status, _ = failure_status(error)
            self.state = DisplayState(
                last_success=self.state.last_success,
                status=status, error=error,
                auth_required=isinstance(error, ReauthorizationRequired)
                or status == "認証失敗",
            )
        self.render()

    def set_auto_refresh(self, enabled):
        try:
            self.settings.set_auto_refresh(enabled)
        except OSError:
            self.auto_action.setChecked(self.auto_refresh)
            QMessageBox.warning(self.window, "MandoMeter", translate(self.language, "自動更新の設定を保存できませんでした。"))
            return
        self.auto_refresh = enabled
        if enabled and not self.closing:
            self.timer.start()
        else:
            self.timer.stop()

    def update_startup_menu(self):
        state, self.startup_repair = (
            self.startup.registration_state() if self.startup is not None else (None, None)
        )
        enabled = state in (StartupState.UNREGISTERED, StartupState.CURRENT)
        self.startup_unavailable = self.startup is not None and not enabled
        self.startup_action.setEnabled(enabled)
        self.startup_action.setChecked(state is StartupState.CURRENT)
        self.repair_action.setVisible(self.startup_repair is not None)
        self.translate_startup_menu()

    def translate_startup_menu(self):
        startup = "Windows 起動時に自動起動（設定を確認できません）" if self.startup_unavailable else "Windows 起動時に自動起動"
        self.startup_action.setText(translate(self.language, startup))
        self.repair_action.setText(translate(self.language, "Windows の自動起動先を修復"))

    def set_startup(self, enabled):
        try:
            self.startup.set_enabled(enabled)
        except OSError:
            self.update_startup_menu()
            QMessageBox.warning(self.window, "MandoMeter", translate(self.language, "Windows の自動起動設定を変更できませんでした。"))

    def repair_startup(self):
        candidate = self.startup_repair
        if candidate is None:
            return
        dialog = QMessageBox(self.window)
        dialog.setWindowTitle("MandoMeter")
        dialog.setIcon(QMessageBox.Icon.Question)
        dialog.setTextFormat(Qt.TextFormat.PlainText)
        question = translate(
            self.language,
            "MandoMeter の自動起動先が現在の場所と異なっています。\n\n現在のアプリの場所に自動起動先を変更しますか？",
        )
        locations = translate(
            self.language, "旧登録先：{old}\n変更後：{new}",
            old=str(candidate.old_path), new=str(candidate.new_path),
        )
        dialog.setText(f"{question}\n\n{locations}")
        yes, no = QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.No
        dialog.setStandardButtons(yes | no)
        dialog.button(yes).setText(translate(self.language, "はい"))
        dialog.button(no).setText(translate(self.language, "いいえ"))
        dialog.setDefaultButton(no)
        dialog.setEscapeButton(no)
        if dialog.exec() != yes:
            return
        try:
            self.startup.repair(candidate)
        except OSError:
            self.update_startup_menu()
            QMessageBox.warning(
                self.window, "MandoMeter",
                translate(self.language, "Windows の自動起動先を修復できませんでした。"),
            )
        else:
            self.update_startup_menu()

    def eventFilter(self, watched, event):
        if watched is self.window:
            if event.type() == QEvent.Type.WindowDeactivate and self.window.isVisible():
                if self.tray.geometry().contains(QCursor.pos()):
                    # Windows can deactivate the panel before delivering the tray click.
                    self.tray_press_held = primary_mouse_down()
                    self.dismiss_timer.start()
                else:
                    self.window.hide()
            elif event.type() in (QEvent.Type.WindowActivate, QEvent.Type.Hide):
                self.dismiss_timer.stop()
        return super().eventFilter(watched, event)

    @Slot()
    def dismiss_after_tray_press(self):
        if self.tray.geometry().contains(QCursor.pos()):
            held = primary_mouse_down()
            if held or self.tray_press_held:
                # Give the shell time to deliver the activation after mouse-up.
                self.tray_press_held = held
                self.dismiss_timer.start()
                return
        if not self.window.isActiveWindow():
            self.window.hide()

    def activate(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick):
            self.dismiss_timer.stop()
            if self.window.isVisible():
                self.window.hide()
            else:
                self.show_usage()
        elif reason == QSystemTrayIcon.ActivationReason.Context:
            self.window.hide()

    def show_usage_from_menu(self):
        # Let the native menu finish dismissing before focusing the panel.
        QTimer.singleShot(0, self, self.show_usage)

    def position_usage(self):
        anchor = self.tray.geometry()
        if anchor.isValid():
            screen = QApplication.screenAt(anchor.center())
        elif self.window.isVisible():
            screen = self.window.screen()
        else:
            screen = QApplication.screenAt(QCursor.pos())
        area = (screen or self.app.primaryScreen()).availableGeometry()
        width = min(UsageWindow.WIDTH, area.width())
        if self.window.width() != width:
            self.window.setFixedWidth(width)
        self.window.setMaximumHeight(area.height())
        self.window.adjustSize()
        self.window.move(popup_position(anchor, area, self.window.size()))

    def show_usage(self):
        if self.closing or self.app.activeModalWidget() is not None:
            return
        self.position_usage()
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()

    def request_exit(self):
        if self.closing:
            return
        self.closing = True
        self.timer.stop()
        self.tray.hide()
        self.window.hide()
        if self.worker is None:
            self.app.quit()
        else:
            self.worker.cancel()

    def stop_worker(self):
        self.timer.stop()
        if self.worker is not None:
            self.worker.cancel()
            self.worker.wait()


def main():
    language = windows_display_language()
    parser = argparse.ArgumentParser(description=translate(language, "Desktop Commander のタスクトレイメーターを起動します。"))
    parser.add_argument("--test-session", action="store_true", help=translate(language, "検証用の独立した認証・設定領域を使います。"))
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)

    # Set the identity before Qt creates any Windows shell UI.
    try:
        shell.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except (pywintypes.com_error, pywintypes.error):
        if sys.stderr is not None:
            print(translate(language, "Windows のアプリ識別情報を設定できませんでした。"), file=sys.stderr)

    app = QApplication([sys.argv[0]])
    app.setApplicationName("MandoMeter")
    app.setWindowIcon(QIcon(str(APP_ICON_PATH)))
    app.setQuitOnLastWindowClosed(False)
    try:
        path = session_path(args.test_session)
    except CredentialError as error:
        QMessageBox.warning(None, "MandoMeter", error_detail(language, error))
        return 1
    lock_name = "tray-instance-test.lock" if args.test_session else "tray-instance.lock"
    try:
        instance_lock = acquire_tray_lock(path.with_name(lock_name))
    except OSError:
        QMessageBox.warning(
            None, "MandoMeter",
            translate(language, "MandoMeter の起動ロックを取得できませんでした。"),
        )
        return 1
    if instance_lock is None:
        return 0
    try:
        settings_name = "tray-settings-test.ini" if args.test_session else "tray-settings.ini"
        settings = TraySettings(path.with_name(settings_name))
        startup_language = settings.language(path)
        if settings.initial_language_save_failed:
            QMessageBox.warning(
                None, "MandoMeter",
                translate(startup_language, "言語設定を保存できませんでした。"),
            )
        if not QSystemTrayIcon.isSystemTrayAvailable():
            QMessageBox.warning(None, "MandoMeter", translate(startup_language, "Windows のタスクトレイを利用できません。"))
            return 1
        startup = None if args.test_session else WindowsStartup(Path(__file__).with_name("run_tray.pyw"))
        controller = TrayController(app, path, settings, startup)
        controller.start()
        return app.exec()
    finally:
        release_tray_lock(instance_lock)
