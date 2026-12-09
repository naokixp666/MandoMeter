# MandoMeter

[日本語](README.md)

**Source code only. No prebuilt EXE is distributed.**

MandoMeter is an independent, unofficial Windows system tray meter for the remaining Desktop Commander Remote MCP usage quota. It is not an official Desktop Commander application and does not imply endorsement or affiliation. If the service operator raises a concern, we will respond accordingly.

## Requirements

- Windows 11 x64, a default browser that can open HTTPS links, and an internet connection
- An account with access to Desktop Commander Remote MCP
- [CPython 3.14.10](https://www.python.org/) (Windows x64), using the locked dependencies below

## Run from source

Use Windows x64 CPython 3.14.10 and open PowerShell in the source directory. Keep dependency hash verification enabled.

```powershell
py -3.14 -m venv .venv314
.\.venv314\Scripts\python.exe -m pip --isolated install --only-binary=:all: --require-hashes -r requirements-win-amd64-py314.lock.txt
.\.venv314\Scripts\python.exe -m pip check
.\.venv314\Scripts\python.exe -B -m unittest -v test_oauth_session test_mando_tray
.\.venv314\Scripts\pythonw.exe .\run_tray.pyw
```

## Launch and authorize

Get the source via Code → Download ZIP on GitHub and extract it, or clone the repository. Follow the Run from source instructions below.

Find the tray icon in the notification area, including hidden icons. On first use, open the detail window and select Authenticate in browser. Sign in to Desktop Commander in your Windows default browser, review the requested authorization and approve only if you agree. Otherwise deny access or close the window. The local OAuth callback uses 127.0.0.1. Your normal browser profile may reuse an existing login session. Close the tab yourself after authorization. The app does not terminate your browser or clear its history or cookies.

## Usage

- Left-click the icon for details; click outside or press Esc to close.
- Right-click for usage details, refresh now, auto refresh, Windows startup, language and exit.
- The meter displays remote_calls_left_pct returned by the Remote MCP who_am_i tool. Green: 50–100%; yellow: 20–49%; red: 0–19%; gray: unavailable. Remaining quota is rounded down to an integer; displayed usage is 100 minus the remaining quota, rounded up.
- The app attempts a refresh at startup and defaults to a five-minute automatic interval. Turning off automatic refresh does not disable the startup attempt or manual refresh.
- Refreshing does not increase the quota and may count toward service usage. The app does not guess reset times or time remaining. Availability may vary with service changes and account plans.
- The initial language is based on Windows display language; Japanese and English are available in the tray menu.

## Startup, updates and removal

Windows startup is not registered by default. Enable it from the tray menu if desired. Registration uses the MandoMeter value under the current user's HKCU\Software\Microsoft\Windows\CurrentVersion\Run key.

Before moving or updating the source directory or a locally built EXE, disable startup and exit. Launch from the new location and re-enable startup if needed. If the old executable is missing and the registration qualifies for repair, the app offers a repair action with explicit confirmation. Check the paths before approving. It does not automatically overwrite conflicting or unreadable registrations.

To uninstall, disable startup, exit and delete the source directory (including its virtual environment) or your locally built EXE. To remove local credentials and settings, first close all normal, test and CLI instances, then open `%LOCALAPPDATA%\MandoMeter` in File Explorer and delete that application-specific folder. This also clears settings; authorization will be required again. If startup cannot be disabled, check the relevant entry in Windows startup settings and do not forcibly delete an unidentified registration.

**Deleting local files does not revoke authorization on the server.** If you need to revoke access remotely, consult official Desktop Commander guidance or contact its operator. The exact server-side revocation procedure has not been verified.

## Privacy and limitations

- The application connects to `https://mcp.desktopcommander.app/mcp` for authentication, token refresh and quota retrieval, and to the authorization server as required by OAuth. It uses authorization code exchange, PKCE S256 and a local callback. It is not designed to collect your Desktop Commander password itself.
- OAuth tokens, client registration information and expiry are encrypted with current-user Windows DPAPI and stored at `%LOCALAPPDATA%\MandoMeter\oauth-session.dpapi`. Normal settings use tray-settings.ini. Test mode (--test-session) uses separate credentials, settings and locks and disables Windows startup changes.
- DPAPI protects stored data, not against all threats such as malicious code running as the same Windows user, process-memory access or account compromise. Copying files to a different PC or user may prevent decryption. Reauthorization may be necessary after token revocation or expiry, or a failed save after token rotation.
- The application has no dedicated analytics or telemetry sending feature. Service, browser and OS communications and records remain subject to their respective policies. Never attach tokens, credential files or authorization URLs to support requests.

## Optional EXE build for personal use

These instructions are for building an executable for your own use. They do not grant permission to redistribute the resulting EXE.

```powershell
.\.venv314\Scripts\python.exe -m PyInstaller --clean --noconfirm MandoMeter.spec
```

Output: dist/MandoMeter.exe. The normal Python and EXE versions share local state; do not run both simultaneously. Use --test-session for isolated testing. Redistribution is subject to third-party license conditions. See the [rebuild guide](REBUILD.md) for rebuilding with modified Qt/PySide6/Shiboken6 libraries.

## License

The original application code, documentation and icon are available under the [MIT License](LICENSE) to the extent the author can grant those rights. Third-party components retain their respective licenses; see the [preliminary third-party notices](THIRD_PARTY_NOTICES.md). These are working materials for a potential future EXE release, not a finalized binary distribution notice set. This repository does not bundle third-party executable binaries. Service-provider permission is separate from the MIT license. Use the service in accordance with the [Desktop Commander Terms of Service](https://legal.desktopcommander.app/terms_of_service).
