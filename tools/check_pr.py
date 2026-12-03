#!/usr/bin/env python3
"""Check a pull request's rule changes: every section it changes was re-checked against its source.

Usage:
    python tools/check_pr.py --base origin/main [--today YYYY-MM-DD] [--max-days N]

For each platform file the branch changes (compared with its merge base on --base):
  - every changed or new section has a 'Checked:' date that is later than before and
    no more than --max-days old (default 14), so the contributor read the live page;
  - the file's own '## Change log' gained a line;
  - CHANGELOG.md changed too.

Exit status 0 when the pull request passes, 1 when it does not. Whether a quote is real
is still for the reviewer: open each changed section's Source link.
"""
from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_freshness as cf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS = "skills/ai-content-policy/platforms/"


# Files that steer agents or CI: a change to them passes this check but is listed for the reviewer.
SENSITIVE = ("skills/ai-content-policy/SKILL.md", "skills/ai-content-policy/REFRESH.md", "AGENTS.md",
             ".claude-plugin/", ".github/", "tools/", "tests/")


def _sections(text: str) -> tuple[str, dict[str, str]]:
    """(preamble, {heading: body}) on the raw text, fences included, so no edit is invisible here.
    A repeated heading gets a ' (2)', ' (3)' suffix instead of hiding the earlier one."""
    preamble, found = cf.sections(text.replace("\r\n", "\n"))
    out: dict[str, str] = {}
    for heading, body in found:
        key, n = heading, 1
        while key in out:
            n += 1
            key = f"{heading} ({n})"
        out[key] = body.strip()
    return preamble.strip(), out


def _checked(body: str) -> dt.date | None:
    found = cf.RE_CHECKED.findall(body)
    return cf.parse_date(found[0]) if found else None


def compare(name: str, old: str | None, new: str | None, today: dt.date, max_days: int) -> list[str]:
    """Problems with one platform file's change (old or new is None for an added or removed file)."""
    if new is None:
        return [f"{name}: the pull request deletes this platform file; only the maintainer removes a platform"]
    (old_intro, before), (new_intro, after) = _sections(old or ""), _sections(new)
    problems, touched = [], old is not None and old_intro != new_intro
    for heading, body in after.items():
        if heading.lower() in cf.UNDATED_SECTIONS or before.get(heading) == body:
            continue
        touched = True
        day, old_day = _checked(body), _checked(before.get(heading, ""))
        if not day:
            problems.append(f"{name}: [{heading}] changed but has no valid 'Checked:' date")
        elif old_day and day <= old_day:
            problems.append(f"{name}: [{heading}] changed but 'Checked: {day}' was not updated; "
                            "re-read the source page and set today's date")
        elif (today - day).days > max_days:
            problems.append(f"{name}: [{heading}] 'Checked: {day}' is {(today - day).days} days old "
                            f"(max {max_days} for a change); re-check the source")
    removed = [h for h in before if h not in after and h.lower() not in cf.UNDATED_SECTIONS]
    touched = touched or bool(removed)
    log_key = next((h for h in after if h.lower() == "change log"), None)
    old_log = next((b for h, b in before.items() if h.lower() == "change log"), None)
    if touched and (log_key is None or after[log_key] == old_log):
        problems.append(f"{name}: sections changed but '## Change log' has no new line")
    return problems


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _show(ref: str, path: str) -> str | None:
    try:
        return _git("show", f"{ref}:{path}")
    except subprocess.CalledProcessError:
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", required=True, help="branch the pull request merges into, e.g. origin/main")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--max-days", type=int, default=14)
    args = ap.parse_args(argv)

    base = _git("merge-base", args.base, "HEAD").strip()
    changed = [p for p in _git("diff", "-z", "--name-only", "--no-renames", base, "HEAD").split("\0") if p]
    platform_files = [p for p in changed if p.startswith(PLATFORMS)]
    sensitive = [p for p in changed if p.startswith(SENSITIVE)]
    if sensitive:
        print("Review by hand: this pull request changes files that steer agents or CI:")
        print("\n".join(f"  {p}" for p in sensitive) + "\n")

    problems = []
    for path in platform_files:
        problems += compare(Path(path).name, _show(base, path), _show("HEAD", path), args.today, args.max_days)
    if platform_files and "CHANGELOG.md" not in changed:
        problems.append("CHANGELOG.md: platform rules changed but CHANGELOG.md did not")

    if problems:
        print("\n".join(problems))
        print(f"\n{len(problems)} problem(s)")
        return 1
    print(f"pull request passes ({len(platform_files)} platform file(s) changed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
