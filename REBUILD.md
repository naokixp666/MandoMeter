# Rebuilding MandoMeter with modified LGPL libraries / LGPL ライブラリを改変した再ビルド

**Pre-release draft / 公開前草案**

This guide supplements [README](README.en.md) and [Third-party notices](THIRD_PARTY_NOTICES.md). It explains how to rebuild the Windows x64 one-file executable using your own compatible modified Qt/PySide6/Shiboken6 binaries. MandoMeter places no additional restriction on modification of LGPL-covered libraries or reverse engineering to debug those modifications.

この手順は [README](README.md) と [第三者ライセンス通知](THIRD_PARTY_NOTICES.md) の補足です。互換性のある改変 Qt/PySide6/Shiboken6 バイナリを使って Windows x64 の単一 EXE を再構築できます。LGPL 対象ライブラリの改変およびそのデバッグに必要なリバースエンジニアリングを制限しません。

## 1. Inputs / 準備

- Use the application source for the same release, including its spec, icon, tests and locked dependencies. / 配布版と同じアプリソース、spec、アイコン、テスト、依存ロックを使います。
- Current build candidate: Windows AMD64, CPython 3.14.10, PySide6 Essentials and Shiboken6 6.11.3, PyInstaller 6.22.3. / 現在の候補版は左記の構成です。
- Work in a separate source copy. Do not overwrite the original lock, normal EXE or saved credentials. / 別の作業コピーを使い、正式ロック、通常版 EXE、認証情報を上書きしません。

Corresponding-source candidates for the current Qt version / 現行 Qt 版の対応ソース候補:

| Archive | SHA-256 |
|---|---|
| qtbase-everywhere-src-6.11.3.tar.xz | 46de0710b594945a5d446ae44354daa386141c6903c53781b2ca547bc62f8f8f |
| pyside-setup-everywhere-src-6.11.3.tar.xz | 050819cb05e14d6689f42b56e4fa9c8ff63be2bb339e0c094c45b990b7cabde1 |

The release is intended to provide the corresponding source archives and required supplementary build information alongside the binary, without requiring users to download them to run the app. Actual release attachments and their scope are not yet finalized. / 対応ソースと必要な補足構築情報は実行版と同じリリースから提供予定です。実行のために同時取得する必要はありません。添付物と範囲は公開前に確定します。

## 2. Prepare modified libraries / 改変ライブラリの準備

For Python-level changes, modify the relevant library source and package a compatible wheel. For native changes, build the modified library from the corresponding source with compatible Windows x64 tools and ABI, then package it in the corresponding wheel. Rebuild dependent libraries too if their ABI or dependencies change. / Python 部分は対象ソースを変更して互換 wheel を作ります。ネイティブ部分は対応ソースから互換性のある Windows x64 ツール・ABI で構築し、対応 wheel に収録します。ABI や依存が変わる場合は必要な依存側も再構築します。

Upstream instructions / 上流公式手順:
- [Qt 6.11 Windows build](https://doc.qt.io/qt-6.11/windows-building.html)
- [Qt configure options](https://doc.qt.io/qt-6.11/configure-options.html)
- [PySide6 Windows build](https://doc.qt.io/qtforpython-6.11/building_from_source/windows.html)

The current Qt candidate uses shared release binaries built with MSVC 2022. Refer to the supplied release build information when choosing configuration options; the upstream CI paths are not portable commands. PySide/Shiboken requires compatible Qt development tools and libclang. Keep wheel names, versions, ABI, platform tags and dependency metadata compatible with the lock and update the wheel RECORD after modifications. / 現候補の Qt は MSVC 2022 による共有 Release バイナリです。提供する構築情報を参考に設定し、CI 固有のパスは自分の環境に合わせます。PySide/Shiboken には対応 Qt 開発環境と libclang が必要です。wheel の名前・版・ABI・タグ・依存をロックと互換にし、改変後の RECORD を更新します。

The application repackaging steps below were tested with a modified PySide Python module and separately with a resource-modified Qt DLL. Building the native Qt/PySide C++ source itself has not been tested by this project. / 以下の再パッケージ経路は PySide の Python モジュール改変と Qt DLL のリソース改変で検証済みです。C++ ソースそのものからの構築は当プロジェクトでは未検証です。

## 3. Repackage / 再パッケージ

Open PowerShell in the separate application source directory. Download the original wheels with hash verification. / 別のアプリソース作業フォルダを PowerShell で開き、ハッシュ検証付きで正規 wheel を取得します。

```powershell
py -3.14 -m pip download --only-binary=:all: --require-hashes -r requirements-win-amd64-py314.lock.txt -d build/relink/upstream-wheels
Copy-Item -LiteralPath build/relink/upstream-wheels -Destination build/relink/modified-wheels -Recurse
Copy-Item -LiteralPath requirements-win-amd64-py314.lock.txt -Destination build/relink/modified.lock.txt
```

Use a fresh build/relink directory. Replace only the affected wheels in modified-wheels with your own compatible wheels. Compute the SHA-256 of each replacement with Get-FileHash -Algorithm SHA256 and update only the corresponding hashes in modified.lock.txt. Keep all other hashes and the original lock unchanged. Record the modifications and their origin. / 新規の build/relink フォルダで行います。modified-wheels 内の改変対象だけを置き換え、Get-FileHash -Algorithm SHA256 で各改変 wheel のハッシュを計算し、modified.lock.txt の該当ハッシュのみ変更します。他のハッシュと正式ロックは保持し、改変内容と由来を記録します。

```powershell
py -3.14 -m venv build/relink/venv
& "build/relink/venv/Scripts/python.exe" -m pip install --no-index --find-links build/relink/modified-wheels --only-binary=:all: --require-hashes -r build/relink/modified.lock.txt
& "build/relink/venv/Scripts/python.exe" -m pip check
& "build/relink/venv/Scripts/python.exe" -B -m unittest -v test_oauth_session test_mando_tray
$env:PYINSTALLER_CONFIG_DIR = Join-Path (Get-Location) "build/relink/pyinstaller-cache"
& "build/relink/venv/Scripts/python.exe" -m PyInstaller --clean --noconfirm --distpath dist/relink --workpath build/relink/pyinstaller-work MandoMeter.spec
```

## 4. Verify / 動作確認

Use the PyInstaller archive viewer (pyi-archive_viewer.exe in the build venv) to inspect dist/relink/MandoMeter.exe and confirm the modified components are included. If new dependencies are required, review the explicit exclusions in MandoMeter.spec. Launch the modified EXE with --test-session to isolate normal credentials/settings and disable startup changes. Verify the relevant modification and basic application behavior. / 構築 venv の pyi-archive_viewer.exe で EXE の内容を確認します。追加依存が必要なら spec の明示的な除外一覧を見直します。--test-session で認証・設定を通常版と分離し、自動起動変更を無効にして、改変箇所と基本動作を確認します。

```powershell
& "build/relink/venv/Scripts/pyi-archive_viewer.exe" -l -r dist/relink/MandoMeter.exe
& ".\dist\relink\MandoMeter.exe" --test-session
```

Modified builds are your own builds, not official release binaries. Redistribution remains subject to the applicable third-party license terms. / 改変版は利用者自身の構築物であり、正式配布版とは区別します。再配布には各第三者ライセンス条件が適用されます。
