<h1 align="center">ChangelogBuilder</h1>

<p align="center">Turns git history into clean release notes</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/platform-macOS-000000?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/version-1.0-6f42c1" alt="Version 1.0">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

Turns git history into clean release notes. Filters noise (merges, Dependabot, chore/ci), groups by conventional-commit type, and emits both a full markdown changelog and a Play Store-ready blurb (500-char cap). Stdlib only.

## Screenshot

<!-- Add a screenshot at docs/screenshot.png, then uncomment:
<p align="center"><img src="docs/screenshot.png" alt="ChangelogBuilder screenshot" width="640"></p>
-->
_Screenshot coming soon._

## Installation

Clone the private repository, then run the documented commands from its root. Install any dependencies listed under Requirements.

```bash
git clone https://github.com/SUDARSHANCHAUDHARI/ChangelogBuilder.git
cd ChangelogBuilder
```

## Usage

```bash
python3 changelog_builder.py                    # since last tag (or last 50 commits)
python3 changelog_builder.py --since v1.2.0
python3 changelog_builder.py --days 14
python3 changelog_builder.py --playstore        # 500-char Play Store notes
python3 changelog_builder.py --md               # write CHANGELOG-<date>.md
python3 changelog_builder.py --repo PATH
```

## Requirements

- Python 3 (standard library only — no dependencies)

## Tools catalog

Part of the private [SudarshanTechLabs Tools Catalog](https://github.com/SUDARSHANCHAUDHARI/ToolsCatalog), which tracks related utilities and portfolio readiness.

## About

**ChangelogBuilder** v1.0 — part of the SudarshanTechLabs Tools collection.

Author: Sudarshan Chaudhari · Company: SudarshanTechLabs  
© 2026 SudarshanTechLabs. All rights reserved.  
[sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)

Licensed under the [MIT License](LICENSE).
