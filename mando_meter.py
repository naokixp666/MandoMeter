import argparse
import asyncio
from contextlib import contextmanager
import ctypes
from decimal import Decimal, InvalidOperation
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
import os
import secrets
import sys
from threading import Thread
import time
from urllib.parse import parse_qs, urlsplit

import httpx2
from mcp import Client
from mcp.client.auth import AuthorizationCodeResult, OAuthClientProvider, OAuthFlowError
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.auth import OAuthClientMetadata
from mcp.shared.exceptions import MCPError
from mcp.types import TextContent
from pydantic import AnyUrl

from translations import message, translate

from oauth_session import (
    CredentialError, PersistentOAuthClient, WindowsTokenStorage, session_lock, session_path,
)

HOST = "mcp.desktopcommander.app"
ENDPOINT = f"https://{HOST}/mcp"
USER_AGENT = "MandoMeter/0.1"
LOGIN_TIMEOUT = 180
ACCEPT_ENCODING = "gzip, deflate"
ALLOWED_CONTENT_ENCODINGS = frozenset(("identity", "gzip", "deflate"))


class CheckFailed(Exception):
    pass


class ReauthorizationRequired(CheckFailed):
    pass


class RefreshFailed(CheckFailed):
    pass


class ConnectionFailed(CheckFailed):
    pass


class NetworkInterrupted(CheckFailed):
    pass


class CommunicationTimeout(CheckFailed):
    pass


def official_url(parsed):
    return (
        parsed.scheme == "https"
        and parsed.hostname == HOST
        and parsed.port in (None, 443)
        and parsed.username is None
        and parsed.password is None
    )


@contextmanager
def browser_dll_search():
    if not getattr(sys, "frozen", False):
        yield
        return

    # The PyInstaller bootloader's DLL search directory is inherited by child processes.
    set_directory = ctypes.WinDLL("kernel32", use_last_error=True).SetDllDirectoryW
    set_directory.argtypes = (ctypes.c_wchar_p,)
    set_directory.restype = ctypes.c_int
    if not set_directory(None):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        yield
    finally:
        set_directory(sys._MEIPASS)


@contextmanager
def login_callback(language="en", *, console_language=None):
    def tr(source):
        return translate(language, source)

    loop = asyncio.get_running_loop()
    result = loop.create_future()
    expected_state = ""
    callback_path = "/callback"

    def deliver(code, state, issuer):
        if result.done():
            return
        if code:
            result.set_result(AuthorizationCodeResult(code=code, state=state, iss=issuer))
        else:
            result.set_result(None)

    class Handler(BaseHTTPRequestHandler):
        # Frame the response explicitly so a normal HTTP/1.1 browser can read
        # the completion page before the peer closes the connection.
        protocol_version = "HTTP/1.1"
        timeout = 2

        def handle(self):
            try:
                super().handle()
            except ConnectionError:
                # The user may close the tab while the local request is active.
                pass

        def log_message(self, *_args):
            # The request target can contain an authorization code.
            pass

        def respond(self, status, text):
            body = text.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlsplit(self.path)
            query = parse_qs(url.query)
            state = query.get("state", [""])[0]
            if url.path != callback_path:
                self.respond(404, tr("ページが見つかりません。"))
                return
            if not expected_state or not secrets.compare_digest(
                expected_state.encode(), state.encode()
            ):
                self.respond(400, tr("無効な OAuth state です。"))
                return

            code = query.get("code", [None])[0]
            issuer = query.get("iss", [None])[0]
            message = (
                tr("認可を受け付けました。このタブを閉じられます。")
                if code else tr("認可が拒否されたか、認可コードがありません。")
            )
            try:
                self.respond(200, message)
            finally:
                try:
                    loop.call_soon_threadsafe(deliver, code, state, issuer)
                except RuntimeError:
                    if not loop.is_closed():
                        raise

    try:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    except OSError:
        raise CheckFailed("認証失敗: ローカルの OAuth コールバックを開始できません。") from None

    with server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
        thread.start()
        browser_opened = False

        async def open_login(url):
            nonlocal expected_state, browser_opened
            if browser_opened:
                raise CheckFailed("認証失敗: 1回の実行でブラウザ認証は1回までです。")
            parsed = urlsplit(url)
            if not official_url(parsed):
                raise CheckFailed("認証失敗: 公式ホスト以外の認可 URL を拒否しました。")
            expected_state = parse_qs(parsed.query).get("state", [""])[0]
            if not expected_state:
                raise CheckFailed("認証失敗: 認可リクエストに state がありません。")
            try:
                # Delegate HTTPS to Windows; never own or terminate the user's browser.
                with browser_dll_search():
                    os.startfile(url, "open")
            except OSError:
                raise CheckFailed("認証失敗: 既定のブラウザーを起動できません。") from None
            browser_opened = True
            print(
                translate(console_language or "ja",
                          "既定のブラウザーで Desktop Commander にログインし、{seconds}秒以内に認可してください。",
                          seconds=LOGIN_TIMEOUT),
                file=sys.stderr,
                flush=True,
            )

        async def receive_code():
            try:
                callback = await asyncio.wait_for(result, LOGIN_TIMEOUT)
            except TimeoutError:
                raise CheckFailed("認証失敗: ブラウザからの応答が制限時間内に届きませんでした。") from None
            if callback is None:
                raise CheckFailed("認証失敗: 認可が拒否されたか、認可コードがありません。")
            return callback

        try:
            yield f"http://127.0.0.1:{server.server_port}{callback_path}", open_login, receive_code
        finally:
            expected_state = ""
            server.shutdown()
            thread.join()


