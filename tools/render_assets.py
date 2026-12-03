#!/usr/bin/env python3
"""Render .github/assets/banner.html to banner.png and social-preview.png with headless Chrome.

Usage: python tools/render_assets.py [--chrome PATH]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / ".github" / "assets"
TARGETS = [("banner.png", "", (1280, 420)), ("social-preview.png", "?v=social", (1280, 640))]
CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser",
]


def find_chrome(given: str | None) -> str:
    for c in [given] + CANDIDATES if given else CANDIDATES:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("Chrome not found: pass --chrome PATH")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chrome")
    chrome = find_chrome(ap.parse_args().chrome)
    page = (ASSETS / "banner.html").resolve().as_uri()
    for name, query, (w, h) in TARGETS:
        out = ASSETS / name
        subprocess.run([chrome, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--window-size={w},{h}", "--virtual-time-budget=4000",
                        f"--screenshot={out}", page + query], check=True, capture_output=True)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
