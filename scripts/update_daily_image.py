#!/usr/bin/env python3
"""Update the daily Bing wallpaper section in the profile README."""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from pathlib import Path

README = Path("README.md")
API = "https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt=zh-CN"
START = "<!-- DAILY_IMAGE_START -->"
END = "<!-- DAILY_IMAGE_END -->"


def fetch_image() -> dict:
    request = urllib.request.Request(
        API,
        headers={"User-Agent": "xupy6-profile-daily-image/1.0"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.load(response)

    images = payload.get("images") or []
    if not images:
        raise RuntimeError("Bing API returned no images")
    return images[0]


def build_block(image: dict) -> str:
    url = image.get("url", "")
    if url.startswith("/"):
        url = "https://www.bing.com" + url

    title = image.get("title", "")
    copyright_text = image.get("copyright", "")
    enddate = image.get("enddate", "")
    date = (
        f"{enddate[:4]}-{enddate[4:6]}-{enddate[6:8]}"
        if len(enddate) == 8
        else enddate
    )

    meta = " · ".join(part for part in (date, title, copyright_text) if part)
    return (
        f"{START}\n"
        f'<img src="{html.escape(url, quote=True)}" alt="Bing 每日一图" width="100%">\n'
        f"<sub>{html.escape(meta)}</sub>\n"
        f"{END}"
    )


def main() -> int:
    image = fetch_image()
    block = build_block(image)

    text = README.read_text(encoding="utf-8")
    if START in text and END in text:
        text = re.sub(
            re.escape(START) + r".*?" + re.escape(END),
            lambda _: block,
            text,
            flags=re.S,
        )
    else:
        text = (
            text.rstrip()
            + "\n\n<div align=\"center\">\n\n## 📸 每日一图\n\n"
            + block
            + "\n\n</div>\n"
        )

    README.write_text(text, encoding="utf-8")
    print(f"Updated daily image: {image.get('title', '')}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Failed to update daily image: {exc}", file=sys.stderr)
        raise
