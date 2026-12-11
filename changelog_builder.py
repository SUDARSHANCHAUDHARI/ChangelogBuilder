#!/usr/bin/env python3
"""
changelog_builder.py — ChangelogBuilder (SudarshanTechLabs)

Turns git history into clean release notes. Filters noise (merges, Dependabot, chore/ci),
groups by conventional-commit type, and emits both a full markdown changelog and a
Play Store-ready blurb (500-char cap). Stdlib only.

Usage:
  python3 changelog_builder.py                    # since last tag (or last 50 commits)
  python3 changelog_builder.py --since v1.2.0
  python3 changelog_builder.py --days 14
  python3 changelog_builder.py --playstore        # 500-char Play Store notes
  python3 changelog_builder.py --md               # write CHANGELOG-<date>.md
  python3 changelog_builder.py --repo PATH
"""
import re
import sys
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

W, B, DIM, G, CY, Y = "\033[0m", "\033[1m", "\033[90m", "\033[32m", "\033[36m", "\033[33m"

TYPES = [("feat", "✨ New"), ("fix", "🐛 Fixes"), ("perf", "⚡ Performance"),
         ("refactor", "♻️ Refactor"), ("docs", "📝 Docs"), ("build", "📦 Build"),
         ("ci", "🔧 CI"), ("test", "✅ Tests"), ("style", "💅 Style"),
         ("chore", "🧹 Chore")]
NOISE = re.compile(r'^(Merge |Merge branch|Merge pull|Bump |dependabot|\[skip ci\])', re.I)
CONV = re.compile(r'^(\w+)(\([^)]*\))?!?:\s*(.+)$')
CTRL = re.compile(r'[\x00-\x1f\x7f-\x9f]')
MD_SPECIAL = re.compile(r'([\\`\[\]|])')


def clean(s: str) -> str:
    # commit subjects are untrusted: drop control chars (terminal escape sequences)
    return CTRL.sub("", s)


def md_escape(s: str) -> str:
    # untrusted text into markdown: no links, code spans, table cells, raw HTML or line breaks
    s = MD_SPECIAL.sub(r'\\\1', s.replace("\r", " ").replace("\n", " "))
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def git(repo: Path, args: list, check: bool = True) -> str:
    r = subprocess.run(["git", "-C", str(repo)] + args, capture_output=True, text=True)
    if check and r.returncode != 0:
        print(f"git {args[0]} failed: {r.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    return r.stdout.strip() if r.returncode == 0 else ""


def last_tag(repo: Path) -> str:
    return git(repo, ["describe", "--tags", "--abbrev=0"], check=False)


def get_commits(repo: Path, since: str, days: int) -> list:
    args = ["log", "--no-merges", "--pretty=format:%s"]
    if since:
        args += ["--end-of-options", f"{since}..HEAD"]
    elif days:
        args.insert(1, f"--since={days}.days.ago")
    else:
        args += ["-50"]
    out = git(repo, args)
    return [clean(l) for l in out.splitlines() if l.strip() and not NOISE.match(l.strip())]


def group(commits: list) -> dict:
    buckets = {t: [] for t, _ in TYPES}
    other = []
    for c in commits:
        m = CONV.match(c)
        if m and m.group(1).lower() in buckets:
            buckets[m.group(1).lower()].append(m.group(3).strip())
        else:
            other.append(c)
    buckets["_other"] = other
    return buckets


def render_md(buckets: dict, title: str) -> str:
    lines = [f"# {md_escape(title)}", ""]
    for t, label in TYPES:
        items = buckets.get(t, [])
        if items:
            lines.append(f"## {label}")
            lines += [f"- {md_escape(i)}" for i in items]
            lines.append("")
    if buckets.get("_other"):
        lines.append("## Other")
        lines += [f"- {md_escape(i)}" for i in buckets["_other"]]
        lines.append("")
    return "\n".join(lines).strip()


def render_playstore(buckets: dict, limit: int = 500) -> str:
    # user-facing only: feat + fix + perf, capitalized bullets, capped
    picks = []
    for t in ("feat", "fix", "perf"):
        for i in buckets.get(t, []):
            s = i[:1].upper() + i[1:]
            picks.append(f"• {s}")
    text = "What's new:\n" + "\n".join(picks)
    if len(text) > limit:
        # trim to fit
        out = "What's new:\n"
        for p in picks:
            if len(out) + len(p) + 1 > limit:
                if out == "What's new:\n":
                    out += p[:limit - len(out) - 1] + "…"
                break
            out += p + "\n"
        text = out.rstrip()
    return text


def main():
    if "--about" in sys.argv:
        print("\n  ChangelogBuilder v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
              "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")
        return
    ap = argparse.ArgumentParser(description="ChangelogBuilder — git log → release notes")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--since", help="tag/ref to start from (default: last tag)")
    ap.add_argument("--days", type=int, help="last N days instead of a tag range")
    ap.add_argument("--playstore", action="store_true", help="print 500-char Play Store notes")
    ap.add_argument("--md", action="store_true", help="write CHANGELOG-<date>.md")
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    if not (repo / ".git").exists():
        print(f"not a git repo: {repo}")
        sys.exit(1)

    since = a.since
    if not since and not a.days:
        since = last_tag(repo) or None
    commits = get_commits(repo, since, a.days)
    buckets = group(commits)
    span = f"since {since}" if since else (f"last {a.days} days" if a.days else "last 50 commits")

    if a.playstore:
        print(f"\n{B}  Play Store notes — {repo.name} ({span}){W}\n")
        notes = render_playstore(buckets)
        print(notes)
        print(f"\n  {DIM}{len(notes)}/500 chars{W}\n")
        return

    title = f"{repo.name} — {datetime.now().strftime('%Y-%m-%d')}"
    md = render_md(buckets, title)
    n = sum(len(v) for v in buckets.values())
    print(f"\n{B}  ChangelogBuilder — {n} commits ({span}){W}\n")
    print(md)
    print()
    if a.md:
        out = repo / f"CHANGELOG-{datetime.now().strftime('%Y-%m-%d')}.md"
        out.write_text(md + "\n", encoding="utf-8")
        print(f"  {G}wrote {out}{W}\n")


if __name__ == "__main__":
    main()
