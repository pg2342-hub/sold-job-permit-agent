"""Snapshot the official permit pages each jurisdiction pack cites (HTML and PDF) as plain text.

    python scripts/snapshot_sources.py      # writes sources/raw/<source id>.txt and sources/manifest.json

The agent reads these snapshots, and the guard checks every quote against them, so a decision can
only cite what the city actually published on the day of the snapshot.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import re
import sys
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from permit.data import SOURCES, jurisdictions  # noqa: E402

RAW = SOURCES / "raw"
UA = {"User-Agent": "Mozilla/5.0 (compatible; sold-job-permit-agent; +https://github.com/pg2342-hub/sold-job-permit-agent)"}


def html_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "svg", "header", "footer", "nav", "form", "iframe"]):
        t.decompose()
    main = soup.find("main") or soup.find(attrs={"role": "main"}) or soup.body or soup
    lines = [re.sub(r"\s+", " ", x).strip() for x in main.get_text("\n").split("\n")]
    return "\n".join(x for x in lines if x)


def pdf_text(data: bytes) -> str:
    r = PdfReader(io.BytesIO(data))
    lines = []
    for page in r.pages:
        for x in (page.extract_text() or "").split("\n"):
            x = re.sub(r"\s+", " ", x).strip()
            if x:
                lines.append(x)
    return "\n".join(lines)


def get(url: str) -> requests.Response:
    for attempt in range(4):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(url)


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest, failed = {}, []
    for key in jurisdictions():
        pack = json.loads((SOURCES / f"{key}.json").read_text(encoding="utf-8"))
        for s in pack["sources"]:
            try:
                r = get(s["url"])
                is_pdf = s["url"].lower().endswith(".pdf") or "pdf" in r.headers.get("content-type", "")
                text = pdf_text(r.content) if is_pdf else html_text(r.text)
            except Exception as exc:  # noqa: BLE001 - recorded and reported
                failed.append(f"{s['id']}: {exc}")
                continue
            (RAW / f"{s['id']}.txt").write_text(text + "\n", encoding="utf-8")
            manifest[s["id"]] = {"url": s["url"], "fetched": dt.date.today().isoformat(), "chars": len(text),
                                 "sha256": hashlib.sha256(text.encode()).hexdigest()[:16]}
            print(f"{s['id']}: {len(text)} chars")
    (SOURCES / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for f in failed:
        print("FAILED", f)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
