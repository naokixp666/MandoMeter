# Qt 6.11.3 embedded third-party notice candidates

Working inventory for the minimal Windows AMD64 EXE (9c3265f). Not an exact binary SBOM or a final release notice set.
All upstream attribution and license files listed below were copied byte-for-byte from the two verified official source archives. SHA256SUMS.txt records their hashes.
The candidate list includes optional features of retained modules even when MandoMeter does not invoke them. Binary strings are supporting evidence only, not proof of complete compiled contents.

Attribution records examined: 94; retained candidates: 41; excluded from binary candidate list: 53; original files: 69; original bytes: 182457.

## Candidate index

| Component | Version in upstream attribution | Qt module | License ID (upstream) | Evidence |
|---|---|---|---|---|
| D3D12 Memory Allocator | f128d39b7a95b4235bd228d231646278dc6c24b2 | qtgui | MIT | Qt6Gui.dll: D3D12MA string |
| Vulkan Memory Allocator | 3.2.1 | qtgui | MIT | Retained module / source attribution; build configuration unconfirmed |
| BLAKE2 (reference implementation) | ed1974ea83433eba7b2d95c5dcd9ac33cb847913 | qtcore | CC0-1.0 OR Apache-2.0 | Retained module / source attribution; build configuration unconfirmed |
| Efficient Binary-Decimal and Decimal-Binary Conversion Routines for IEEE Doubles | 3.4.0 | qtcore | BSD-3-Clause | Retained module / source attribution; build configuration unconfirmed |
| Easing Equations by Robert Penner | not stated | qtcore | BSD-3-Clause | Retained module / source attribution; build configuration unconfirmed |
| Emoji Segmenter | 0.4.0 | qtgui | Apache-2.0 | Retained module / source attribution; build configuration unconfirmed |
| Freetype 2 | 2.15.0 | qtgui | FTL OR GPL-2.0-only | Qt6Gui.dll / qwindows.dll: FreeType string |
| Freetype 2 - zlib | not stated | qtgui | Zlib | Retained module / source attribution; build configuration unconfirmed |
| Freetype 2 - Bitmap Distribution Format (BDF) support | not stated | qtgui | MIT | Retained module / source attribution; build configuration unconfirmed |
| Freetype 2 - Portable Compiled Format (PCF) support | not stated | qtgui | MIT AND MIT-open-group | Retained module / source attribution; build configuration unconfirmed |
| HarfBuzz-NG | 14.6.0 | qtgui | MIT | Qt6Gui.dll: HarfBuzz string |
| sRGB color profile icc file | not stated | qtgui | LicenseRef-ICC-License | Qt6Gui.dll: sRGB2014 string |
| LibPNG | 1.6.59 | qtgui | Libpng AND libpng-2.0 | Qt6Gui.dll: libpng and 1.6.59 strings |
| MD4 | not stated | qtcore | CC0-1.0 | Retained module / source attribution; build configuration unconfirmed |
| MD4C | 0.6.0 | qtgui | MIT | Qt6Gui.dll: MD4C string |
| MD5 | not stated | qtcore | CC0-1.0 | Retained module / source attribution; build configuration unconfirmed |
| PCRE2 | 10.49 | qtcore | LicenseRef-BSD-3-Clause-with-PCRE2-Binary-Like-Packages-Exception | Qt6Core.dll: PCRE2 and 10.49 strings |
| PCRE2 - Stack-less Just-In-Time Compiler | 10.49 | qtcore | BSD-2-Clause | Retained module / source attribution; build configuration unconfirmed |
| Secure Hash Algorithms SHA-384 and SHA-512 | not stated | qtcore | BSD-3-Clause | Retained module / source attribution; build configuration unconfirmed |
| Secure Hash Algorithm SHA-1 | not stated | qtcore | LicenseRef-SHA1-Public-Domain | Retained module / source attribution; build configuration unconfirmed |
| Secure Hash Algorithm SHA-3 - brg_endian | 1.0.0 | qtcore | BSD-2-Clause | Retained module / source attribution; build configuration unconfirmed |
| Secure Hash Algorithm SHA-3 - Keccak | 3.2 | qtcore | CC0-1.0 | Retained module / source attribution; build configuration unconfirmed |
| SipHash Algorithm | not stated | qtcore | CC0-1.0 | Retained module / source attribution; build configuration unconfirmed |
| TinyCBOR | 7.0 | qtcore | MIT | Retained module / source attribution; build configuration unconfirmed |
| Wintab API | not stated | qtgui | LicenseRef-Lcs-Telegraphics | qwindows.dll: Wintab32 string |
| Data Compression Library (zlib) | 1.3.2 | qtcore | Zlib | Qt6Core.dll / Qt6Gui.dll: zlib and 1.3.2 strings |
| tl::expected | 41d3e1f48d682992a2230b2a715bca38b848b269 | qtcore | CC0-1.0 | Retained module / source attribution; build configuration unconfirmed |
| Apache Tika MimeType Definitions | c29724782854bb5a319f4a1940d0828a58ace3f9 | qtcore | Apache-2.0 | Retained module / source attribution; build configuration unconfirmed |
| Unicode Character Database (UCD) | 36 | qtcore | Unicode-3.0 | Retained module / source attribution; build configuration unconfirmed |
| Unicode Common Locale Data Repository (CLDR) | v48.2 | qtcore | Unicode-3.0 | Retained module / source attribution; build configuration unconfirmed |
| OpenGL Headers | Revision 27684 | qtgui | MIT | Retained module / source attribution; build configuration unconfirmed |
| OpenGL ES 2 Headers | Revision 27673 | qtgui | MIT | Retained module / source attribution; build configuration unconfirmed |
| Anti-aliasing rasterizer from FreeType 2 | not stated | qtgui | FTL OR GPL-2.0-only | Retained module / source attribution; build configuration unconfirmed |
| Smooth Scaling Algorithm | not stated | qtgui | BSD-2-Clause AND Imlib2 | Retained module / source attribution; build configuration unconfirmed |
| X Server helper | not stated | qtgui | X11 AND HPND | Retained module / source attribution; build configuration unconfirmed |
| Mipmap generator for D3D12 | 0aa79bad78992da0b6a8279ddb9002c1753cb849 | qtgui | MIT | Retained module / source attribution; build configuration unconfirmed |
| Adobe Glyph List For New Fonts | 1.7 | qtgui | BSD-3-Clause | Retained module / source attribution; build configuration unconfirmed |
| Vulkan API Registry | 1.4.308 | qtgui | Apache-2.0 OR MIT | Retained module / source attribution; build configuration unconfirmed |
| WebGradients | not stated | qtgui | MIT | Retained module / source attribution; build configuration unconfirmed |
| Python | 3.7.0 | QtForPython | PSF LICENSE AGREEMENT FOR PYTHON 3.7.0 | Retained module / source attribution; build configuration unconfirmed |
| Python | 3.7.0 | QtForPython | Python-2.0 | Retained module / source attribution; build configuration unconfirmed |

