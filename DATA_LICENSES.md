# Data used

**ScanCode LicenseDB**, through the PyPI package `licensedcode-data` 33.0.0 (https://pypi.org/project/licensedcode-data/33.0.0/), fetched on 2026-12-31 as a plain file download.

- Licence, as quoted from the package's NOTICE file: "ScanCode includes datasets (e.g. for license detection) that are licensed under CC-BY-4.0". The site https://scancode-licensedb.aboutcode.org/ says "Licensed under CC-BY-4.0".
- Attribution, in the form the NOTICE file asks for:

  > Copyright (c) nexB Inc. and others. All rights reserved.
  > ScanCode is a trademark of nexB Inc.
  > SPDX-License-Identifier: CC-BY-4.0
  > See https://creativecommons.org/licenses/by/4.0/legalcode for the license text.
  > See https://github.com/nexB/scancode-toolkit for support or download.
  > See https://aboutcode.org for more information about nexB OSS projects.

What is in this repo, under `src/licencesort/data/`, made from that data and changed from it:

| File | What it is | Licence |
|---|---|---|
| `known.json` | Key, name and kind of 2,501 licences. The kinds are renamed and two are joined | CC BY 4.0, attribution above |
| `known.bin` | 64 numbers for each licence, made from runs of five words. The text cannot be read back | CC BY 4.0, attribution above |
| `model.json` | Weights for 4,000 words and word pairs | CC BY 4.0, attribution above |
| `example.json`, `examples/lantern.txt` | Made-up licences | MIT, like the code |

No licence text from the database is in this repo, except the MIT licence in one test. ScanCode's makers do not endorse this tool.
