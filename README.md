# ChangelogBuilder

Turns git history into clean release notes. Filters noise (merges, Dependabot, bumps),
groups by conventional-commit type, emits a markdown changelog and a Play Store blurb (500-char cap).

```bash
python3 changelog_builder.py                 # since last tag (or last 50 commits)
python3 changelog_builder.py --since v1.2.0
python3 changelog_builder.py --days 14
python3 changelog_builder.py --playstore     # 500-char Play Store notes
python3 changelog_builder.py --md            # write CHANGELOG-<date>.md
python3 changelog_builder.py --repo PATH
```
