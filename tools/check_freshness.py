#!/usr/bin/env python3
"""Check the policy pack: every section has a source and a checked date, nothing is
stale, and quotes stay short.

Usage:
    python tools/check_freshness.py [--max-age DAYS] [--today YYYY-MM-DD] [DIR]

Exit status 0 when every file passes, 1 when any problem is found.

What it does NOT check: whether a quote still matches the platform's live page.
That is the refresh (skills/ai-content-policy/REFRESH.md), done by a person or an
agent with a browser.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parent.parent / "skills" / "ai-content-policy" / "platforms"
UNDATED_SECTIONS = {"change log", "not covered yet"}
MAX_QUOTE_WORDS = 30

RE_LAST = re.compile(r"^Last refresh:\s*(\S+)\s*$", re.M)
RE_SOURCE = re.compile(r"^Source:\s*(https://\S+)", re.M)
RE_CHECKED = re.compile(r"^Checked:\s*(\S+)\s*$", re.M)
RE_ITEM_START = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")
CURLY = str.maketrans({"“": '"', "”": '"'})


@dataclass
class Result:
    problems: list[str] = field(default_factory=list)

    def add(self, path: Path, msg: str) -> None:
        self.problems.append(f"{path.name}: {msg}")


def parse_date(text: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


def strip_fences(text: str) -> str:
    """Blank out fenced code blocks so their lines cannot fake headings or quotes."""
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append("")
        else:
            out.append("" if fenced else line)
    return "\n".join(out)


def sections(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Return (text before the first '## ', [(heading, body), ...])."""
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    return parts[0], [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def blocks(body: str) -> list[str]:
    """Split text into paragraphs and list items (an item keeps its indented continuation lines)."""
    found, current = [], []
    for line in body.splitlines():
        if not line.strip():
            if current:
                found.append(" ".join(current))
            current = []
        elif RE_ITEM_START.match(line) and current:
            found.append(" ".join(current))
            current = [line.strip()]
        else:
            current.append(line.strip())
    if current:
        found.append(" ".join(current))
    return found


def check_quotes(path: Path, where: str, body: str, result: Result) -> None:
    for block in blocks(body):
        if block.count('"') % 2:
            result.add(path, f"[{where}] odd number of quote marks: {block[:60]}...")
            continue
        for quote in re.findall(r'"([^"]*)"', block):
            words = len(quote.split())
            if words > MAX_QUOTE_WORDS:
                result.add(path, f"[{where}] quote of {words} words (max {MAX_QUOTE_WORDS}): \"{quote[:40]}...\"")


def check_file(path: Path, today: dt.date, max_age: int, result: Result) -> None:
    text = strip_fences(path.read_text(encoding="utf-8").replace("\r\n", "\n").translate(CURLY))
    preamble, found = sections(text)

    last_match = RE_LAST.search(preamble)
    last = parse_date(last_match.group(1)) if last_match else None
    if not last:
        result.add(path, "missing or invalid 'Last refresh: YYYY-MM-DD' before the first section")
    elif last > today:
        result.add(path, f"'Last refresh' {last} is in the future")

    check_quotes(path, "intro", preamble, result)
    if not found:
        result.add(path, "no '## ' sections")

    newest = None
    for heading, body in found:
        check_quotes(path, heading, body, result)
        if heading.lower() in UNDATED_SECTIONS:
            continue
        if not RE_SOURCE.search(body):
            result.add(path, f"[{heading}] missing 'Source: https://...'")
        checked_lines = RE_CHECKED.findall(body)
        if len(checked_lines) > 1:
            result.add(path, f"[{heading}] more than one 'Checked:' line")
        day = parse_date(checked_lines[0]) if checked_lines else None
        if not day:
            result.add(path, f"[{heading}] missing or invalid 'Checked: YYYY-MM-DD'")
            continue
        newest = max(newest, day) if newest else day
        if day > today:
            result.add(path, f"[{heading}] checked date {day} is in the future")
        elif (today - day).days > max_age:
            result.add(path, f"[{heading}] stale: checked {day}, {(today - day).days} days ago (max {max_age})")

    if last and newest and last < newest:
        result.add(path, f"'Last refresh' {last} is older than the newest 'Checked' date {newest}")


def run(folder: Path, today: dt.date, max_age: int) -> Result:
    result = Result()
    files = sorted(folder.glob("*.md"))
    if not files:
        result.problems.append(f"no platform files in {folder}")
    for path in files:
        check_file(path, today, max_age, result)
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", nargs="?", type=Path, default=DEFAULT_DIR)
    ap.add_argument("--max-age", type=int, default=30, help="days before a section counts as stale (default 30)")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    args = ap.parse_args(argv)

    result = run(args.folder, args.today, args.max_age)
    if result.problems:
        print("\n".join(result.problems))
        print(f"\n{len(result.problems)} problem(s)")
        return 1
    print("all platform files pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
