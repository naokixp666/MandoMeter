# Third-party notices / 第三者ライセンス通知

**DRAFT — not a release notice set / 配布前の作業版。一般配布用ではない。**

MandoMeter's own code, documentation and original icon are licensed under MIT to the extent the author can grant those rights. Third-party components retain their respective licenses. See LICENSE.

MandoMeter は Qt 6 / PySide6 / Shiboken6 を使用します。これらの LGPL 対象部分については GNU Lesser General Public License version 3 の条件で配布する方針です。実際の各モジュール・プラグインのライセンスは配布前に確定します。
MandoMeter uses Qt 6, PySide6 and Shiboken6. The intended license for their LGPL-covered components is GNU LGPL version 3, subject to verification of each shipped module and plugin.

GNU GPLv3 and LGPLv3 full texts / ライセンス全文:
- [LGPL-3.0](licenses/qt-6.11.3/LGPL-3.0.txt)
- [GPL-3.0](licenses/qt-6.11.3/GPL-3.0.txt)

The LGPL permits modification of the covered libraries and reverse engineering for debugging such modifications. MandoMeter imposes no additional restriction on these rights.
LGPL 対象ライブラリの改変と、その改変のデバッグに必要なリバースエンジニアリングを制限しません。

## Preliminary inventory / 暫定部品一覧

- [Original runtime candidate notices / 実行時候補の原文](licenses/runtime-candidates/)
- [Rust dependency notices / Rust 依存部品の通知原文](licenses/rust-candidates/README.md)
- [OpenSSL 3.5.9](licenses/runtime-candidates/openssl-3.5.9/LICENSE.txt) / [OpenSSL 4.0.3](licenses/runtime-candidates/openssl-4.0.3/LICENSE.txt)
- [Build tool notices / ビルドツールの原文](licenses/build-tools/)

These are original notices and upstream SBOMs collected for review. They do not establish the contents of the final EXE.
これは監査用の原文・上流 SBOM の収集結果であり、最終 EXE に実際に含まれる部品を確定したものではありません。

## Qt embedded third-party components / Qt 内部の第三者部品

- [Qt 6.11.3 embedded component inventory, copyrights and original licenses / Qt 内部部品の候補一覧・著作権表示・ライセンス原文](licenses/qt-6.11.3/embedded-candidates/README.md)

The working inventory covers 41 attribution records from Qt Base and PySide6/Shiboken6, including optional code in the retained modules. The 69 original files have been preserved byte-for-byte. This is a conservative candidate set, not a verified SBOM of the exact shipped binaries.

最小構成の QtBase と PySide6/Shiboken6 について、任意機能を含む41件の attribution レコードを候補として整理し、著作権表示と原文69ファイルを保存した。配布するバイナリの正確な SBOM ではなく、最終照合前の候補集合である。

This software is based in part on the work of the FreeType Team. See the original FreeType Project License and related notices in the linked inventory.
本ソフトウェアは FreeType Team の成果に一部基づいている。FreeType Project License 原文および関連通知は上記一覧を参照。

### Apache Tika MIME definitions / MIME 形式定義の追加通知

- [Supplemental notices: Apache Tika, IPTC (2010), PRONOM / 追加通知・許諾文](licenses/qt-6.11.3/supplemental-notices/README.md)

Qt Core incorporates MIME type definitions adapted from Apache Tika. The accompanying attribution excerpts preserve the Apache Tika and IPTC copyright notices and PRONOM provenance. PRONOM-derived information is licensed under the Open Government Licence v3.0; the IPTC 2010 license is retained conservatively pending final scope verification. These notices do not indicate that the Tika Java application or its unrelated dependencies are distributed.
Qt Core の MIME 形式定義に関する Apache Tika・IPTC の著作権表示、PRONOM の出所表示と OGL v3.0 を追加した。IPTC の2010年版許諾文は適用範囲を最終確認するまで保守的に収録する。Tika 本体や無関係な Java 依存部品の同梱を意味しない。

Contains public sector information licensed under the Open Government Licence v3.0 (PRONOM Technical Registry, The National Archives, UK).
https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

## Corresponding source and rebuild / 対応ソースと再ビルド

Release pending. The final notice must identify the exact distributed version, the distributor-controlled corresponding source download location, the application source and build tools, and the tested procedure to rebuild with modified LGPL components. No source-hosting promise or public download URL is in effect yet.
公開前に、配布版に対応したソースの提供先（配布者管理下）、アプリのソース、必要なツール、改変した LGPL ライブラリで再ビルド・実行する検証済み手順を確定します。現時点で公開 URL やソース提供の実施を保証するものではありません。

[Rebuild guide / 改変ライブラリでの再ビルド手順](REBUILD.md) — pre-release draft / 公開前草案。
