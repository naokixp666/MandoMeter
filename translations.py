from dataclasses import dataclass

LANGUAGES = {"ja": "日本語", "en": "English"}
TRANSLATIONS = {
    "en": {
        "未取得": "No data",
        "取得済み": "Up to date",
        "認証中": "Authenticating...",
        "更新中": "Refreshing...",
        "残り利用枠": "Remaining quota",
        "使用率": "Usage",
        "使用量": "Usage",
        "最終更新": "Last updated",
        "最終成功": "Last successful update",
        "なし": "None",
        "{label}：{value}": "{label}: {value}",
        "{value}％": "{value}%",
        "更新": "Refresh",
        "ブラウザーで認証": "Authenticate",
        "利用状況を表示": "Show usage",
        "今すぐ更新": "Refresh now",
        "自動更新": "Auto refresh",
        "Windows 起動時に自動起動": "Launch at Windows startup",
        "Windows 起動時に自動起動（設定を確認できません）": "Launch at Windows startup (setting unavailable)",
        "終了": "Exit",
        "認証が必要": "Authentication required",
        "認証更新失敗": "Token refresh failed",
        "ネットワーク切断": "Network disconnected",
        "サーバー接続失敗": "Server connection failed",
        "通信タイムアウト": "Connection timed out",
        "認証情報エラー": "Credential error",
        "認証失敗": "Authentication failed",
        "利用枠取得失敗": "Unable to retrieve usage",
        "処理を完了できませんでした（{kind}）。": "Unable to complete the request ({kind}).",
        "ブラウザーでログイン・認可を完了してください。": "Sign in and approve access in your browser.",
        "自動更新の設定を保存できませんでした。": "Could not save the auto refresh setting.",
        "Windows の自動起動設定を変更できませんでした。": "Could not change the Windows startup setting.",
        "Windows の自動起動先を修復": "Repair Windows startup registration",
        "MandoMeter の自動起動先が現在の場所と異なっています。\n\n現在のアプリの場所に自動起動先を変更しますか？": "The registered Windows startup location for MandoMeter differs from its current location.\n\nWould you like to update the startup registration to the current location?",
        "旧登録先：{old}\n変更後：{new}": "Previous location: {old}\nNew location: {new}",
        "はい": "Yes",
        "いいえ": "No",
        "Windows の自動起動先を修復できませんでした。": "Could not repair the Windows startup registration.",
        "言語設定を保存できませんでした。": "Could not save the language setting.",
        "Windows のアプリ識別情報を設定できませんでした。": "Could not set the Windows application identity.",
        "Windows のタスクトレイを利用できません。": "The Windows notification area is unavailable.",
        "MandoMeter の起動ロックを取得できませんでした。": "Could not acquire the MandoMeter instance lock.",
        "Desktop Commander のタスクトレイメーターを起動します。": "Start the Desktop Commander tray meter.",
        "検証用の独立した認証・設定領域を使います。": "Use separate credentials and settings for testing.",
        "保存済みの認証情報がありません。": "No saved credentials were found.",
        "認証情報の復号に失敗しました。": "Could not decrypt the saved credentials.",
        "保存済みの認証情報が欠損しています。": "The saved credentials are incomplete.",
        "資格情報エラー: LOCALAPPDATA を確認できません。": "Credential error: LOCALAPPDATA is unavailable.",
        "資格情報エラー: 保存フォルダにアクセスできません。": "Credential error: Could not access the credential folder.",
        "資格情報エラー: 別の実行が保存領域を使用中です。": "Credential error: Another instance is using the credential store.",
        "資格情報エラー: 保存済み認証情報を読み込めません。": "Credential error: Could not read the saved credentials.",
        "資格情報エラー: OAuth クライアント登録情報がありません。": "Credential error: OAuth client registration is missing.",
        "資格情報エラー: 保存に必要な OAuth 情報がありません。": "Credential error: OAuth information required for saving is missing.",
        "資格情報エラー: DPAPI で暗号化できません。": "Credential error: DPAPI encryption failed.",
        "資格情報エラー: 暗号化した認証情報を保存できません。": "Credential error: Could not save the encrypted credentials.",
        "認証失敗: ローカルの OAuth コールバックを開始できません。": "Authentication failed: Could not start the local OAuth callback.",
        "認証失敗: 1回の実行でブラウザ認証は1回までです。": "Authentication failed: Only one browser sign-in is allowed per attempt.",
        "認証失敗: 公式ホスト以外の認可 URL を拒否しました。": "Authentication failed: The authorization URL is not on the official host.",
        "認証失敗: 認可リクエストに state がありません。": "Authentication failed: The authorization request is missing its state.",
        "認証失敗: 既定のブラウザーを起動できません。": "Authentication failed: Could not open the default browser.",
        "認証失敗: ブラウザからの応答が制限時間内に届きませんでした。": "Authentication failed: No browser response was received before the timeout.",
        "認証失敗: 認可が拒否されたか、認可コードがありません。": "Authentication failed: Authorization was denied or no code was returned.",
        "認証失敗: 認証サーバーの PKCE S256 対応を確認できません。": "Authentication failed: Unable to verify PKCE S256 support on the authorization server.",
        "取得失敗: who_am_i がツールエラーを返しました。": "Unable to retrieve usage: who_am_i returned a tool error.",
        "取得失敗: remote_calls_left_pct がありません、または数値ではありません。": "Unable to retrieve usage: remote_calls_left_pct is missing or non-numeric.",
        "取得失敗: remote_calls_left_pct を数値として読めません。": "Unable to retrieve usage: remote_calls_left_pct could not be read as a number.",
        "取得失敗: remote_calls_left_pct が 0～100 の範囲外です。": "Unable to retrieve usage: remote_calls_left_pct is outside 0–100.",
        "通信エラー: 公式ホスト以外へのリクエストを拒否しました。": "Connection error: The request was not on the official host.",
        "通信エラー: 許可されていない応答の圧縮形式を拒否しました。": "Connection error: The response used a disallowed content encoding.",
        "更新トークンが期限切れ、または失効しています。": "The refresh token has expired or was revoked.",
        "OAuth サーバーが保存済みクライアントでの更新を拒否しました。": "The OAuth server rejected the saved client's refresh request.",
        "Windows がネットワークに到達できません。": "Windows cannot reach the network.",
        "ネットワーク通信が途中で切断されました。": "The network connection was interrupted.",
        "保存済みの認証ではアクセスできません。": "Access was denied with the saved credentials.",
        "アクセストークンが期限切れで、更新トークンがありません。": "The access token expired and there is no refresh token.",
        "アクセストークンが期限切れです。": "The access token has expired.",
        "接続": "connection",
        "認証": "authentication",
        "取得": "retrieval",
        "{stage}失敗: Cloudflare が HTTP 403 (1010) を返しました。": "Cloudflare returned HTTP 403 (1010) during {stage}.",
        "認証失敗: トークン更新が HTTP {code} を返しました。": "Authentication failed: Token refresh returned HTTP {code}.",
        "認証失敗: {kind}{status}。": "Authentication failed: {kind}{status}.",
        "{stage}失敗": "{stage} failed",
        "{category}: MCP が HTTP {code} を返しました。": "{category}: MCP returned HTTP {code}.",
        "通信タイムアウト: {kind} ({stage})。": "Connection timed out: {kind} ({stage}).",
        "接続失敗: {kind} ({stage})。": "Connection failed: {kind} ({stage}).",
        "通信エラー: {kind} ({stage})。": "Connection error: {kind} ({stage}).",
        "{stage}失敗: MCP エラーコード {code}。": "MCP error {code} during {stage}.",
        "{stage}失敗: {kind}。": "Error during {stage}: {kind}.",
        "認可を受け付けました。このタブを閉じられます。": "Authorization received. You can close this tab.",
        "認可が拒否されたか、認可コードがありません。": "Authorization was denied or no code was returned.",
        "無効な OAuth state です。": "Invalid OAuth state",
        "ページが見つかりません。": "Page not found",
        "既定のブラウザーで Desktop Commander にログインし、{seconds}秒以内に認可してください。": "Sign in to Desktop Commander in your default browser and approve access within {seconds} seconds."
    },
}


def translate(language: str, source: str, **values) -> str:
    template = source if language == "ja" else TRANSLATIONS[language][source]
    fields = {
        key: value.render(language) if isinstance(value, Message) else value
        for key, value in values.items()
    }
    return template.format(**fields)


@dataclass(frozen=True)
class Message:
    source: str
    values: dict

    def render(self, language: str) -> str:
        return translate(language, self.source, **self.values)

    def __str__(self) -> str:
        return self.render("ja")


def message(source: str, **values) -> Message:
    return Message(source, values)


def error_detail(language: str, error: Exception) -> str:
    value = error.args[0] if len(error.args) == 1 else None
    if isinstance(value, Message):
        return value.render(language)
    if isinstance(value, str) and value in TRANSLATIONS["en"]:
        return translate(language, value)
    if language == "ja" and isinstance(value, str):
        return value
    return translate(language, "処理を完了できませんでした（{kind}）。", kind=type(error).__name__)
