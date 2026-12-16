#!/usr/bin/env python3
"""Refresh the thesis views and downloads shown on the home page.

Reads the public HAL page with one ordinary request and writes _data/thesis_stats.json.
If HAL asks for a browser check or changes its page, the script stops without touching the
file: open the page yourself and edit the two numbers by hand.

Usage: python3 scripts/update_thesis_stats.py
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

THESIS_URL = "https://theses.hal.science/tel-05263492"
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "_data" / "thesis_stats.json"


def parse_metric(html: str, label: str) -> int:
    match = re.search(
        rf'<div class="metrics-views col-6">\s*<span>\s*([\d\s]+?)\s*</span>\s*<span>{label}</span>',
        html,
        re.IGNORECASE,
    )
    if not match:
        raise ValueError(f"'{label}' not found on the page")
    return int(re.sub(r"\s+", "", match.group(1)))


def main() -> None:
    try:
        request = Request(THESIS_URL, headers={"User-Agent": "thesis-stats-script/1.0"})
        with urlopen(request, timeout=30) as response:
            html = response.read().decode("utf-8", errors="replace")
        if "anubis_challenge" in html:
            raise ValueError("HAL is asking for a browser check")
        views = parse_metric(html, "Consultations")
        downloads = parse_metric(html, "Téléchargements")
    except (URLError, TimeoutError, ValueError) as error:
        sys.exit(f"Stats not updated: {error}.\nOpen {THESIS_URL} and edit {OUTPUT_PATH.name} by hand.")

    payload = {
        "views": views,
        "downloads": downloads,
        "source_url": THESIS_URL,
        "updated_at": date.today().isoformat(),
    }
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Updated: {views} views, {downloads} downloads")


if __name__ == "__main__":
    main()
