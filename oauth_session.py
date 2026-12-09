from contextlib import contextmanager
import msvcrt
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
import time

from mcp.client.auth import OAuthClientProvider, TokenStorage
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from pydantic import AnyUrl, BaseModel, Field, ValidationError
import pywintypes
import win32crypt
from win32cryptcon import CRYPTPROTECT_UI_FORBIDDEN


SECRET_AUTH_METHODS = ("client_secret_basic", "client_secret_post")


class CredentialError(Exception):
    pass


class StoredSession(BaseModel):
    tokens: OAuthToken = Field(repr=False)
    client_info: OAuthClientInformationFull = Field(repr=False)
    expires_at: float | None = Field(default=None, allow_inf_nan=False)

    def complete(self) -> bool:
        if self.tokens.expires_in is not None and self.expires_at is None:
            return False
        if self.client_info.token_endpoint_auth_method in SECRET_AUTH_METHODS and not self.client_info.client_secret:
            return False
        return bool(self.tokens.access_token and self.client_info.client_id
                    and self.client_info.redirect_uris)


def session_path(test_session: bool) -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data or not Path(local_app_data).is_absolute():
        raise CredentialError("資格情報エラー: LOCALAPPDATA を確認できません。")
    name = "oauth-session-test.dpapi" if test_session else "oauth-session.dpapi"
    return Path(local_app_data) / "MandoMeter" / name


@contextmanager
def session_lock(path: Path):
    # Keep the lock across reading, refreshing and committing a rotated token.
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        lock = path.with_suffix(".lock").open("a+b")
    except OSError:
        raise CredentialError("資格情報エラー: 保存フォルダにアクセスできません。") from None
    with lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise CredentialError("資格情報エラー: 別の実行が保存領域を使用中です。") from None
        yield


class WindowsTokenStorage(TokenStorage):
    """SDK token storage backed by a single current-user DPAPI record."""

    def __init__(self, path: Path, *, redirect_uri: str | None = None):
        self.redirect_uri = redirect_uri
        self.path = path
        self.session: StoredSession | None = None
        self.client_info: OAuthClientInformationFull | None = None

    def load(self, *, announce: bool = True) -> str | None:
        try:
            encrypted = self.path.read_bytes()
        except FileNotFoundError:
            reason = "保存済みの認証情報がありません。"
            if announce:
                print(f"{reason} ブラウザ認証を開始します。", file=sys.stderr)
            return reason
        except OSError:
            raise CredentialError("資格情報エラー: 保存済み認証情報を読み込めません。") from None
        try:
            _, decrypted = win32crypt.CryptUnprotectData(
                encrypted, None, None, None, CRYPTPROTECT_UI_FORBIDDEN
            )
        except pywintypes.error:
            reason = "認証情報の復号に失敗しました。"
            if announce:
                print(f"{reason} ブラウザで再認証します。", file=sys.stderr)
            return reason
        try:
            stored = StoredSession.model_validate_json(decrypted)
        except ValidationError:
            stored = None
        if stored is None or not stored.complete():
            reason = "保存済みの認証情報が欠損しています。"
            if announce:
                print(f"{reason} ブラウザで再認証します。", file=sys.stderr)
            return reason
        self.session = stored
        self.client_info = stored.client_info
        return None

    async def get_tokens(self) -> OAuthToken | None:
        return self.session.tokens if self.session is not None else None

    async def get_client_info(self) -> OAuthClientInformationFull | None:
        return self.client_info

    async def set_client_info(self, client_info: OAuthClientInformationFull) -> None:
        # Commit the registration and its tokens together after a successful exchange.
        fields = {"client_id", "issuer", "token_endpoint_auth_method", "redirect_uris"}
        if client_info.token_endpoint_auth_method in SECRET_AUTH_METHODS:
            fields.add("client_secret")
        registration = client_info.model_dump(include=fields)
        if self.redirect_uri is not None:
            registration["redirect_uris"] = [AnyUrl(self.redirect_uri)]
        self.client_info = OAuthClientInformationFull.model_validate(registration)

    async def set_tokens(self, tokens: OAuthToken) -> None:
        if self.client_info is None:
            raise CredentialError("資格情報エラー: OAuth クライアント登録情報がありません。")

        stored = StoredSession(
            tokens=tokens,
            client_info=self.client_info,
            expires_at=time.time() + tokens.expires_in if tokens.expires_in is not None else None,
        )
        if not stored.complete():
            raise CredentialError("資格情報エラー: 保存に必要な OAuth 情報がありません。")
        try:
            encrypted = win32crypt.CryptProtectData(
                stored.model_dump_json(exclude_none=True).encode(),
                "MandoMeter OAuth",
                None, None, None, CRYPTPROTECT_UI_FORBIDDEN,
            )
        except pywintypes.error:
            raise CredentialError("資格情報エラー: DPAPI で暗号化できません。") from None

        temp_path = None
        try:
            with NamedTemporaryFile(dir=self.path.parent, prefix=self.path.name + ".",
                                    suffix=".tmp", delete=False) as output:
                temp_path = Path(output.name)
                output.write(encrypted)
                output.flush()
                os.fsync(output.fileno())
            temp_path.replace(self.path)
        except OSError:
            raise CredentialError("資格情報エラー: 暗号化した認証情報を保存できません。") from None
        finally:
            if temp_path is not None:
                try:
                    temp_path.unlink(missing_ok=True)
                except OSError:
                    pass
        self.session = stored


class PersistentOAuthClient(OAuthClientProvider):
    def __init__(self, *, storage: WindowsTokenStorage, **kwargs):
        super().__init__(storage=storage, **kwargs)
        self.saved_storage = storage

    async def _initialize(self) -> None:
        # SDK 2.3.0 restores tokens and client registration but leaves expiry unset.
        await super()._initialize()
        if self.saved_storage.session is not None:
            self.context.token_expiry_time = self.saved_storage.session.expires_at
