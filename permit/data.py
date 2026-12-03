"""Loads the mock ServiceTitan feed and the jurisdiction source packs."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ST = ROOT / "data" / "servicetitan"
SOURCES = ROOT / "sources"


@lru_cache
def feed() -> dict:
    """Jobs, sold estimates and locations, shaped like the public ServiceTitan API responses
    (jpm/v2 jobs, sales/v2 estimates, crm/v2 locations). Synthetic records."""
    return {
        "jobs": {j["id"]: j for j in json.loads((ST / "jobs.json").read_text(encoding="utf-8"))["data"]},
        "estimates": {e["jobId"]: e for e in json.loads((ST / "estimates.json").read_text(encoding="utf-8"))["data"]},
        "locations": {loc["id"]: loc for loc in json.loads((ST / "locations.json").read_text(encoding="utf-8"))["data"]},
    }


RAW = SOURCES / "raw"


@lru_cache
def jurisdiction(key: str) -> dict:
    """The jurisdiction's pack: permit types, routes and documents to choose from, plus the text of
    each official source page as snapshotted by scripts/snapshot_sources.py."""
    j = json.loads((SOURCES / f"{key}.json").read_text(encoding="utf-8"))
    for s in j["sources"]:
        path = RAW / f"{s['id']}.txt"
        s["text"] = path.read_text(encoding="utf-8") if path.exists() else ""
    return j


def jurisdictions() -> list[str]:
    return sorted(p.stem for p in SOURCES.glob("*.json") if p.stem != "manifest")


def job_view(job_id: int) -> dict:
    """What the agent sees for one sold job: the job, the sold estimate lines and the address."""
    f = feed()
    job = f["jobs"][job_id]
    est = f["estimates"][job_id]
    loc = f["locations"][job["locationId"]]
    return {
        "jobId": job["id"],
        "jobNumber": job["jobNumber"],
        "businessUnit": job["businessUnitName"],
        "jobType": job["jobTypeName"],
        "summary": job["summary"],
        "soldOn": est["soldOn"],
        "items": [{"sku": i["sku"]["name"], "description": i["description"], "qty": i["qty"], "total": i["total"]}
                  for i in est["items"]],
        "soldSubtotal": est["subtotal"],
        "address": loc["address"],
        "jurisdiction": loc["customFields"][0]["value"],
    }
