# Rust dependency notices / Rust 依存部品の通知原文

Scope: conservative notices for the three wheel-supplied Rust SBOMs (cryptography 50.0.2, pydantic-core 2.50.5, rpds-py 2026.9.1). All 146 unique registry crate archives matched their SBOM SHA-256. Notices collected for 145; r-efi is excluded from the Windows AMD64 runtime scope for the documented UEFI-only dependency condition. Build-only and other-platform candidates may be included conservatively. This is not a binary linkage inventory.

公式配布アーカイブ146件の SHA-256 が SBOM と一致。145件の通知原文を収録し、r-efi は UEFI 専用依存のため Windows AMD64 の実行時対象外と判断した。ビルド専用・別プラットフォームの候補も保守的に含める。

[Manifest: source URLs, SHA-256, SBOM references and exception evidence](manifest.json). The seven cryptography workspace entries refer to the existing [cryptography notices](../runtime-candidates/cryptography-50.0.2/licenses/). For wit-bindgen-rt the notices come from the matching upstream commit, verified against Git blob IDs. No blanket license choice is implied.

| Crate | Declared license | Original notices |
|---|---|---|
| ahash 0.8.12 | MIT OR Apache-2.0 | [LICENSE-APACHE](ahash-0.8.12/LICENSE-APACHE), [LICENSE-MIT](ahash-0.8.12/LICENSE-MIT) |
| aho-corasick 1.1.3 | Unlicense OR MIT | [COPYING](aho-corasick-1.1.3/COPYING), [LICENSE-MIT](aho-corasick-1.1.3/LICENSE-MIT), [UNLICENSE](aho-corasick-1.1.3/UNLICENSE) |
| archery 1.2.3 | MIT | [LICENSE.md](archery-1.2.3/LICENSE.md) |
| arrayvec 0.7.8 | MIT OR Apache-2.0 | [LICENSE-APACHE](arrayvec-0.7.8/LICENSE-APACHE), [LICENSE-MIT](arrayvec-0.7.8/LICENSE-MIT) |
| asn1 0.24.1 | BSD-3-Clause | [LICENSE](asn1-0.24.1/LICENSE) |
| asn1_derive 0.24.1 | BSD-3-Clause | [LICENSE](asn1_derive-0.24.1/LICENSE) |
| autocfg 1.3.0 | Apache-2.0 OR MIT | [LICENSE-APACHE](autocfg-1.3.0/LICENSE-APACHE), [LICENSE-MIT](autocfg-1.3.0/LICENSE-MIT) |
| base64 0.23.0 | MIT OR Apache-2.0 | [LICENSE-APACHE](base64-0.23.0/LICENSE-APACHE), [LICENSE-MIT](base64-0.23.0/LICENSE-MIT) |
| base64 0.23.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](base64-0.23.1/LICENSE-APACHE), [LICENSE-MIT](base64-0.23.1/LICENSE-MIT) |
| bitflags 2.13.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](bitflags-2.13.1/LICENSE-APACHE), [LICENSE-MIT](bitflags-2.13.1/LICENSE-MIT) |
| bitflags 2.9.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](bitflags-2.9.1/LICENSE-APACHE), [LICENSE-MIT](bitflags-2.9.1/LICENSE-MIT) |
| bitvec 1.0.1 | MIT | [LICENSE.txt](bitvec-1.0.1/LICENSE.txt) |
| bumpalo 3.19.0 | MIT OR Apache-2.0 | [LICENSE-APACHE](bumpalo-3.19.0/LICENSE-APACHE), [LICENSE-MIT](bumpalo-3.19.0/LICENSE-MIT) |
| cc 1.4.0 | MIT OR Apache-2.0 | [LICENSE-APACHE](cc-1.4.0/LICENSE-APACHE), [LICENSE-MIT](cc-1.4.0/LICENSE-MIT) |
| cfg-if 1.0.0 | MIT/Apache-2.0 | [LICENSE-APACHE](cfg-if-1.0.0/LICENSE-APACHE), [LICENSE-MIT](cfg-if-1.0.0/LICENSE-MIT) |
| cfg-if 1.0.4 | MIT OR Apache-2.0 | [LICENSE-APACHE](cfg-if-1.0.4/LICENSE-APACHE), [LICENSE-MIT](cfg-if-1.0.4/LICENSE-MIT) |
| displaydoc 0.2.5 | MIT OR Apache-2.0 | [LICENSE-APACHE](displaydoc-0.2.5/LICENSE-APACHE), [LICENSE-MIT](displaydoc-0.2.5/LICENSE-MIT) |
| enum_dispatch 0.3.13 | MIT OR Apache-2.0 | [LICENSE](enum_dispatch-0.3.13/LICENSE) |
| equivalent 1.0.3 | Apache-2.0 OR MIT | [LICENSE-APACHE](equivalent-1.0.3/LICENSE-APACHE), [LICENSE-MIT](equivalent-1.0.3/LICENSE-MIT) |
| find-msvc-tools 0.1.9 | MIT OR Apache-2.0 | [LICENSE-APACHE](find-msvc-tools-0.1.9/LICENSE-APACHE), [LICENSE-MIT](find-msvc-tools-0.1.9/LICENSE-MIT) |
| foldhash 0.2.0 | Zlib | [LICENSE](foldhash-0.2.0/LICENSE) |
| foreign-types 0.3.2 | MIT/Apache-2.0 | [LICENSE-APACHE](foreign-types-0.3.2/LICENSE-APACHE), [LICENSE-MIT](foreign-types-0.3.2/LICENSE-MIT) |
| foreign-types-shared 0.1.1 | MIT/Apache-2.0 | [LICENSE-APACHE](foreign-types-shared-0.1.1/LICENSE-APACHE), [LICENSE-MIT](foreign-types-shared-0.1.1/LICENSE-MIT) |
| form_urlencoded 1.2.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](form_urlencoded-1.2.2/LICENSE-APACHE), [LICENSE-MIT](form_urlencoded-1.2.2/LICENSE-MIT) |
| funty 2.0.0 | MIT | [LICENSE.txt](funty-2.0.0/LICENSE.txt) |
| getrandom 0.3.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](getrandom-0.3.3/LICENSE-APACHE), [LICENSE-MIT](getrandom-0.3.3/LICENSE-MIT) |
| hashbrown 0.17.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](hashbrown-0.17.1/LICENSE-APACHE), [LICENSE-MIT](hashbrown-0.17.1/LICENSE-MIT) |
| heck 0.5.0 | MIT OR Apache-2.0 | [LICENSE-APACHE](heck-0.5.0/LICENSE-APACHE), [LICENSE-MIT](heck-0.5.0/LICENSE-MIT) |
| hex 0.4.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](hex-0.4.3/LICENSE-APACHE), [LICENSE-MIT](hex-0.4.3/LICENSE-MIT) |
| icu_collections 1.5.0 | Unicode-3.0 | [LICENSE](icu_collections-1.5.0/LICENSE) |
| icu_locid 1.5.0 | Unicode-3.0 | [LICENSE](icu_locid-1.5.0/LICENSE) |
| icu_locid_transform 1.5.0 | Unicode-3.0 | [LICENSE](icu_locid_transform-1.5.0/LICENSE) |
| icu_locid_transform_data 1.5.0 | Unicode-3.0 | [LICENSE](icu_locid_transform_data-1.5.0/LICENSE) |
| icu_normalizer 1.5.0 | Unicode-3.0 | [LICENSE](icu_normalizer-1.5.0/LICENSE) |
| icu_normalizer_data 1.5.0 | Unicode-3.0 | [LICENSE](icu_normalizer_data-1.5.0/LICENSE) |
| icu_properties 1.5.1 | Unicode-3.0 | [LICENSE](icu_properties-1.5.1/LICENSE) |
| icu_properties_data 1.5.0 | Unicode-3.0 | [LICENSE](icu_properties_data-1.5.0/LICENSE) |
| icu_provider 1.5.0 | Unicode-3.0 | [LICENSE](icu_provider-1.5.0/LICENSE) |
| icu_provider_macros 1.5.0 | Unicode-3.0 | [LICENSE](icu_provider_macros-1.5.0/LICENSE) |
| idna 1.1.0 | MIT OR Apache-2.0 | [LICENSE-APACHE](idna-1.1.0/LICENSE-APACHE), [LICENSE-MIT](idna-1.1.0/LICENSE-MIT) |
| idna_adapter 1.2.0 | Apache-2.0 OR MIT | [LICENSE-APACHE](idna_adapter-1.2.0/LICENSE-APACHE), [LICENSE-MIT](idna_adapter-1.2.0/LICENSE-MIT) |
| indexmap 2.14.0 | Apache-2.0 OR MIT | [LICENSE-APACHE](indexmap-2.14.0/LICENSE-APACHE), [LICENSE-MIT](indexmap-2.14.0/LICENSE-MIT) |
| itoa 1.0.11 | MIT OR Apache-2.0 | [LICENSE-APACHE](itoa-1.0.11/LICENSE-APACHE), [LICENSE-MIT](itoa-1.0.11/LICENSE-MIT) |
| itoa 1.0.18 | MIT OR Apache-2.0 | [LICENSE-APACHE](itoa-1.0.18/LICENSE-APACHE), [LICENSE-MIT](itoa-1.0.18/LICENSE-MIT) |
| jiter 0.19.0 | MIT | [LICENSE](jiter-0.19.0/LICENSE) |
| js-sys 0.3.77 | MIT OR Apache-2.0 | [LICENSE-APACHE](js-sys-0.3.77/LICENSE-APACHE), [LICENSE-MIT](js-sys-0.3.77/LICENSE-MIT) |
| lexical-parse-float 1.0.6 | MIT/Apache-2.0 | [LICENSE-APACHE](lexical-parse-float-1.0.6/LICENSE-APACHE), [LICENSE-MIT](lexical-parse-float-1.0.6/LICENSE-MIT), [LICENSE.md](lexical-parse-float-1.0.6/LICENSE.md) |
| lexical-parse-integer 1.0.6 | MIT/Apache-2.0 | [LICENSE-APACHE](lexical-parse-integer-1.0.6/LICENSE-APACHE), [LICENSE-MIT](lexical-parse-integer-1.0.6/LICENSE-MIT), [LICENSE.md](lexical-parse-integer-1.0.6/LICENSE.md) |
| lexical-util 1.0.7 | MIT/Apache-2.0 | [LICENSE-APACHE](lexical-util-1.0.7/LICENSE-APACHE), [LICENSE-MIT](lexical-util-1.0.7/LICENSE-MIT) |
| libc 0.2.177 | MIT OR Apache-2.0 | [LICENSE-APACHE](libc-0.2.177/LICENSE-APACHE), [LICENSE-MIT](libc-0.2.177/LICENSE-MIT) |
| libc 0.2.185 | MIT OR Apache-2.0 | [LICENSE-APACHE](libc-0.2.185/LICENSE-APACHE), [LICENSE-MIT](libc-0.2.185/LICENSE-MIT) |
| libc 0.2.189 | MIT OR Apache-2.0 | [LICENSE-APACHE](libc-0.2.189/LICENSE-APACHE), [LICENSE-MIT](libc-0.2.189/LICENSE-MIT) |
| litemap 0.7.3 | Unicode-3.0 | [LICENSE](litemap-0.7.3/LICENSE) |
| log 0.4.27 | MIT OR Apache-2.0 | [LICENSE-APACHE](log-0.4.27/LICENSE-APACHE), [LICENSE-MIT](log-0.4.27/LICENSE-MIT) |
| lru 0.18.5 | MIT | [LICENSE](lru-0.18.5/LICENSE) |
| memchr 2.7.4 | Unlicense OR MIT | [COPYING](memchr-2.7.4/COPYING), [LICENSE-MIT](memchr-2.7.4/LICENSE-MIT), [UNLICENSE](memchr-2.7.4/UNLICENSE) |
| num-bigint 0.4.6 | MIT OR Apache-2.0 | [LICENSE-APACHE](num-bigint-0.4.6/LICENSE-APACHE), [LICENSE-MIT](num-bigint-0.4.6/LICENSE-MIT) |
| num-integer 0.1.46 | MIT OR Apache-2.0 | [LICENSE-APACHE](num-integer-0.1.46/LICENSE-APACHE), [LICENSE-MIT](num-integer-0.1.46/LICENSE-MIT) |
| num-traits 0.2.19 | MIT OR Apache-2.0 | [LICENSE-APACHE](num-traits-0.2.19/LICENSE-APACHE), [LICENSE-MIT](num-traits-0.2.19/LICENSE-MIT) |
| once_cell 1.21.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](once_cell-1.21.3/LICENSE-APACHE), [LICENSE-MIT](once_cell-1.21.3/LICENSE-MIT) |
| once_cell 1.21.4 | MIT OR Apache-2.0 | [LICENSE-APACHE](once_cell-1.21.4/LICENSE-APACHE), [LICENSE-MIT](once_cell-1.21.4/LICENSE-MIT) |
| openssl 0.10.81 | Apache-2.0 | [LICENSE](openssl-0.10.81/LICENSE), [LICENSE-APACHE](openssl-0.10.81/LICENSE-APACHE) |
| openssl-macros 0.1.1 | MIT/Apache-2.0 | [LICENSE-APACHE](openssl-macros-0.1.1/LICENSE-APACHE), [LICENSE-MIT](openssl-macros-0.1.1/LICENSE-MIT) |
| openssl-sys 0.9.117 | MIT | [LICENSE-MIT](openssl-sys-0.9.117/LICENSE-MIT) |
| pem 4.0.0 | MIT | [LICENSE.md](pem-4.0.0/LICENSE.md) |
| percent-encoding 2.3.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](percent-encoding-2.3.2/LICENSE-APACHE), [LICENSE-MIT](percent-encoding-2.3.2/LICENSE-MIT) |
| pkg-config 0.3.33 | MIT OR Apache-2.0 | [LICENSE-APACHE](pkg-config-0.3.33/LICENSE-APACHE), [LICENSE-MIT](pkg-config-0.3.33/LICENSE-MIT) |
| portable-atomic 1.14.0 | Apache-2.0 OR MIT | [LICENSE-APACHE](portable-atomic-1.14.0/LICENSE-APACHE), [LICENSE-MIT](portable-atomic-1.14.0/LICENSE-MIT) |
| portable-atomic 1.6.0 | Apache-2.0 OR MIT | [LICENSE-APACHE](portable-atomic-1.6.0/LICENSE-APACHE), [LICENSE-MIT](portable-atomic-1.6.0/LICENSE-MIT) |
| proc-macro2 1.0.103 | MIT OR Apache-2.0 | [LICENSE-APACHE](proc-macro2-1.0.103/LICENSE-APACHE), [LICENSE-MIT](proc-macro2-1.0.103/LICENSE-MIT) |
| proc-macro2 1.0.107 | MIT OR Apache-2.0 | [LICENSE-APACHE](proc-macro2-1.0.107/LICENSE-APACHE), [LICENSE-MIT](proc-macro2-1.0.107/LICENSE-MIT) |
| pyo3 0.29.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-0.29.2/LICENSE-APACHE), [LICENSE-MIT](pyo3-0.29.2/LICENSE-MIT) |
| pyo3 0.29.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-0.29.3/LICENSE-APACHE), [LICENSE-MIT](pyo3-0.29.3/LICENSE-MIT) |
| pyo3 0.30.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-0.30.1/LICENSE-APACHE), [LICENSE-MIT](pyo3-0.30.1/LICENSE-MIT) |
| pyo3-build-config 0.29.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-build-config-0.29.2/LICENSE-APACHE), [LICENSE-MIT](pyo3-build-config-0.29.2/LICENSE-MIT) |
| pyo3-build-config 0.29.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-build-config-0.29.3/LICENSE-APACHE), [LICENSE-MIT](pyo3-build-config-0.29.3/LICENSE-MIT) |
| pyo3-build-config 0.30.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-build-config-0.30.1/LICENSE-APACHE), [LICENSE-MIT](pyo3-build-config-0.30.1/LICENSE-MIT) |
| pyo3-ffi 0.29.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-ffi-0.29.2/LICENSE-APACHE), [LICENSE-MIT](pyo3-ffi-0.29.2/LICENSE-MIT) |
| pyo3-ffi 0.29.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-ffi-0.29.3/LICENSE-APACHE), [LICENSE-MIT](pyo3-ffi-0.29.3/LICENSE-MIT) |
| pyo3-ffi 0.30.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-ffi-0.30.1/LICENSE-APACHE), [LICENSE-MIT](pyo3-ffi-0.30.1/LICENSE-MIT) |
| pyo3-macros 0.29.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-macros-0.29.2/LICENSE-APACHE), [LICENSE-MIT](pyo3-macros-0.29.2/LICENSE-MIT) |
| pyo3-macros 0.29.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-macros-0.29.3/LICENSE-APACHE), [LICENSE-MIT](pyo3-macros-0.29.3/LICENSE-MIT) |
| pyo3-macros 0.30.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-macros-0.30.1/LICENSE-APACHE), [LICENSE-MIT](pyo3-macros-0.30.1/LICENSE-MIT) |
| pyo3-macros-backend 0.29.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-macros-backend-0.29.2/LICENSE-APACHE), [LICENSE-MIT](pyo3-macros-backend-0.29.2/LICENSE-MIT) |
| pyo3-macros-backend 0.29.3 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-macros-backend-0.29.3/LICENSE-APACHE), [LICENSE-MIT](pyo3-macros-backend-0.29.3/LICENSE-MIT) |
| pyo3-macros-backend 0.30.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](pyo3-macros-backend-0.30.1/LICENSE-APACHE), [LICENSE-MIT](pyo3-macros-backend-0.30.1/LICENSE-MIT) |
| quote 1.0.42 | MIT OR Apache-2.0 | [LICENSE-APACHE](quote-1.0.42/LICENSE-APACHE), [LICENSE-MIT](quote-1.0.42/LICENSE-MIT) |
| quote 1.0.44 | MIT OR Apache-2.0 | [LICENSE-APACHE](quote-1.0.44/LICENSE-APACHE), [LICENSE-MIT](quote-1.0.44/LICENSE-MIT) |
| quote 1.0.47 | MIT OR Apache-2.0 | [LICENSE-APACHE](quote-1.0.47/LICENSE-APACHE), [LICENSE-MIT](quote-1.0.47/LICENSE-MIT) |
| r-efi 5.2.0 | MIT OR Apache-2.0 OR LGPL-2.1-or-later | [AUTHORS](r-efi-5.2.0/AUTHORS) (UEFI only; excluded) |
| radium 0.7.0 | MIT | [LICENSE.txt](radium-0.7.0/LICENSE.txt) |
| regex 1.13.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](regex-1.13.1/LICENSE-APACHE), [LICENSE-MIT](regex-1.13.1/LICENSE-MIT) |
| regex-automata 0.4.18 | MIT OR Apache-2.0 | [LICENSE-APACHE](regex-automata-0.4.18/LICENSE-APACHE), [LICENSE-MIT](regex-automata-0.4.18/LICENSE-MIT) |
| regex-syntax 0.8.11 | MIT OR Apache-2.0 | [LICENSE-APACHE](regex-syntax-0.8.11/LICENSE-APACHE), [LICENSE-MIT](regex-syntax-0.8.11/LICENSE-MIT) |
| rpds 1.2.1 | MIT | [LICENSE.md](rpds-1.2.1/LICENSE.md) |
| self_cell 1.3.0 | Apache-2.0 OR GPL-2.0-only | [LICENSE-APACHE](self_cell-1.3.0/LICENSE-APACHE), [LICENSE-GPLv2](self_cell-1.3.0/LICENSE-GPLv2) |
| serde 1.0.229 | MIT OR Apache-2.0 | [LICENSE-APACHE](serde-1.0.229/LICENSE-APACHE), [LICENSE-MIT](serde-1.0.229/LICENSE-MIT) |
| serde_core 1.0.229 | MIT OR Apache-2.0 | [LICENSE-APACHE](serde_core-1.0.229/LICENSE-APACHE), [LICENSE-MIT](serde_core-1.0.229/LICENSE-MIT) |
| serde_derive 1.0.229 | MIT OR Apache-2.0 | [LICENSE-APACHE](serde_derive-1.0.229/LICENSE-APACHE), [LICENSE-MIT](serde_derive-1.0.229/LICENSE-MIT) |
| serde_json 1.0.151 | MIT OR Apache-2.0 | [LICENSE-APACHE](serde_json-1.0.151/LICENSE-APACHE), [LICENSE-MIT](serde_json-1.0.151/LICENSE-MIT) |
| shlex 2.0.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](shlex-2.0.1/LICENSE-APACHE), [LICENSE-MIT](shlex-2.0.1/LICENSE-MIT) |
| smallvec 1.15.1 | MIT OR Apache-2.0 | [LICENSE-APACHE](smallvec-1.15.1/LICENSE-APACHE), [LICENSE-MIT](smallvec-1.15.1/LICENSE-MIT) |
| smallvec 1.16.2 | MIT OR Apache-2.0 | [LICENSE-APACHE](smallvec-1.16.2/LICENSE-APACHE), [LICENSE-MIT](smallvec-1.16.2/LICENSE-MIT) |
| speedate 0.18.0 | MIT | [LICENSE](speedate-0.18.0/LICENSE) |
| stable_deref_trait 1.2.0 | MIT/Apache-2.0 | [LICENSE-APACHE](stable_deref_trait-1.2.0/LICENSE-APACHE), [LICENSE-MIT](stable_deref_trait-1.2.0/LICENSE-MIT) |
| strum 0.28.0 | MIT | [LICENSE](strum-0.28.0/LICENSE) |
| strum_macros 0.28.0 | MIT | [LICENSE](strum_macros-0.28.0/LICENSE) |
| syn 2.0.111 | MIT OR Apache-2.0 | [LICENSE-APACHE](syn-2.0.111/LICENSE-APACHE), [LICENSE-MIT](syn-2.0.111/LICENSE-MIT) |
| syn 2.0.119 | MIT OR Apache-2.0 | [LICENSE-APACHE](syn-2.0.119/LICENSE-APACHE), [LICENSE-MIT](syn-2.0.119/LICENSE-MIT) |
| syn 2.0.82 | MIT OR Apache-2.0 | [LICENSE-APACHE](syn-2.0.82/LICENSE-APACHE), [LICENSE-MIT](syn-2.0.82/LICENSE-MIT) |
| syn 3.0.6 | MIT OR Apache-2.0 | [LICENSE-APACHE](syn-3.0.6/LICENSE-APACHE), [LICENSE-MIT](syn-3.0.6/LICENSE-MIT) |
| synstructure 0.13.1 | MIT | [LICENSE](synstructure-0.13.1/LICENSE) |
| tap 1.0.1 | MIT | [LICENSE.txt](tap-1.0.1/LICENSE.txt) |
| target-lexicon 0.13.3 | Apache-2.0 WITH LLVM-exception | [LICENSE](target-lexicon-0.13.3/LICENSE) |
| target-lexicon 0.13.4 | Apache-2.0 WITH LLVM-exception | [LICENSE](target-lexicon-0.13.4/LICENSE) |
| target-lexicon 0.13.5 | Apache-2.0 WITH LLVM-exception | [LICENSE](target-lexicon-0.13.5/LICENSE) |
| tinystr 0.7.6 | Unicode-3.0 | [LICENSE](tinystr-0.7.6/LICENSE) |
| triomphe 0.1.16 | MIT OR Apache-2.0 | [LICENSE-APACHE](triomphe-0.1.16/LICENSE-APACHE), [LICENSE-MIT](triomphe-0.1.16/LICENSE-MIT) |
| unicode-ident 1.0.12 | (MIT OR Apache-2.0) AND Unicode-DFS-2016 | [LICENSE-APACHE](unicode-ident-1.0.12/LICENSE-APACHE), [LICENSE-MIT](unicode-ident-1.0.12/LICENSE-MIT), [LICENSE-UNICODE](unicode-ident-1.0.12/LICENSE-UNICODE) |
| unicode-ident 1.0.22 | (MIT OR Apache-2.0) AND Unicode-3.0 | [LICENSE-APACHE](unicode-ident-1.0.22/LICENSE-APACHE), [LICENSE-MIT](unicode-ident-1.0.22/LICENSE-MIT), [LICENSE-UNICODE](unicode-ident-1.0.22/LICENSE-UNICODE) |
| unicode-ident 1.0.24 | (MIT OR Apache-2.0) AND Unicode-3.0 | [LICENSE-APACHE](unicode-ident-1.0.24/LICENSE-APACHE), [LICENSE-MIT](unicode-ident-1.0.24/LICENSE-MIT), [LICENSE-UNICODE](unicode-ident-1.0.24/LICENSE-UNICODE) |
| url 2.5.8 | MIT OR Apache-2.0 | [LICENSE-APACHE](url-2.5.8/LICENSE-APACHE), [LICENSE-MIT](url-2.5.8/LICENSE-MIT) |
| utf16_iter 1.0.5 | Apache-2.0 OR MIT | [COPYRIGHT](utf16_iter-1.0.5/COPYRIGHT), [LICENSE-APACHE](utf16_iter-1.0.5/LICENSE-APACHE), [LICENSE-MIT](utf16_iter-1.0.5/LICENSE-MIT) |
| utf8_iter 1.0.4 | Apache-2.0 OR MIT | [COPYRIGHT](utf8_iter-1.0.4/COPYRIGHT), [LICENSE-APACHE](utf8_iter-1.0.4/LICENSE-APACHE), [LICENSE-MIT](utf8_iter-1.0.4/LICENSE-MIT) |
| uuid 1.23.4 | Apache-2.0 OR MIT | [LICENSE-APACHE](uuid-1.23.4/LICENSE-APACHE), [LICENSE-MIT](uuid-1.23.4/LICENSE-MIT) |
| vcpkg 0.2.15 | MIT/Apache-2.0 | [LICENSE-APACHE](vcpkg-0.2.15/LICENSE-APACHE), [LICENSE-MIT](vcpkg-0.2.15/LICENSE-MIT) |
| version_check 0.9.5 | MIT/Apache-2.0 | [LICENSE-APACHE](version_check-0.9.5/LICENSE-APACHE), [LICENSE-MIT](version_check-0.9.5/LICENSE-MIT) |
| wasi 0.14.2+wasi-0.2.4 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | [LICENSE-APACHE](wasi-0.14.2%2Bwasi-0.2.4/LICENSE-APACHE), [LICENSE-Apache-2.0_WITH_LLVM-exception](wasi-0.14.2%2Bwasi-0.2.4/LICENSE-Apache-2.0_WITH_LLVM-exception), [LICENSE-MIT](wasi-0.14.2%2Bwasi-0.2.4/LICENSE-MIT) |
| wasm-bindgen 0.2.100 | MIT OR Apache-2.0 | [LICENSE-APACHE](wasm-bindgen-0.2.100/LICENSE-APACHE), [LICENSE-MIT](wasm-bindgen-0.2.100/LICENSE-MIT) |
| wasm-bindgen-backend 0.2.100 | MIT OR Apache-2.0 | [LICENSE-APACHE](wasm-bindgen-backend-0.2.100/LICENSE-APACHE), [LICENSE-MIT](wasm-bindgen-backend-0.2.100/LICENSE-MIT) |
| wasm-bindgen-macro 0.2.100 | MIT OR Apache-2.0 | [LICENSE-APACHE](wasm-bindgen-macro-0.2.100/LICENSE-APACHE), [LICENSE-MIT](wasm-bindgen-macro-0.2.100/LICENSE-MIT) |
| wasm-bindgen-macro-support 0.2.100 | MIT OR Apache-2.0 | [LICENSE-APACHE](wasm-bindgen-macro-support-0.2.100/LICENSE-APACHE), [LICENSE-MIT](wasm-bindgen-macro-support-0.2.100/LICENSE-MIT) |
| wasm-bindgen-shared 0.2.100 | MIT OR Apache-2.0 | [LICENSE-APACHE](wasm-bindgen-shared-0.2.100/LICENSE-APACHE), [LICENSE-MIT](wasm-bindgen-shared-0.2.100/LICENSE-MIT) |
| wit-bindgen-rt 0.39.0 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | [LICENSE-APACHE](wit-bindgen-rt-0.39.0/LICENSE-APACHE), [LICENSE-Apache-2.0_WITH_LLVM-exception](wit-bindgen-rt-0.39.0/LICENSE-Apache-2.0_WITH_LLVM-exception), [LICENSE-MIT](wit-bindgen-rt-0.39.0/LICENSE-MIT) |
| write16 1.0.0 | Apache-2.0 OR MIT | [COPYRIGHT](write16-1.0.0/COPYRIGHT), [LICENSE-APACHE](write16-1.0.0/LICENSE-APACHE), [LICENSE-MIT](write16-1.0.0/LICENSE-MIT) |
| writeable 0.5.5 | Unicode-3.0 | [LICENSE](writeable-0.5.5/LICENSE) |
| wyz 0.5.1 | MIT | [LICENSE.txt](wyz-0.5.1/LICENSE.txt) |
| yoke 0.7.4 | Unicode-3.0 | [LICENSE](yoke-0.7.4/LICENSE) |
| yoke-derive 0.7.4 | Unicode-3.0 | [LICENSE](yoke-derive-0.7.4/LICENSE) |
| zerocopy 0.8.25 | BSD-2-Clause OR Apache-2.0 OR MIT | [LICENSE-APACHE](zerocopy-0.8.25/LICENSE-APACHE), [LICENSE-BSD](zerocopy-0.8.25/LICENSE-BSD), [LICENSE-MIT](zerocopy-0.8.25/LICENSE-MIT) |
| zerocopy-derive 0.8.25 | BSD-2-Clause OR Apache-2.0 OR MIT | [LICENSE-APACHE](zerocopy-derive-0.8.25/LICENSE-APACHE), [LICENSE-BSD](zerocopy-derive-0.8.25/LICENSE-BSD), [LICENSE-MIT](zerocopy-derive-0.8.25/LICENSE-MIT) |
| zerofrom 0.1.4 | Unicode-3.0 | [LICENSE](zerofrom-0.1.4/LICENSE) |
| zerofrom-derive 0.1.4 | Unicode-3.0 | [LICENSE](zerofrom-derive-0.1.4/LICENSE) |
| zerovec 0.10.4 | Unicode-3.0 | [LICENSE](zerovec-0.10.4/LICENSE) |
| zerovec-derive 0.10.3 | Unicode-3.0 | [LICENSE](zerovec-derive-0.10.3/LICENSE) |
| zmij 1.0.6 | MIT | [LICENSE-MIT](zmij-1.0.6/LICENSE-MIT) |
