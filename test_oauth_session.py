from contextlib import contextmanager, redirect_stderr
import io
import asyncio
import contextlib
import http.client
import gzip
import json
import zlib
import socket
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch, call
from urllib.parse import parse_qs, urlsplit

import httpx2
from mcp.shared.auth import (
    OAuthClientInformationFull, OAuthClientMetadata, OAuthToken,
)
from pydantic import AnyUrl

from mando_meter import (
    CheckFailed, ENDPOINT, ReauthorizationRequired, RefreshFailed, check_usage, open_login_with_pkce,
    login_callback, browser_dll_search,
)
from oauth_session import CredentialError, PersistentOAuthClient, WindowsTokenStorage, session_lock
from translations import error_detail


REDIRECT = AnyUrl("http://127.0.0.1:49152/callback")
OLD_ACCESS = "unit-test-access"
OLD_REFRESH = "unit-test-refresh"
CLIENT_SECRET = "unit-test-client-secret"


@contextmanager
def mock_oauth_http(server):
    original_client = httpx2.AsyncClient

    def client(**kwargs):
        return original_client(transport=httpx2.MockTransport(server), **kwargs)

    class TestClient:
        def __init__(self, http_client, **_kwargs):
            self.http_client = http_client

        async def __aenter__(self):
            response = await self.http_client.get(ENDPOINT)
            response.raise_for_status()
            return self

        async def __aexit__(self, *_exc):
            pass

        async def call_tool(self, name, arguments):
            tools_called.append((name, arguments))
            return SimpleNamespace(
                is_error=False, structured_content={"remote_calls_left_pct": 21}, content=[],
            )

    tools_called = []
    with (
        patch("mando_meter.httpx2.AsyncClient", side_effect=client),
        patch("mando_meter.streamable_http_client", side_effect=lambda _endpoint, *, http_client: http_client),
        patch("mando_meter.Client", TestClient),
    ):
        yield tools_called


class OAuthSessionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "session.dpapi"

    async def store(self, expires_in):
        storage = WindowsTokenStorage(self.path)
        await storage.set_client_info(OAuthClientInformationFull(
            client_id="unit-test-client", redirect_uris=[REDIRECT],
            token_endpoint_auth_method="client_secret_post", client_secret=CLIENT_SECRET,
            issuer="https://mcp.desktopcommander.app",
        ))
        await storage.set_tokens(OAuthToken(
            access_token=OLD_ACCESS, refresh_token=OLD_REFRESH, expires_in=expires_in,
        ))
        return storage

    async def test_dpapi_round_trip_and_absolute_expiry(self):
        previous = await self.store(60)
        encrypted = self.path.read_bytes()
        self.assertNotIn(OLD_ACCESS.encode(), encrypted)
        self.assertNotIn(OLD_REFRESH.encode(), encrypted)
        self.assertNotIn(CLIENT_SECRET.encode(), encrypted)

        restored = WindowsTokenStorage(self.path)
        restored.load()
        self.assertEqual(restored.session.expires_at, previous.session.expires_at)
        self.assertEqual((await restored.get_tokens()).access_token, OLD_ACCESS)
        self.assertEqual((await restored.get_client_info()).client_id, "unit-test-client")

    async def test_sdk_refreshes_an_expired_fixture_and_saves_rotation(self):
        await self.store(-1)
        storage = WindowsTokenStorage(self.path)
        storage.load()
        self.assertLessEqual(storage.session.expires_at, time.time())
        requests = []

        def server(request):
            requests.append(request.url.path)
            if request.url.path == "/token":
                self.assertIn(b"grant_type=refresh_token", request.content)
                self.assertIn(OLD_REFRESH.encode(), request.content)
                self.assertIn(b"client_secret=" + CLIENT_SECRET.encode(), request.content)
                return httpx2.Response(200, json={
                    "access_token": "unit-test-updated", "refresh_token": "unit-test-rotated",
                    "token_type": "Bearer", "expires_in": 300,
                })
            self.assertEqual(request.headers["Authorization"], "Bearer unit-test-updated")
            return httpx2.Response(200)

        auth = PersistentOAuthClient(
            server_url=ENDPOINT,
            client_metadata=OAuthClientMetadata(redirect_uris=[REDIRECT]),
            storage=storage,
        )
        async with httpx2.AsyncClient(auth=auth, transport=httpx2.MockTransport(server)) as client:
            response = await client.get(ENDPOINT)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(requests, ["/token", "/mcp"])
        reread = WindowsTokenStorage(self.path)
        reread.load()
        self.assertGreater(reread.session.expires_at, time.time())
        self.assertEqual((await reread.get_tokens()).refresh_token, "unit-test-rotated")

    async def test_missing_and_corrupt_storage_are_distinguished(self):
        storage = WindowsTokenStorage(self.path)
        with redirect_stderr(io.StringIO()) as missing:
            storage.load()
        self.assertIn("認証情報がありません", missing.getvalue())
        self.assertIsNone(storage.session)

        damaged = b"unit-test-invalid-dpapi-record"
        self.path.write_bytes(damaged)
        with redirect_stderr(io.StringIO()) as corrupt:
            storage.load()
        self.assertIn("復号に失敗", corrupt.getvalue())
        self.assertIsNone(storage.session)
        self.assertEqual(self.path.read_bytes(), damaged)

    async def test_connection_failure_and_timeout_do_not_launch_browser(self):
        await self.store(60)
        snapshot = self.path.read_bytes()
        client_type = httpx2.AsyncClient

        for error_type, message in (
            (httpx2.ConnectError, "接続失敗"),
            (httpx2.ReadTimeout, "通信タイムアウト"),
        ):
            def server(request):
                raise error_type("unit-test network failure", request=request)

            def client(**kwargs):
                return client_type(transport=httpx2.MockTransport(server), **kwargs)

            with (
                self.subTest(error=error_type.__name__),
                patch("mando_meter.httpx2.AsyncClient", side_effect=client),
                patch("mando_meter.login_callback") as browser,
                self.assertRaisesRegex(CheckFailed, message),
            ):
                try:
                    await check_usage(self.path)
                finally:
                    browser.assert_not_called()
            self.assertEqual(self.path.read_bytes(), snapshot)

    async def test_pkce_metadata_is_checked_before_opening_browser(self):
        cases = (
            ("S256", SimpleNamespace(code_challenge_methods_supported=["S256"]), True),
            ("plain and S256", SimpleNamespace(code_challenge_methods_supported=["plain", "S256"]), True),
            ("missing metadata", None, False),
            ("missing declaration", SimpleNamespace(), False),
            ("null declaration", SimpleNamespace(code_challenge_methods_supported=None), False),
            ("empty declaration", SimpleNamespace(code_challenge_methods_supported=[]), False),
            ("plain only", SimpleNamespace(code_challenge_methods_supported=["plain"]), False),
            ("lowercase declaration", SimpleNamespace(code_challenge_methods_supported=["s256"]), False),
            ("string declaration", SimpleNamespace(code_challenge_methods_supported="S256"), False),
            ("invalid declaration", SimpleNamespace(code_challenge_methods_supported=["S256", 1]), False),
        )

        for name, metadata, allowed in cases:
            with self.subTest(case=name):
                open_login = AsyncMock()
                if allowed:
                    await open_login_with_pkce(metadata, open_login, "https://example.test/authorize")
                    open_login.assert_awaited_once_with("https://example.test/authorize")
                else:
                    with self.assertRaisesRegex(CheckFailed, "PKCE S256"):
                        await open_login_with_pkce(metadata, open_login, "https://example.test/authorize")
                    open_login.assert_not_called()

    async def test_pkce_metadata_check_uses_sdk_discovery_before_browser(self):
        issuer = "https://mcp.desktopcommander.app"
        resource_path = "/.well-known/oauth-protected-resource/mcp"
        authorization_path = "/.well-known/oauth-authorization-server"
        oidc_path = "/.well-known/openid-configuration"
        for case, declaration in (
            ("S256", {"code_challenge_methods_supported": ["S256"]}),
            ("unsupported", {"code_challenge_methods_supported": ["plain"]}),
            ("missing", {}),
            ("malformed", {"code_challenge_methods_supported": "S256"}),
        ):
            requests = []
            with self.subTest(case=case, request_paths=requests):
                def server(request):
                    path = request.url.path
                    requests.append(path)
                    if path == "/mcp":
                        return httpx2.Response(401, headers={
                            "WWW-Authenticate": f'Bearer resource_metadata="{issuer}{resource_path}"',
                        })
                    if path == resource_path:
                        return httpx2.Response(200, json={
                            "resource": ENDPOINT, "authorization_servers": [issuer],
                        })
                    if path == authorization_path:
                        return httpx2.Response(200, json={
                            "issuer": issuer,
                            "authorization_endpoint": f"{issuer}/authorize",
                            "token_endpoint": f"{issuer}/token",
                            "registration_endpoint": f"{issuer}/register",
                            **declaration,
                        })
                    if path == oidc_path and case == "malformed":
                        return httpx2.Response(404)
                    if path == "/register":
                        return httpx2.Response(201, json={
                            "client_id": "unit-test-client",
                            "redirect_uris": [str(REDIRECT)],
                            "token_endpoint_auth_method": "none",
                        })
                    raise AssertionError(f"Unexpected SDK request path: {path}")

                challenge_methods = []

                async def stop_at_browser(url):
                    challenge_methods.extend(parse_qs(urlsplit(url).query).get("code_challenge_method", []))
                    raise CheckFailed("unit-test browser stop")

                open_login = AsyncMock(side_effect=stop_at_browser)
                receive_code = AsyncMock()
                with (
                    mock_oauth_http(server),
                    patch("mando_meter.login_callback") as browser,
                    redirect_stderr(io.StringIO()),
                    self.assertLogs("mcp.client.auth.oauth2", level="ERROR"),
                ):
                    browser.return_value.__enter__.return_value = (str(REDIRECT), open_login, receive_code)
                    expected = "unit-test browser stop" if case == "S256" else "PKCE S256"
                    with self.assertRaisesRegex(CheckFailed, expected) as rejected:
                        await check_usage(self.path)

                if case == "S256":
                    open_login.assert_awaited_once()
                    self.assertEqual(challenge_methods, ["S256"])
                else:
                    open_login.assert_not_called()
                    self.assertEqual(error_detail("en", rejected.exception),
                                     "Authentication failed: Unable to verify PKCE S256 support on the authorization server.")
                receive_code.assert_not_called()
                expected_paths = ["/mcp", resource_path, authorization_path]
                if case == "malformed":
                    expected_paths.append(oidc_path)
                self.assertEqual(requests, [*expected_paths, "/register"])
                self.assertFalse(self.path.exists())

    async def test_cached_tokens_and_refresh_bypass_interactive_pkce_check(self):
        for expires_in, refresh in ((60, False), (-1, True)):
            paths = []
            with self.subTest(refresh=refresh, request_paths=paths):
                await self.store(expires_in)
                snapshot = self.path.read_bytes()

                def server(request):
                    path = request.url.path
                    paths.append(path)
                    if path == "/token":
                        self.assertIn(b"grant_type=refresh_token", request.content)
                        return httpx2.Response(200, json={
                            "access_token": "unit-test-updated",
                            "refresh_token": "unit-test-rotated",
                            "token_type": "Bearer",
                            "expires_in": 300,
                        })
                    if path == "/mcp":
                        access_token = "unit-test-updated" if refresh else OLD_ACCESS
                        self.assertEqual(request.headers["Authorization"], f"Bearer {access_token}")
                        return httpx2.Response(200)
                    raise AssertionError(f"Unexpected SDK request path: {path}")

                with (
                    mock_oauth_http(server) as tools_called,
                    patch("mando_meter.login_callback") as browser,
                    patch("mando_meter.open_login_with_pkce", wraps=open_login_with_pkce) as check_pkce,
                ):
                    result = await check_usage(self.path, allow_browser=False)

                self.assertEqual(result, 21)
                self.assertEqual(tools_called, [("who_am_i", {})])
                self.assertEqual(paths, ["/token", "/mcp"] if refresh else ["/mcp"])
                browser.assert_not_called()
                check_pkce.assert_not_called()
                if refresh:
                    restored = WindowsTokenStorage(self.path)
                    restored.load()
                    self.assertEqual(restored.session.tokens.access_token, "unit-test-updated")
                    self.assertEqual(restored.session.tokens.refresh_token, "unit-test-rotated")
                else:
                    self.assertEqual(self.path.read_bytes(), snapshot)

    async def test_missing_server_expiry_round_trips(self):
        await self.store(None)
        restored = WindowsTokenStorage(self.path)
        restored.load()
        self.assertIsNotNone(restored.session)
        self.assertIsNone(restored.session.expires_at)

    async def test_refresh_rejection_and_temporary_failure_are_distinguished(self):
        await self.store(-1)
        snapshot = self.path.read_bytes()
        client_type = httpx2.AsyncClient

        for status, oauth_error, opens_browser in (
            (400, "invalid_grant", True),
            (503, "temporarily_unavailable", False),
        ):
            def server(request):
                self.assertEqual(request.url.path, "/token")
                return httpx2.Response(status, json={"error": oauth_error})

            def client(**kwargs):
                return client_type(transport=httpx2.MockTransport(server), **kwargs)

            with (
                self.subTest(status=status),
                patch("mando_meter.httpx2.AsyncClient", side_effect=client),
                patch("mando_meter.login_callback", side_effect=CheckFailed("unit-test login stop")) as browser,
                redirect_stderr(io.StringIO()) as stderr,
                self.assertRaisesRegex(CheckFailed, "unit-test login stop" if opens_browser else "HTTP 503"),
            ):
                try:
                    await check_usage(self.path)
                finally:
                    self.assertEqual(browser.call_count, int(opens_browser))
                    if opens_browser:
                        self.assertIn("更新トークンが期限切れ、または失効", stderr.getvalue())
            self.assertEqual(self.path.read_bytes(), snapshot)

    async def test_sdk_noninteractive_refresh_error_types_and_storage_contract(self):
        await self.store(-1)
        snapshot = self.path.read_bytes()
        for status, error, expected in (
            (400, "invalid_grant", ReauthorizationRequired),
            (401, "invalid_client", ReauthorizationRequired),
            (400, "unauthorized_client", ReauthorizationRequired),
            (400, "unsupported_grant_type", ReauthorizationRequired),
            (429, "temporarily_unavailable", RefreshFailed),
            (503, "temporarily_unavailable", RefreshFailed),
        ):
            with self.subTest(status=status, error=error):
                paths = []

                def server(request):
                    paths.append(request.url.path)
                    self.assertEqual(request.url.path, "/token")
                    self.assertIn(b"grant_type=refresh_token", request.content)
                    return httpx2.Response(status, json={"error": error})

                with (
                    mock_oauth_http(server) as tools_called,
                    patch("mando_meter.login_callback") as browser,
                    self.assertRaises(expected) as caught,
                ):
                    await check_usage(self.path, allow_browser=False)
                self.assertIs(type(caught.exception), expected)
                self.assertEqual(paths, ["/token"])
                self.assertEqual(tools_called, [])
                browser.assert_not_called()
                self.assertEqual(self.path.read_bytes(), snapshot)

    async def test_allowed_content_encodings_and_request_headers(self):
        for encodings, encode in (
            ([], lambda body: body),
            ([("Content-Encoding", "identity")], lambda body: body),
            ([("Content-Encoding", "GZip")], gzip.compress),
            ([("Content-Encoding", "deflate")], zlib.compress),
            ([("Content-Encoding", "gzip, deflate")],
             lambda body: zlib.compress(gzip.compress(body))),
        ):
            with self.subTest(encodings=encodings):
                await self.store(-1)
                paths = []

                def server(request):
                    self.assertEqual(request.headers["Accept-Encoding"], "gzip, deflate")
                    paths.append(request.url.path)
                    if request.url.path == "/token":
                        body = b'{"access_token":"updated","refresh_token":"rotated","token_type":"Bearer","expires_in":300}'
                        # A raw stream makes httpx2 decode only after the response hook.
                        return httpx2.Response(200, headers=encodings + [
                            ("Content-Type", "application/json")
                        ], stream=httpx2.ByteStream(encode(body)))
                    self.assertEqual(request.url.path, "/mcp")
                    self.assertEqual(request.headers["Authorization"], "Bearer updated")
                    return httpx2.Response(200, headers=encodings,
                                           stream=httpx2.ByteStream(encode(b"ok")))

                with mock_oauth_http(server) as tools_called:
                    self.assertEqual(await check_usage(self.path, allow_browser=False), 21)
                self.assertEqual(paths, ["/token", "/mcp"])
                self.assertEqual(tools_called, [("who_am_i", {})])

    async def test_disallowed_content_encodings_rejected_before_read(self):
        class UnreadableStream(httpx2.AsyncByteStream):
            def __init__(self):
                self.reads = 0
                self.closed = False

            async def __aiter__(self):
                self.reads += 1
                yield b"not a compressed payload"

            async def aclose(self):
                self.closed = True

        cases = (
            (60, "/mcp", 200, [("Content-Encoding", "zstd")]),
            (60, "/mcp", 403, [("Content-Encoding", "ZsTd"), ("Server", "cloudflare")]),
            (60, "/mcp", 302, [("Content-Encoding", "gzip, zstd"), ("Location", ENDPOINT)]),
            (60, "/mcp", 200, [("Content-Encoding", "gzip"), ("Content-Encoding", "zstd")]),
            (60, "/mcp", 200, [("Content-Encoding", "br")]),
            (60, "/mcp", 200, [("Content-Encoding", "gzip; q=1")]),
            (-1, "/token", 400, [("Content-Encoding", "zstd")]),
            (-1, "/token", 200, [("Content-Encoding", "deflate, zstd")]),
        )
        for expires, path, status, headers in cases:
            with self.subTest(path=path, status=status, headers=headers):
                await self.store(expires)
                snapshot = self.path.read_bytes()
                stream = UnreadableStream()
                paths = []

                def server(request):
                    self.assertEqual(request.headers["Accept-Encoding"], "gzip, deflate")
                    paths.append(request.url.path)
                    return httpx2.Response(status, headers=headers, stream=stream)

                with (
                    mock_oauth_http(server) as tools_called,
                    patch("mando_meter.login_callback") as browser,
                    patch.object(httpx2.Response, "_get_content_decoder",
                                 side_effect=AssertionError("decoder must not be created")) as decoder,
                    self.assertRaisesRegex(CheckFailed, "圧縮形式") as caught,
                ):
                    await check_usage(self.path, allow_browser=False)
                self.assertEqual(error_detail("en", caught.exception),
                                 "Connection error: The response used a disallowed content encoding.")
                decoder.assert_not_called()
                self.assertEqual(stream.reads, 0)
                self.assertTrue(stream.closed)
                self.assertEqual(paths, [path])
                self.assertEqual(tools_called, [])
                browser.assert_not_called()
                self.assertEqual(self.path.read_bytes(), snapshot)

    async def test_disallowed_encoding_during_oauth_discovery(self):
        issuer = "https://mcp.desktopcommander.app"
        resource_path = "/.well-known/oauth-protected-resource/mcp"
        paths = []
        stream = httpx2.ByteStream(b"not a compressed payload")

        def server(request):
            self.assertEqual(request.headers["Accept-Encoding"], "gzip, deflate")
            paths.append(request.url.path)
            if request.url.path == "/mcp":
                return httpx2.Response(401, headers={
                    "WWW-Authenticate": f'Bearer resource_metadata="{issuer}{resource_path}"',
                })
            self.assertEqual(request.url.path, resource_path)
            return httpx2.Response(200, headers={"Content-Encoding": "zstd"}, stream=stream)

        open_login = AsyncMock()
        receive_code = AsyncMock()
        with (
            mock_oauth_http(server) as tools_called,
            patch("mando_meter.login_callback") as browser,
            redirect_stderr(io.StringIO()),
            self.assertRaisesRegex(CheckFailed, "圧縮形式"),
        ):
            browser.return_value.__enter__.return_value = (str(REDIRECT), open_login, receive_code)
            await check_usage(self.path)
        self.assertEqual(paths, ["/mcp", resource_path])
        self.assertEqual(tools_called, [])
        open_login.assert_not_called()
        receive_code.assert_not_called()
        self.assertFalse(self.path.exists())

    async def test_mcp_streaming_content_encoding_policy(self):
        original_client = httpx2.AsyncClient
        for blocked in (False, True):
            with self.subTest(blocked=blocked):
                await self.store(60)
                snapshot = self.path.read_bytes()
                methods = []

                class TrackedStream(httpx2.AsyncByteStream):
                    reads = 0
                    closed = False

                    async def __aiter__(self):
                        self.reads += 1
                        yield data

                    async def aclose(self):
                        self.closed = True

                stream = TrackedStream()
                data = b""

                def server(request):
                    nonlocal data
                    self.assertEqual(request.headers["Accept-Encoding"], "gzip, deflate")
                    self.assertEqual(request.method, "POST")
                    msg = json.loads(request.content)
                    method = msg["method"]
                    methods.append(method)
                    if method == "initialize":
                        return httpx2.Response(200, json={
                            "jsonrpc": "2.0", "id": msg["id"], "result": {
                                "protocolVersion": msg["params"]["protocolVersion"],
                                "capabilities": {"tools": {}},
                                "serverInfo": {"name": "test-server", "version": "1"},
                            }
                        })
                    if method == "notifications/initialized":
                        return httpx2.Response(202)
                    if method == "tools/list":
                        return httpx2.Response(200, json={
                            "jsonrpc": "2.0", "id": msg["id"], "result": {"tools": [{
                                "name": "who_am_i", "inputSchema": {"type": "object"},
                            }]},
                        })
                    self.assertEqual(method, "tools/call")
                    self.assertEqual(msg["params"]["name"], "who_am_i")
                    result = {"jsonrpc": "2.0", "id": msg["id"], "result": {
                        "content": [], "structuredContent": {"remote_calls_left_pct": 21},
                    }}
                    data = gzip.compress(("data: " + json.dumps(result) + "\n\n").encode())
                    return httpx2.Response(200, headers={
                        "Content-Type": "text/event-stream",
                        "Content-Encoding": "zstd" if blocked else "gzip",
                    }, stream=stream)

                def client(**kwargs):
                    return original_client(transport=httpx2.MockTransport(server), **kwargs)

                with (
                    patch("mando_meter.httpx2.AsyncClient", side_effect=client),
                    patch("mando_meter.login_callback") as browser,
                ):
                    if blocked:
                        with self.assertRaisesRegex(CheckFailed, "圧縮形式"):
                            await check_usage(self.path, allow_browser=False)
                    else:
                        self.assertEqual(await check_usage(self.path, allow_browser=False), 21)
                self.assertIn("tools/call", methods)
                self.assertEqual(stream.reads, 0 if blocked else 1)
                self.assertTrue(stream.closed)
                browser.assert_not_called()
                self.assertEqual(self.path.read_bytes(), snapshot)

    async def test_default_browser_callback_success_rejection_and_state(self):
        url = "https://mcp.desktopcommander.app/authorize?state=unit-test-state"

        def request(uri, query):
            parsed = urlsplit(uri)
            with contextlib.closing(http.client.HTTPConnection(
                parsed.hostname, parsed.port, timeout=2
            )) as conn:
                conn.request("GET", parsed.path + "?" + query)
                response = conn.getresponse()
                return response.status, response.read().decode("utf-8")

        for denied in (False, True):
            with self.subTest(denied=denied), patch("mando_meter.os.startfile") as launch:
                with login_callback("en") as (uri, open_login, receive_code):
                    await open_login(url)
                    launch.assert_called_once_with(url, "open")
                    with self.assertRaises(CheckFailed):
                        await open_login(url)
                    launch.assert_called_once()
                    status, _ = await asyncio.to_thread(
                        request, uri, "state=wrong&code=ignored"
                    )
                    self.assertEqual(status, 400)
                    query = ("state=unit-test-state&error=access_denied" if denied
                             else "state=unit-test-state&code=unit-test-code")
                    status, body = await asyncio.to_thread(request, uri, query)
                    self.assertEqual(status, 200)
                    if denied:
                        with self.assertRaises(CheckFailed):
                            await receive_code()
                    else:
                        self.assertIn("close this tab", body)
                        result = await receive_code()
                        self.assertEqual(result.code, "unit-test-code")
                        self.assertEqual(result.state, "unit-test-state")
                parsed = urlsplit(uri)
                with self.assertRaises(OSError):
                    with socket.create_connection((parsed.hostname, parsed.port), timeout=0.5):
                        self.fail("OAuth callback listener remained open")

    async def test_default_browser_rejects_invalid_url_and_reports_launch_failure(self):
        urls = (
            "http://mcp.desktopcommander.app/authorize?state=x",
            "https://example.invalid/authorize?state=x",
            "https://mcp.desktopcommander.app:8443/authorize?state=x",
            "https://user@mcp.desktopcommander.app/authorize?state=x",
            "https://mcp.desktopcommander.app/authorize",
        )
        for url in urls:
            with self.subTest(url=url), patch("mando_meter.os.startfile") as launch:
                with login_callback() as (_, open_login, _):
                    with self.assertRaises(CheckFailed):
                        await open_login(url)
                launch.assert_not_called()
        url = "https://mcp.desktopcommander.app/authorize?state=x"
        with patch("mando_meter.os.startfile", side_effect=OSError("private path")) as launch:
            with login_callback() as (_, open_login, _):
                with self.assertRaises(CheckFailed) as caught:
                    await open_login(url)
            launch.assert_called_once_with(url, "open")
        self.assertEqual(error_detail("en", caught.exception),
                         "Authentication failed: Could not open the default browser.")
        self.assertNotIn("private path", str(caught.exception))

    async def test_default_browser_timeout_closes_listener(self):
        with patch("mando_meter.os.startfile") as launch, patch("mando_meter.LOGIN_TIMEOUT", 0.01):
            with login_callback() as (uri, open_login, receive_code):
                await open_login("https://mcp.desktopcommander.app/authorize?state=x")
                with self.assertRaises(CheckFailed) as caught:
                    await receive_code()
            launch.assert_called_once()
        self.assertIn("timeout", error_detail("en", caught.exception))
        parsed = urlsplit(uri)
        with self.assertRaises(OSError):
            with socket.create_connection((parsed.hostname, parsed.port), timeout=0.5):
                self.fail("OAuth callback listener remained open")

    def test_frozen_browser_dll_search_is_restored_even_on_launch_error(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                with (
                    patch("mando_meter.sys.frozen", True, create=True),
                    patch("mando_meter.sys._MEIPASS", "unit-test-bundle", create=True),
                    patch("mando_meter.ctypes.WinDLL") as dll,
                ):
                    set_directory = dll.return_value.SetDllDirectoryW
                    set_directory.return_value = 1
                    if fail:
                        with self.assertRaises(OSError):
                            with browser_dll_search():
                                raise OSError("unit-test launch failed")
                    else:
                        with browser_dll_search():
                            self.assertEqual(set_directory.call_args_list, [call(None)])
                    self.assertEqual(set_directory.call_args_list,
                                     [call(None), call("unit-test-bundle")])

    async def test_lock_excludes_another_writer(self):
        with session_lock(self.path):
            with self.assertRaisesRegex(CredentialError, "別の実行"):
                with session_lock(self.path):
                    self.fail("simultaneous access was accepted")
        with session_lock(self.path):
            self.assertTrue(self.path.with_suffix(".lock").is_file())


if __name__ == "__main__":
    unittest.main()
