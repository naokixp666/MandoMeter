# Supplemental notices for Qt 6.11.3 MIME type data

Draft release material; subject to the final binary inventory. Qt Core uses Apache Tika MIME type definitions. These notices supplement the original Qt attribution and Apache-2.0 license in the [embedded component inventory](../embedded-candidates/README.md). They do not imply that Apache Tika's Java parsers, server, or other dependencies are shipped.

## Attribution

- [Apache Tika NOTICE excerpt](Apache-Tika-NOTICE-excerpt.txt): upstream Apache attribution, IPTC Photo Metadata copyright, and PRONOM data provenance.
- [IPTC 2010 Specifications License excerpt](IPTC-2010-Specifications-License-excerpt.txt): the complete 16-clause agreement for the July 2010 material as reproduced in Tika's upstream LICENSE. Included conservatively; the exact subset of IPTC material in Qt's MIME definitions is not established. Do not substitute the license of a later IPTC standard.
- [Open Government Licence v3.0](OGL-UK-3.0.txt): applies to PRONOM-derived information, not to MandoMeter as a whole.

PRONOM Technical Registry, The National Archives (UK): https://pronom.nationalarchives.gov.uk/
Contains public sector information licensed under the Open Government Licence v3.0.
https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

No endorsement by Apache, IPTC or The National Archives is implied.

## Provenance

Tika revision specified by Qt 6.11.3: c29724782854bb5a319f4a1940d0828a58ace3f9.
- https://github.com/apache/tika/blob/c29724782854bb5a319f4a1940d0828a58ace3f9/NOTICE.txt — full upstream SHA-256 4cd09bac8d81bd34decf6b95fb23d42fc9b3d6b653ec4be8ef44674b692c97cd. Excerpt consists of original lines 1–6 and 17–21 (one-based).
- https://github.com/apache/tika/blob/c29724782854bb5a319f4a1940d0828a58ace3f9/LICENSE.txt — full upstream SHA-256 ad5f4c4d0d4a04ac264ee55539191e1d36eb5d43ff63bbfc2cf97d541dc7ce8c. IPTC excerpt consists of original lines 306–326 (one-based).
- https://github.com/spdx/license-list-data/blob/v3.27.0/text/OGL-UK-3.0.txt — original SPDX plain text, not an official HTML capture. The main text from “You are encouraged” through the Open Definition compliance statement was compared with the official UK page after removing whitespace; exact match.

The extracted passages preserve upstream bytes and are explicitly identified as excerpts. Full upstream files were retained separately for audit. The [SHA-256 list](SHA256SUMS.txt) covers these three text files. Unrelated Tika Java components are not included in these extracts. Recheck scope and inclusion before distribution.