## Copyright and original license files

### D3D12 Memory Allocator (d3d12memoryallocator)

Upstream attribution: [src/3rdparty/D3D12MemoryAllocator/qt_attribution.json](qtbase/src/3rdparty/D3D12MemoryAllocator/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2019-2022 Advanced Micro Devices, Inc. All rights reserved.

Original license / notice files:

- [src/3rdparty/D3D12MemoryAllocator/LICENSE.txt](qtbase/src/3rdparty/D3D12MemoryAllocator/LICENSE.txt)

### Vulkan Memory Allocator (vulkanmemoryallocator)

Upstream attribution: [src/3rdparty/VulkanMemoryAllocator/qt_attribution.json](qtbase/src/3rdparty/VulkanMemoryAllocator/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2017-2025 Advanced Micro Devices, Inc. All rights reserved.

Original license / notice files:

- [src/3rdparty/VulkanMemoryAllocator/LICENSE.txt](qtbase/src/3rdparty/VulkanMemoryAllocator/LICENSE.txt)

### BLAKE2 (reference implementation) (blake2)

Upstream attribution: [src/3rdparty/blake2/qt_attribution.json](qtbase/src/3rdparty/blake2/qt_attribution.json)

License: Creative Commons Zero v1.0 Universal or Apache License 2.0

Copyright notice (as recorded upstream):

- Copyright 2012, Samuel Neves <sneves@dei.uc.pt>

Original license / notice files:

- [src/3rdparty/blake2/COPYING](qtbase/src/3rdparty/blake2/COPYING)

### Efficient Binary-Decimal and Decimal-Binary Conversion Routines for IEEE Doubles (doubleconversion)

Upstream attribution: [src/3rdparty/double-conversion/qt_attribution.json](qtbase/src/3rdparty/double-conversion/qt_attribution.json)

License: BSD 3-clause "New" or "Revised" License

Copyright notice (as recorded upstream):

- Copyright 2006-2012, the V8 project authors

Original license / notice files:

- [src/3rdparty/double-conversion/LICENSE](qtbase/src/3rdparty/double-conversion/LICENSE)

### Easing Equations by Robert Penner (easing)

Upstream attribution: [src/3rdparty/easing/qt_attribution.json](qtbase/src/3rdparty/easing/qt_attribution.json)

License: BSD 3-clause "New" or "Revised" License

Copyright notice (as recorded upstream):

- Copyright (c) 2001 Robert Penner

Original license / notice files:

- [src/3rdparty/easing/LICENSE](qtbase/src/3rdparty/easing/LICENSE)

### Emoji Segmenter (emoji-segmenter)

Upstream attribution: [src/3rdparty/emoji-segmenter/qt_attribution.json](qtbase/src/3rdparty/emoji-segmenter/qt_attribution.json)

License: Apache License 2.0

Copyright notice (as recorded upstream):

- Copyright 2019 Google LLC

Original license / notice files:

- [LICENSES/Apache-2.0.txt](qtbase/LICENSES/Apache-2.0.txt)

### Freetype 2 (freetype)

Upstream attribution: [src/3rdparty/freetype/qt_attribution.json](qtbase/src/3rdparty/freetype/qt_attribution.json)

License: Freetype Project License or GNU General Public License v2.0 only

Copyright notice (as recorded upstream):

- Copyright (c) 2007-2014 Adobe Systems Incorporated
- Copyright (c) 2004-2026 Albert Chin-A-Young
- Copyright (c) 2018-2026 Armin Hasitzka, David Turner, Robert Wilhelm, and Werner Lemberg
- Copyright (c) 2000 Computing Research Labs, New Mexico State University
- Copyright (c) 1996-2026 David Turner, Robert Wilhelm, Dominik Röttsches, and Werner Lemberg
- Copyright (c) 2004-2026 David Turner, Robert Wilhelm, Werner Lemberg and George Williams
- Copyright (c) 2022-2026 David Turner, Robert Wilhelm, Werner Lemberg, and Moazin Khatti
- Copyright (c) 2008-2026 David Turner, Robert Wilhelm, Werner Lemberg, and suzuki toshiya
- Copyright (c) 2003-2026 David Turner, Robert Wilhelm, and Werner Lemberg
- Copyright (c) 2005-2026 David Turner
- Copyright (c) 2007-2026 Derek Clegg and Michael Toftdal
- Copyright (c) 2007 Dmitry Timoshkov for Codeweavers
- Copyright (c) 2001-2015 Francesco Zappa Nardelli
- Copyright (c) 2005, 2007, 2008, 2013 George Williams
- Copyright (c) 2013-2026 Google, Inc. Google Author(s) Behdad Esfahbod and Stuart Gill
- Copyright (c) 2013-2022 Google, Inc.
- Copyright (c) 2003 Huw D M Davies for Codeweavers
- Copyright (c) 2010-2026 Joel Klinghed
- Copyright (c) 1996-2026 Just van Rossum, David Turner, Robert Wilhelm, and Werner Lemberg
- Copyright (c) 2003-2026 Masatake YAMATO and Redhat K.K.
- Copyright (c) 2004-2026 Masatake YAMATO, Redhat K.K, David Turner, Robert Wilhelm, and Werner Lemberg
- Copyright (c) 2019-2026 Nikhil Ramakrishnan, David Turner, Robert Wilhelm, and Werner Lemberg
- Copyright (c) 2009-2026 Oran Agra and Mickey Gabel
- Copyright (c) 2007-2026 Rahul Bhalerao <rahul.bhalerao@redhat.com>
- Copyright (c) 2002-2026 Roberto Alameda
- Copyright (c) 2015-2026 Werner Lemberg
- Copyright (c) 2004-2026 suzuki toshiya, Masatake YAMATO, Red Hat K.K., David Turner, Robert Wilhelm, and Werner Lemberg
- Copyright (c) 2019 nyorain
- Copyright (c) 2022-2026 David Turner, Robert Wilhelm, Werner Lemberg, George Williams, and Dominik Röttsches
- Copyright (C) 2009, 2023  Red Hat, Inc.

Original license / notice files:

- [src/3rdparty/freetype/LICENSE.txt](qtbase/src/3rdparty/freetype/LICENSE.txt)
- [src/3rdparty/freetype/docs/FTL.TXT](qtbase/src/3rdparty/freetype/docs/FTL.TXT)

### Freetype 2 - zlib (freetype-zlib)

Upstream attribution: [src/3rdparty/freetype/qt_attribution.json](qtbase/src/3rdparty/freetype/qt_attribution.json)

License: zlib License

Copyright notice (as recorded upstream):

- Copyright (C) 1995-2024 Jean-loup Gailly and Mark Adler

Original license / notice files:

- [src/3rdparty/freetype/ZLIB-LICENSE.txt](qtbase/src/3rdparty/freetype/ZLIB-LICENSE.txt)

### Freetype 2 - Bitmap Distribution Format (BDF) support (freetype-bdf)

Upstream attribution: [src/3rdparty/freetype/qt_attribution.json](qtbase/src/3rdparty/freetype/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2000 Computing Research Labs, New Mexico State University
- Copyright (c) 2001-2014 Francesco Zappa Nardelli

Original license / notice files:

- [src/3rdparty/freetype/BDF-LICENSE.txt](qtbase/src/3rdparty/freetype/BDF-LICENSE.txt)

### Freetype 2 - Portable Compiled Format (PCF) support (freetype-pcf)

Upstream attribution: [src/3rdparty/freetype/qt_attribution.json](qtbase/src/3rdparty/freetype/qt_attribution.json)

License: MIT License and MIT Open Group variant

Copyright notice (as recorded upstream):

- Copyright (c) 2001, 2012 David Turner, Robert Wilhelm, and Werner Lemberg
- Copyright (c) 2000-2014 Francesco Zappa Nardelli
- Copyright (c) 1990, 1994, 1998 The Open Group

Original license / notice files:

- [src/3rdparty/freetype/PCF-LICENSE.txt](qtbase/src/3rdparty/freetype/PCF-LICENSE.txt)

### HarfBuzz-NG (harfbuzz-ng)

Upstream attribution: [src/3rdparty/harfbuzz-ng/qt_attribution.json](qtbase/src/3rdparty/harfbuzz-ng/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright © 2010-2022  Google, Inc.
- Copyright © 2015-2020  Ebrahim Byagowi
- Copyright © 2019,2020  Facebook, Inc.
- Copyright © 2012,2015  Mozilla Foundation
- Copyright © 2011  Codethink Limited
- Copyright © 2008,2010  Nokia Corporation and/or its subsidiary(-ies)
- Copyright © 2009  Keith Stribley
- Copyright © 2011  Martin Hosken and SIL International
- Copyright © 2007  Chris Wilson
- Copyright © 2005,2006,2020,2021,2022,2023  Behdad Esfahbod
- Copyright © 2004,2007,2008,2009,2010,2013,2021,2022,2023  Red Hat, Inc.
- Copyright © 1998-2005  David Turner and Werner Lemberg
- Copyright © 2016  Igalia S.L.
- Copyright © 2022  Matthias Clasen
- Copyright © 2018,2021  Khaled Hosny
- Copyright © 2018,2019,2020  Adobe, Inc
- Copyright © 2013-2015  Alexei Podtelezhnikov

Original license / notice files:

- [src/3rdparty/harfbuzz-ng/COPYING](qtbase/src/3rdparty/harfbuzz-ng/COPYING)

### sRGB color profile icc file (icc-srgb-color-profile)

Upstream attribution: [src/3rdparty/icc/qt_attribution.json](qtbase/src/3rdparty/icc/qt_attribution.json)

License: International Color Consortium License

Copyright notice (as recorded upstream):

- Copyright International Color Consortium, 2015

Original license / notice files:

- [src/3rdparty/icc/LICENSE.txt](qtbase/src/3rdparty/icc/LICENSE.txt)

### LibPNG (libpng)

Upstream attribution: [src/3rdparty/libpng/qt_attribution.json](qtbase/src/3rdparty/libpng/qt_attribution.json)

License: libpng License and PNG Reference Library version 2

Copyright notice (as recorded upstream):

- Copyright (c) 1995-2026 The PNG Reference Library Authors
- Copyright (c) 2000-2026 Cosmin Truta
- Copyright (c) 1998-2018 Glenn Randers-Pehrson
- Copyright (c) 1996-1997 Andreas Dilger
- Copyright (c) 1995-1996 Guy Eric Schalnat, Group 42, Inc.
- Copyright (c) 2000-2017 Simon-Pierre Cadieux
- Copyright (c) 2000-2017 Eric S. Raymond
- Copyright (c) 2000-2017 Mans Rullgard
- Copyright (c) 2000-2017 Gilles Vollant
- Copyright (c) 2000-2017 James Yu
- Copyright (c) 2000-2017 Mandar Sahastrabuddhe
- Copyright (c) 1998-2000 Tom Lane
- Copyright (c) 1998-2000 Willem van Schaik
- Copyright (c) 1996-1997 John Bowler
- Copyright (c) 1996-1997 Kevin Bracey
- Copyright (c) 1996-1997 Sam Bushell
- Copyright (c) 1996-1997 Magnus Holmgren
- Copyright (c) 1996-1997 Greg Roelofs
- Copyright (c) 1996-1997 Tom Tanner
- Copyright (c) 1995-1996 Dave Martindale
- Copyright (c) 1995-1996 Paul Schmidt
- Copyright (c) 1995-1996 Tim Wegner

Original license / notice files:

- [src/3rdparty/libpng/LICENSE](qtbase/src/3rdparty/libpng/LICENSE)
- [LICENSES/Libpng.txt](qtbase/LICENSES/Libpng.txt)
- [LICENSES/libpng-2.0.txt](qtbase/LICENSES/libpng-2.0.txt)

### MD4 (md4)

Upstream attribution: [src/3rdparty/md4/qt_attribution.json](qtbase/src/3rdparty/md4/qt_attribution.json)

License: Public Domain

Copyright notice (as recorded upstream):

- Written by Alexander Peslyak - better known as Solar Designer <solar@openwall.com> - in 2001, and placed in the public domain. There's absolutely no warranty.

Original license / notice files:

- [LICENSES/CC0-1.0.txt](qtbase/LICENSES/CC0-1.0.txt)

### MD4C (md4c)

Upstream attribution: [src/3rdparty/md4c/qt_attribution.json](qtbase/src/3rdparty/md4c/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright © 2016-2026 Martin Mitáš

Original license / notice files:

- [src/3rdparty/md4c/LICENSE.md](qtbase/src/3rdparty/md4c/LICENSE.md)

### MD5 (md5)

Upstream attribution: [src/3rdparty/md5/qt_attribution.json](qtbase/src/3rdparty/md5/qt_attribution.json)

License: Public Domain

Copyright notice (as recorded upstream):

- Written by Colin Plumb in 1993, no copyright is claimed. Ian Jackson <ian@chiark.greenend.org.uk>.

Original license / notice files:

- [LICENSES/CC0-1.0.txt](qtbase/LICENSES/CC0-1.0.txt)

### PCRE2 (pcre2)

Upstream attribution: [src/3rdparty/pcre2/qt_attribution.json](qtbase/src/3rdparty/pcre2/qt_attribution.json)

License: BSD 3-clause "New" or "Revised" License with PCRE2 binary-like Packages Exception

Copyright notice (as recorded upstream):

- Copyright (c) 1997-2007 University of Cambridge
- Copyright (c) 2007-2024 Philip Hazel
- Copyright (c) 2010-2024 Zoltan Herczeg

Original license / notice files:

- [src/3rdparty/pcre2/LICENCE.md](qtbase/src/3rdparty/pcre2/LICENCE.md)

### PCRE2 - Stack-less Just-In-Time Compiler (pcre2-sljit)

Upstream attribution: [src/3rdparty/pcre2/qt_attribution.json](qtbase/src/3rdparty/pcre2/qt_attribution.json)

License: BSD 2-clause "Simplified" License

Copyright notice (as recorded upstream):

- Copyright Zoltan Herczeg

Original license / notice files:

- [src/3rdparty/pcre2/LICENSE-SLJIT](qtbase/src/3rdparty/pcre2/LICENSE-SLJIT)

### Secure Hash Algorithms SHA-384 and SHA-512 (rfc6234)

Upstream attribution: [src/3rdparty/rfc6234/qt_attribution.json](qtbase/src/3rdparty/rfc6234/qt_attribution.json)

License: BSD 3-clause "New" or "Revised" License

Copyright notice (as recorded upstream):

- Copyright (c) 2011 IETF Trust and the persons identified as authors of the code.

Original license / notice files:

- [src/3rdparty/rfc6234/LICENSE](qtbase/src/3rdparty/rfc6234/LICENSE)

### Secure Hash Algorithm SHA-1 (sha1)

Upstream attribution: [src/3rdparty/sha1/qt_attribution.json](qtbase/src/3rdparty/sha1/qt_attribution.json)

License: Public Domain

Copyright notice (as recorded upstream):

- Copyright (C) Dominik Reichl <dominik.reichl@t-online.de>
- Copyright (C) 2016 The Qt Company Ltd

Original license / notice files:

- [LICENSES/LicenseRef-SHA1-Public-Domain.txt](qtbase/LICENSES/LicenseRef-SHA1-Public-Domain.txt)

### Secure Hash Algorithm SHA-3 - brg_endian (sha3_endian)

Upstream attribution: [src/3rdparty/sha3/qt_attribution.json](qtbase/src/3rdparty/sha3/qt_attribution.json)

License: BSD 2-clause "Simplified" License

Copyright notice (as recorded upstream):

- Copyright (c) 1998-2013, Brian Gladman, Worcester, UK. All rights reserved.

Original license / notice files:

- [src/3rdparty/sha3/BRG_ENDIAN_LICENSE](qtbase/src/3rdparty/sha3/BRG_ENDIAN_LICENSE)

### Secure Hash Algorithm SHA-3 - Keccak (sha3_keccak)

Upstream attribution: [src/3rdparty/sha3/qt_attribution.json](qtbase/src/3rdparty/sha3/qt_attribution.json)

License: Creative Commons Zero v1.0 Universal

Copyright notice (as recorded upstream):

- Guido Bertoni, Joan Daemen, Michaël Peeters and Gilles Van Assche.
  To the extent possible under law, the implementers have waived all copyright
  and related or neighboring rights to the source code in this file.

Original license / notice files:

- [src/3rdparty/sha3/CC0_LICENSE](qtbase/src/3rdparty/sha3/CC0_LICENSE)

### SipHash Algorithm (siphash)

Upstream attribution: [src/3rdparty/siphash/qt_attribution.json](qtbase/src/3rdparty/siphash/qt_attribution.json)

License: Creative Commons Zero v1.0 Universal

Copyright notice (as recorded upstream):

- Copyright (C) 2012-2014 Jean-Philippe Aumasson
- Copyright (C) 2012-2014 Daniel J. Bernstein <djb@cr.yp.to>
- Copyright (C) 2016 Intel Corporation

Original license / notice files:

- [LICENSES/CC0-1.0.txt](qtbase/LICENSES/CC0-1.0.txt)

### TinyCBOR (tinycbor)

Upstream attribution: [src/3rdparty/tinycbor/qt_attribution.json](qtbase/src/3rdparty/tinycbor/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (C) 2015-2025 Intel Corporation

Original license / notice files:

- [src/3rdparty/tinycbor/LICENSE](qtbase/src/3rdparty/tinycbor/LICENSE)

### Wintab API (wintab)

Upstream attribution: [src/3rdparty/wintab/qt_attribution.json](qtbase/src/3rdparty/wintab/qt_attribution.json)

License: LCS-Telegraphics License

Copyright notice (as recorded upstream):

- Copyright 1991-1998 by LCS/Telegraphics.

Original license / notice files:

- [LICENSES/LicenseRef-Lcs-Telegraphics.txt](qtbase/LICENSES/LicenseRef-Lcs-Telegraphics.txt)

### Data Compression Library (zlib) (zlib)

Upstream attribution: [src/3rdparty/zlib/qt_attribution.json](qtbase/src/3rdparty/zlib/qt_attribution.json)

License: zlib License

Copyright notice (as recorded upstream):

- (C) 1995-2026 Jean-loup Gailly and Mark Adler

Original license / notice files:

- [src/3rdparty/zlib/LICENSE](qtbase/src/3rdparty/zlib/LICENSE)

### tl::expected (tlexpected)

Upstream attribution: [src/corelib/global/qt_attribution.json](qtbase/src/corelib/global/qt_attribution.json)

License: Creative Commons Zero v1.0 Universal

Copyright notice (as recorded upstream):

- To the extent possible under law, Sy Brand has waived all copyright and related or neighboring rights to the expected library. This work is published from: United Kingdom.

Original license / notice files:

- [LICENSES/CC0-1.0.txt](qtbase/LICENSES/CC0-1.0.txt)

### Apache Tika MimeType Definitions (tika-mimetypes)

Upstream attribution: [src/corelib/mimetypes/3rdparty/qt_attribution.json](qtbase/src/corelib/mimetypes/3rdparty/qt_attribution.json)

License: Apache License 2.0

Copyright notice (as recorded upstream):

- Copyright 2026 The Apache Software Foundation

Original license / notice files:

- [LICENSES/Apache-2.0.txt](qtbase/LICENSES/Apache-2.0.txt)

### Unicode Character Database (UCD) (unicode-character-database)

Upstream attribution: [src/corelib/text/qt_attribution.json](qtbase/src/corelib/text/qt_attribution.json)

License: Unicode License Agreement - Data Files and Software (2016)

Copyright notice (as recorded upstream):

- Copyright (C) 1991-2025 Unicode, Inc.

Original license / notice files:

- [LICENSES/Unicode-3.0.txt](qtbase/LICENSES/Unicode-3.0.txt)

### Unicode Common Locale Data Repository (CLDR) (unicode-cldr)

Upstream attribution: [src/corelib/text/qt_attribution.json](qtbase/src/corelib/text/qt_attribution.json)

License: Unicode License v3

Copyright notice (as recorded upstream):

- Copyright (C) 2004-2025 Unicode, Inc.

Original license / notice files:

- [LICENSES/Unicode-3.0.txt](qtbase/LICENSES/Unicode-3.0.txt)

### OpenGL Headers (opengl-headers)

Upstream attribution: [src/gui/opengl/qt_attribution.json](qtbase/src/gui/opengl/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2013-2014 The Khronos Group Inc.

Original license / notice files:

- [src/gui/opengl/LICENSE.KHRONOS.txt](qtbase/src/gui/opengl/LICENSE.KHRONOS.txt)

### OpenGL ES 2 Headers (opengl-es2-headers)

Upstream attribution: [src/gui/opengl/qt_attribution.json](qtbase/src/gui/opengl/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2013-2014 The Khronos Group Inc.

Original license / notice files:

- [src/gui/opengl/LICENSE.KHRONOS.txt](qtbase/src/gui/opengl/LICENSE.KHRONOS.txt)

### Anti-aliasing rasterizer from FreeType 2 (grayraster)

Upstream attribution: [src/gui/painting/qt_attribution.json](qtbase/src/gui/painting/qt_attribution.json)

License: Freetype Project License or GNU General Public License v2.0 only

Copyright notice (as recorded upstream):

- Copyright 2000-2016 by David Turner, Robert Wilhelm, and Werner Lemberg.

Original license / notice files:

- [src/3rdparty/freetype/LICENSE.txt](qtbase/src/3rdparty/freetype/LICENSE.txt)
- [src/3rdparty/freetype/docs/FTL.TXT](qtbase/src/3rdparty/freetype/docs/FTL.TXT)

### Smooth Scaling Algorithm (smooth-scaling-algorithm)

Upstream attribution: [src/gui/painting/qt_attribution.json](qtbase/src/gui/painting/qt_attribution.json)

License: BSD 2-clause "Simplified" License and Imlib2 License

Copyright notice (as recorded upstream):

- Copyright (C) 2004, 2005 Daniel M. Duley.
- (C) Carsten Haitzler and various contributors.
- (C) Willem Monsuwe <willem@stack.nl>

Original license / notice files:

- [src/gui/painting/LICENSE.QIMAGETRANSFORM.txt](qtbase/src/gui/painting/LICENSE.QIMAGETRANSFORM.txt)

### X Server helper (xserverhelper)

Upstream attribution: [src/gui/painting/qt_attribution.json](qtbase/src/gui/painting/qt_attribution.json)

License: X11 License and Historical Permission Notice and Disclaimer

Copyright notice (as recorded upstream):

- Copyright (c) 1987, 1988 X Consortium
- Copyright 1987, 1988 by Digital Equipment Corporation, Maynard, Massachusetts.

Original license / notice files:

- [src/gui/painting/LICENSE.XCONSORTIUM.txt](qtbase/src/gui/painting/LICENSE.XCONSORTIUM.txt)

### Mipmap generator for D3D12 (rhi-miniengine-d3d12-mipmap)

Upstream attribution: [src/gui/rhi/qt_attribution.json](qtbase/src/gui/rhi/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2015 Microsoft

Original license / notice files:

- [src/gui/rhi/LICENSE.MiniEngine.txt](qtbase/src/gui/rhi/LICENSE.MiniEngine.txt)

### Adobe Glyph List For New Fonts (aglfn)

Upstream attribution: [src/gui/text/qt_attribution.json](qtbase/src/gui/text/qt_attribution.json)

License: BSD 3-Clause "New" or "Revised" License

Copyright notice (as recorded upstream):

- Copyright 2002, 2003, 2005, 2006, 2008, 2010, 2015 Adobe Systems

Original license / notice files:

- [src/gui/text/LICENSE.AGLFN.txt](qtbase/src/gui/text/LICENSE.AGLFN.txt)

### Vulkan API Registry (vulkan-xml-spec)

Upstream attribution: [src/gui/vulkan/qt_attribution.json](qtbase/src/gui/vulkan/qt_attribution.json)

License: Apache License 2.0 or MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2015-2025 The Khronos Group Inc.

Original license / notice files:

- [src/gui/vulkan/LICENSE.txt](qtbase/src/gui/vulkan/LICENSE.txt)

### WebGradients (webgradients)

Upstream attribution: [util/gradientgen/qt_attribution.json](qtbase/util/gradientgen/qt_attribution.json)

License: MIT License

Copyright notice (as recorded upstream):

- Copyright (c) 2017 itmeo

Original license / notice files:

- [util/gradientgen/LICENSE.WEBGRADIENTS.txt](qtbase/util/gradientgen/LICENSE.WEBGRADIENTS.txt)

### Python (python)

Upstream attribution: [sources/shiboken6/libshiboken/qt_attribution.json](pyside-setup/sources/shiboken6/libshiboken/qt_attribution.json)

License: PSF LICENSE AGREEMENT FOR PYTHON 3.7.0

Copyright notice (as recorded upstream):

- © Copyright 2001-2018, Python Software Foundation.

Original license / notice files:

- [sources/shiboken6/libshiboken/bufferprocs_py37.h](pyside-setup/sources/shiboken6/libshiboken/bufferprocs_py37.h)

### Python (python)

Upstream attribution: [sources/shiboken6/shibokenmodule/files.dir/shibokensupport/signature/qt_attribution.json](pyside-setup/sources/shiboken6/shibokenmodule/files.dir/shibokensupport/signature/qt_attribution.json)

License: Python License 2.0

Copyright notice (as recorded upstream):

- © Copyright 2001-2018, Python Software Foundation.

Original license / notice files:

- [sources/shiboken6/shibokenmodule/files.dir/shibokensupport/signature/PSF-3.7.0.txt](pyside-setup/sources/shiboken6/shibokenmodule/files.dir/shibokensupport/signature/PSF-3.7.0.txt)

## Not selected for minimal EXE notices

These components remain in the unmodified upstream source archives where applicable; their source distribution notices are not removed. Recheck exclusions if the release inventory changes.

| Attribution ID | Source path | Reason |
|---|---|---|
| extra-cmake-modules | qtbase/cmake/3rdparty/extra-cmake-modules/qt_attribution.json | Build/test/example only |
| kwin | qtbase/cmake/3rdparty/kwin/qt_attribution.json | Build/test/example only |
| android-native-style | qtbase/src/3rdparty/android/qt_attribution.json | Android plugin absent |
| forkfd | qtbase/src/3rdparty/forkfd/qt_attribution.json | Unix only |
| android-gradle-wrapper | qtbase/src/3rdparty/gradle/qt_attribution.json | Build/test/example only |
| libjpeg | qtbase/src/3rdparty/libjpeg/qt_attribution.json | qjpeg plugin removed; verify no embedded JPEG implementation in final binaries |
| psl-data | qtbase/src/3rdparty/libpsl/qt_attribution.json | Module not present in minimal EXE: qtnetwork |
| libpsl | qtbase/src/3rdparty/libpsl/qt_attribution.json | Module not present in minimal EXE: qtnetwork |
| pixman | qtbase/src/3rdparty/pixman/qt_attribution.json | ARM NEON, target AMD64 |
| sqlite | qtbase/src/3rdparty/sqlite/qt_attribution.json | Module not present in minimal EXE: qtsql |
| dejayvu | qtbase/src/3rdparty/wasm/qt_attribution.json | WebAssembly platform absent |
| appmenu | qtbase/src/3rdparty/wayland/protocols/appmenu/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-color-management-protocol | qtbase/src/3rdparty/wayland/protocols/color-management/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| fractional-scale-v1 | qtbase/src/3rdparty/wayland/protocols/fractional-scale/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-fullscreen-protocol | qtbase/src/3rdparty/wayland/protocols/fullscreen-shell/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-linux-dmabuf-unstable-v1 | qtbase/src/3rdparty/wayland/protocols/linux-dmabuf/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-pointer-gestures-protocol | qtbase/src/3rdparty/wayland/protocols/pointer-gestures/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-pointer-warp-protocol | qtbase/src/3rdparty/wayland/protocols/pointer-warp/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| presentation-time.xml | qtbase/src/3rdparty/wayland/protocols/presentation-time/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-scaler-protocol | qtbase/src/3rdparty/wayland/protocols/scaler/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-session-management-protocol | qtbase/src/3rdparty/wayland/protocols/session-management/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-tablet-protocol | qtbase/src/3rdparty/wayland/protocols/tablet/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-text-input-unstable-v1 | qtbase/src/3rdparty/wayland/protocols/text-input/v1/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-text-input-unstable-v2 | qtbase/src/3rdparty/wayland/protocols/text-input/v2/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-text-input-unstable-v3 | qtbase/src/3rdparty/wayland/protocols/text-input/v3/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-viewporter-protocol | qtbase/src/3rdparty/wayland/protocols/viewporter/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-protocol | qtbase/src/3rdparty/wayland/protocols/wayland/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-eglstream-controller | qtbase/src/3rdparty/wayland/protocols/wl-eglstream/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wlr-data-control-unstable-v1-protocol | qtbase/src/3rdparty/wayland/protocols/wlr-data-control/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-primary-selection-protocol | qtbase/src/3rdparty/wayland/protocols/wp-primary-selection/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-xdg-activation | qtbase/src/3rdparty/wayland/protocols/xdg-activation/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-xdg-decoration-protocol | qtbase/src/3rdparty/wayland/protocols/xdg-decoration/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| xdg-dialog-v1 | qtbase/src/3rdparty/wayland/protocols/xdg-dialog/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| xdg-foreign-unstable-v2 | qtbase/src/3rdparty/wayland/protocols/xdg-foreign/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-xdg-output-protocol | qtbase/src/3rdparty/wayland/protocols/xdg-output/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-xdg-shell-protocol | qtbase/src/3rdparty/wayland/protocols/xdg-shell/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-xdg-system-bell-protocol | qtbase/src/3rdparty/wayland/protocols/xdg-system-bell/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| wayland-xdg-toplevel-icon-protocol | qtbase/src/3rdparty/wayland/protocols/xdg-toplevel-icon/qt_attribution.json | Module not present in minimal EXE: qtwaylandcompositor |
| xcb-xinput | qtbase/src/3rdparty/xcb/qt_attribution.json | XCB platform absent |
| qeventdispatcher_cf | qtbase/src/corelib/kernel/qt_attribution.json | macOS only |
| libdbus-1-headers | qtbase/src/dbus/qt_attribution.json | Module not present in minimal EXE: qtdbus |
| cocoa-platform-plugin | qtbase/src/plugins/platforms/cocoa/qt_attribution.json | macOS only |
| cmake-runcmake-test-modules | qtbase/src/testinternal/3rdparty/cmake/qt_attribution.json | Module not present in minimal EXE: qttestinternals_private |
| catch2 | qtbase/src/testlib/3rdparty/catch2/qt_attribution.json | Module not present in minimal EXE: qttestlib |
| cycle | qtbase/src/testlib/3rdparty/cycle/qt_attribution.json | Module not present in minimal EXE: qttestlib |
| linuxperf | qtbase/src/testlib/3rdparty/linux/qt_attribution.json | Module not present in minimal EXE: qttestlib |
| valgrind | qtbase/src/testlib/3rdparty/valgrind/qt_attribution.json | Module not present in minimal EXE: qttestlib |
| sbom-test-parent | qtbase/tests/auto/cmake/RunCMake/Sbom/attributions/multi_entry/qt_attribution.json | Build/test/example only |
| sbom-test-child | qtbase/tests/auto/cmake/RunCMake/Sbom/attributions/multi_entry/qt_attribution.json | Build/test/example only |
| colorpaletteclient | pyside-setup/examples/demos/colorpaletteclient/icons/qt_attribution.json | Build/test/example only |
| markdowneditor-marked | pyside-setup/examples/webenginewidgets/markdowneditor/resources/3rdparty/qt_attribution.json | Build/test/example only |
| markdowneditor-markdowncss | pyside-setup/examples/webenginewidgets/markdowneditor/resources/3rdparty/qt_attribution.json | Build/test/example only |
| simplebrowser-tango | pyside-setup/examples/webenginewidgets/simplebrowser/data/3rdparty/qt_attribution.json | Build/test/example only |

## Open verification points

- Obtain exact wheel build configuration / matching SBOM or equivalent evidence, including optional components, Qt own copyrights and generated resources. Qt source attribution alone cannot determine actual compiled code.
- Check upstream Apache NOTICE requirements (including Tika) and any separate notice material not referenced in attribution files; do not assert completeness from this inventory.
- Check actual FreeType and rasterizer inclusion; prefer the FreeType Project License alternative and include the FreeType Team acknowledgement in the distribution documentation.
- Check PySide6/Shiboken embedded Python 3.7 notices separately from CPython 3.14.
- Recheck all native and Python dependencies (including Microsoft runtime and Rust/OpenSSL) at final build. This is Qt-only work.
- A non-strict JSON read was required for 7 attribution file(s); raw selected source bytes were not altered. Affected files: qtbase-everywhere-src-6.11.3/src/3rdparty/forkfd/qt_attribution.json, qtbase-everywhere-src-6.11.3/src/3rdparty/libpsl/qt_attribution.json, qtbase-everywhere-src-6.11.3/src/3rdparty/sha3/qt_attribution.json, qtbase-everywhere-src-6.11.3/src/3rdparty/xcb/qt_attribution.json, qtbase-everywhere-src-6.11.3/src/corelib/text/qt_attribution.json, pyside-setup-everywhere-src-6.11.3/examples/webenginewidgets/markdowneditor/resources/3rdparty/qt_attribution.json, pyside-setup-everywhere-src-6.11.3/examples/webenginewidgets/simplebrowser/data/3rdparty/qt_attribution.json.