def remaining_percent(result):
    if result.is_error:
        raise CheckFailed("取得失敗: who_am_i がツールエラーを返しました。")

    payload = result.structured_content
    if payload is None:
        for block in result.content:
            if isinstance(block, TextContent):
                try:
                    candidate = json.loads(block.text, parse_float=Decimal)
                except ValueError:
                    continue
                if isinstance(candidate, dict) and "remote_calls_left_pct" in candidate:
                    payload = candidate
                    break

    value = payload.get("remote_calls_left_pct") if isinstance(payload, dict) else None
    if not isinstance(value, (int, float, Decimal, str)) or isinstance(value, bool):
        raise CheckFailed("取得失敗: remote_calls_left_pct がありません、または数値ではありません。")
    try:
        percent = Decimal(str(value).strip().removesuffix("%"))
    except InvalidOperation:
        raise CheckFailed("取得失敗: remote_calls_left_pct を数値として読めません。") from None
    if not percent.is_finite() or not 0 <= percent <= 100:
        raise CheckFailed("取得失敗: remote_calls_left_pct が 0～100 の範囲外です。")
    return percent


async def open_login_with_pkce(metadata, open_login, url):
    methods = getattr(metadata, "code_challenge_methods_supported", None)
    if (not isinstance(methods, list)
            or not all(isinstance(method, str) for method in methods)
            or "S256" not in methods):
        raise CheckFailed(message(
            "認証失敗: 認証サーバーの PKCE S256 対応を確認できません。"
        ))
    await open_login(url)


async def fetch_remaining(storage, redirect_uri, open_login, receive_code, *, cached=False):
    stage = "接続"
    checking_tool = False
    auth_http_status = None

    async def checked_login(url):
        await open_login_with_pkce(
            auth.context.oauth_metadata, open_login, url
        )

    async def prepare_request(request):
        nonlocal stage
        url = request.url
        if not official_url(urlsplit(str(url))):
            raise CheckFailed("通信エラー: 公式ホスト以外へのリクエストを拒否しました。")
        stage = ("取得" if checking_tool else "接続") if url.path == "/mcp" else "認証"
        # The SDK builds OAuth discovery, registration and token requests separately.
        request.headers["User-Agent"] = USER_AGENT
        request.headers["Accept-Encoding"] = ACCEPT_ENCODING

    async def observe_response(response):
        nonlocal auth_http_status
        # httpx2 invokes response hooks on the raw stream before auth, redirects,
        # and body decoding. Check every coding, including repeated headers.
        encodings = response.headers.get_list("content-encoding", split_commas=True)
        if any(value.strip().lower() not in ALLOWED_CONTENT_ENCODINGS for value in encodings):
            raise CheckFailed("通信エラー: 許可されていない応答の圧縮形式を拒否しました。")
        if response.request.url.path != "/mcp" and response.status_code >= 400:
            auth_http_status = response.status_code
        if response.status_code == 403 and response.headers.get("Server") == "cloudflare":
            if (await response.aread()).strip() == b"error code: 1010":
                raise CheckFailed(message("{stage}失敗: Cloudflare が HTTP 403 (1010) を返しました。",
                                          stage=message(stage)))
        if (cached and response.request.url.path == "/token"
                and response.status_code != 200):
            # This provider can only send a refresh grant in non-interactive mode.
            try:
                payload = json.loads(await response.aread()) if response.status_code in (400, 401) else None
            except ValueError:
                payload = None
            error = payload.get("error") if isinstance(payload, dict) else None
            if error == "invalid_grant":
                raise ReauthorizationRequired("更新トークンが期限切れ、または失効しています。")
            if error in ("invalid_client", "unauthorized_client", "unsupported_grant_type"):
                raise ReauthorizationRequired("OAuth サーバーが保存済みクライアントでの更新を拒否しました。")
            raise RefreshFailed(message("認証失敗: トークン更新が HTTP {code} を返しました。",
                                        code=response.status_code))

    provider = PersistentOAuthClient if cached else OAuthClientProvider
    auth = provider(
        server_url=ENDPOINT,
        client_metadata=OAuthClientMetadata(
            client_name="MandoMeter",
            redirect_uris=[AnyUrl(redirect_uri)],
            grant_types=["authorization_code", "refresh_token"],
            token_endpoint_auth_method="none",
        ),
        storage=storage,
        redirect_handler=open_login if cached else checked_login,
        callback_handler=receive_code,
    )
    try:
        async with asyncio.timeout(LOGIN_TIMEOUT + 60):
            async with httpx2.AsyncClient(
                auth=auth,
                timeout=httpx2.Timeout(15, connect=10),
                trust_env=False,
                event_hooks={"request": [prepare_request], "response": [observe_response]},
            ) as http:
                transport = streamable_http_client(ENDPOINT, http_client=http)
                async with Client(transport, mode="legacy", raise_exceptions=True) as client:
                    checking_tool = True
                    return remaining_percent(await client.call_tool("who_am_i", {}))
    except Exception as error:
        # AnyIO may wrap transport exceptions in a group. Print only safe diagnostics.
        detail = error
        while isinstance(detail, BaseExceptionGroup) and detail.exceptions:
            detail = detail.exceptions[0]
        if isinstance(detail, (CheckFailed, CredentialError)):
            raise detail from None
        if isinstance(detail, OAuthFlowError):
            status = f" (HTTP {auth_http_status})" if auth_http_status is not None else ""
            raise CheckFailed(message("認証失敗: {kind}{status}。", kind=type(detail).__name__, status=status)) from None
        if isinstance(detail, httpx2.HTTPStatusError):
            status = detail.response.status_code
            category = message("認証失敗") if status == 401 else message("{stage}失敗", stage=message(stage))
            error_type = ConnectionFailed if stage == "接続" and status != 401 else CheckFailed
            raise error_type(message("{category}: MCP が HTTP {code} を返しました。",
                                     category=category, code=status)) from None
        if isinstance(detail, (httpx2.TimeoutException, TimeoutError)):
            raise CommunicationTimeout(message("通信タイムアウト: {kind} ({stage})。",
                                               kind=type(detail).__name__, stage=message(stage))) from None
        if isinstance(detail, httpx2.ConnectError):
            cause = detail.__cause__
            while cause is not None:
                if getattr(cause, "winerror", None) in (10050, 10051, 10064, 10065):
                    raise NetworkInterrupted("Windows がネットワークに到達できません。") from None
                cause = cause.__cause__
            raise ConnectionFailed(message("接続失敗: {kind} ({stage})。",
                                           kind=type(detail).__name__, stage=message(stage))) from None
        if isinstance(detail, (httpx2.ReadError, httpx2.WriteError)):
            raise NetworkInterrupted("ネットワーク通信が途中で切断されました。") from None
        if isinstance(detail, httpx2.RequestError):
            raise ConnectionFailed(message("通信エラー: {kind} ({stage})。",
                                           kind=type(detail).__name__, stage=message(stage))) from None
        if isinstance(detail, MCPError):
            raise CheckFailed(message("{stage}失敗: MCP エラーコード {code}。",
                                      stage=message(stage), code=detail.error.code)) from None
        raise CheckFailed(message("{stage}失敗: {kind}。", stage=message(stage), kind=type(detail).__name__)) from None


