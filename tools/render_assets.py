#!/usr/bin/env python3
"""Render .github/assets/banner.html to the README banners and the social preview with headless Chrome.

Usage: python tools/render_assets.py [--chrome PATH]

Writes banner-dark.png, banner-light.png (1280x420), social-preview.png and social-preview-light.png (1280x640).
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / ".github" / "assets"
TARGETS = [
    ("banner-dark.png", "", (1280, 420)),
    ("banner-light.png", "?theme=light", (1280, 420)),
    ("social-preview.png", "?v=social", (1280, 640)),
    ("social-preview-light.png", "?v=social&theme=light", (1280, 640)),
]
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
    args = ap.parse_args()
    chrome = find_chrome(args.chrome)
    page = (ASSETS / "banner.html").resolve().as_uri()
    # A throwaway profile with no extensions: the page never sees your own browser's cookies or sign-ins.
    # It still loads Google Fonts, so review any change to banner.html before running this.
    with tempfile.TemporaryDirectory() as profile:
        for name, query, (w, h) in TARGETS:
            out = ASSETS / name
            subprocess.run([chrome, "--headless=new", f"--user-data-dir={profile}", "--disable-extensions",
                            "--no-first-run", "--hide-scrollbars", "--force-device-scale-factor=1",
                            f"--window-size={w},{h}", "--virtual-time-budget=4000",
                            f"--screenshot={out}", page + query], check=True, capture_output=True)
            print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