async def check_usage(path, *, allow_browser=True, browser_language=None):
    with session_lock(path):
        storage = WindowsTokenStorage(path)
        reason = storage.load(announce=allow_browser and browser_language is None)
        if reason is not None and not allow_browser:
            raise ReauthorizationRequired(reason)
        saved = storage.session
        if saved is not None:
            async def require_login(_url=None):
                raise ReauthorizationRequired("保存済みの認証ではアクセスできません。")

            try:
                if saved.expires_at is not None and time.time() >= saved.expires_at:
                    if not saved.tokens.refresh_token:
                        raise ReauthorizationRequired("アクセストークンが期限切れで、更新トークンがありません。")
                    if allow_browser and browser_language is None:
                        print("アクセストークンが期限切れです。SDK で更新します。", file=sys.stderr)

                return await fetch_remaining(
                    storage, str(saved.client_info.redirect_uris[0]), require_login, require_login,
                    cached=True,
                )
            except ReauthorizationRequired as reason:
                if not allow_browser:
                    raise
                if browser_language is None:
                    print(f"{reason} ブラウザで再認証します。", file=sys.stderr)

        # Register the current loopback port for the new authorization code flow.
        callback = (
            login_callback() if browser_language is None
            else login_callback(browser_language, console_language=browser_language)
        )
        with callback as (redirect_uri, open_login, receive_code):
            storage = WindowsTokenStorage(path, redirect_uri=redirect_uri)
            return await fetch_remaining(storage, redirect_uri, open_login, receive_code)


def main():
    parser = argparse.ArgumentParser(description="Desktop Commander Remote MCP の利用枠を表示します。")
    parser.add_argument("--test-session", action="store_true", help="検証用の独立した認証保存領域を使います。")
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    try:
        remaining = asyncio.run(check_usage(session_path(args.test_session)))
    except (CheckFailed, CredentialError, OSError) as error:
        print(str(error) if isinstance(error, (CheckFailed, CredentialError)) else type(error).__name__,
              file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("中断しました。", file=sys.stderr)
        return 130

    print("Desktop Commander")
    print(f"残り利用枠：{remaining:f}%")
    print(f"使用率：{100 - remaining:f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
