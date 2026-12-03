"""Permit delay map: how long a residential HVAC permit takes to issue, by city, from each city's
own open permit records (Socrata SODA API, no key needed).

    python scripts/delay_map.py            # writes data/delay/summary.json

Window: permits issued in the 12 months before --end (default: the first day of this month).
Days to issue = issue date minus application date, in calendar days.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "delay" / "summary.json"

HVAC_WORDS = ["FURNACE", "AIR CONDITION", "A/C", "HVAC", "CONDENSER", "HEAT PUMP", "AIR HANDLER", "BOILER", "CHANGE OUT", "CHANGEOUT"]

CITIES = [
    {
        "city": "Austin, TX",
        "dataset": "Issued Construction Permits",
        "url": "https://data.austintexas.gov/resource/3syk-w9eu.json",
        "page": "https://data.austintexas.gov/d/3syk-w9eu",
        "applied": "applieddate",
        "issued": "issue_date",
        "where": "permittype='MP' AND permit_class_mapped='Residential' AND work_class='Change Out'",
        "scope": "Residential mechanical permits with work class Change Out",
    },
    {
        "city": "Chicago, IL",
        "dataset": "Building Permits",
        "url": "https://data.cityofchicago.org/resource/ydr8-5enu.json",
        "page": "https://data.cityofchicago.org/d/ydr8-5enu",
        "applied": "application_start_date",
        "issued": "issue_date",
        "where": "work_type='Mechanical Work' AND ("
        + " OR ".join(f"upper(work_description) like '%{w}%'" for w in HVAC_WORDS)
        + ")",
        "scope": "Permits with work type Mechanical Work whose description names HVAC equipment",
    },
    {
        "city": "Orlando, FL",
        "dataset": "Permit Applications",
        "url": "https://data.cityoforlando.net/resource/ryhf-m453.json",
        "page": "https://data.cityoforlando.net/d/ryhf-m453",
        "applied": "processed_date",
        "issued": "issue_permit_date",
        "where": "application_type='Mechanical Permit' AND plan_review_type='Residential 1/2' AND worktype in ('Repair', 'Alteration')",
        "scope": "Mechanical permits on existing one and two family homes (work types Repair and Alteration)",
    },
]


def fetch(url: str, params: dict) -> list[dict]:
    # %20 for spaces: one city firewall rejects "+" encoded queries
    full = url + "?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    for attempt in range(4):
        try:
            req = urllib.request.Request(full, headers={"User-Agent": "sold-job-permit-agent (github.com/pg2342-hub)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())
        except Exception:  # noqa: BLE001 - retried, then raised
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    return []


def pct(xs: list[int], p: float) -> float:
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return round(xs[lo] + (xs[hi] - xs[lo]) * (k - lo), 1)


def city_summary(c: dict, start: str, end: str) -> dict:
    where = f"({c['where']}) AND {c['issued']} >= '{start}' AND {c['issued']} < '{end}' AND {c['applied']} IS NOT NULL"
    rows, offset = [], 0
    while True:
        page = fetch(c["url"], {"$select": f"{c['applied']},{c['issued']}", "$where": where, "$limit": 50000, "$offset": offset, "$order": f"{c['issued']}"})
        rows += page
        if len(page) < 50000:
            break
        offset += 50000
    days = []
    for r in rows:
        try:
            a = dt.date.fromisoformat(r[c["applied"]][:10])
            i = dt.date.fromisoformat(r[c["issued"]][:10])
        except (KeyError, TypeError, ValueError):
            continue
        d = (i - a).days
        if 0 <= d <= 730:
            days.append(d)
    hist = {}
    for lo, hi, label in [(0, 1, "same or next day"), (2, 7, "2 to 7 days"), (8, 30, "8 to 30 days"), (31, 90, "31 to 90 days"), (91, 730, "over 90 days")]:
        hist[label] = sum(lo <= d <= hi for d in days)
    return {
        "city": c["city"], "dataset": c["dataset"], "source": c["page"], "scope": c["scope"],
        "permits": len(days), "dropped": len(rows) - len(days),
        "median_days": statistics.median(days) if days else None,
        "p75_days": pct(days, 0.75) if days else None,
        "p90_days": pct(days, 0.90) if days else None,
        "share_within_1_day": round(sum(d <= 1 for d in days) / len(days), 3) if days else None,
        "buckets": hist,
        "pulled_on": dt.date.today().isoformat(),
    }


def main(end: str | None) -> None:
    end_d = dt.date.fromisoformat(end) if end else dt.date.today().replace(day=1)
    start_d = end_d.replace(year=end_d.year - 1)
    out = {"window": {"issued_from": start_d.isoformat(), "issued_before": end_d.isoformat()},
           "pulled_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "cities": []}
    prev = {}
    if OUT.exists():
        prev = {c["city"]: c for c in json.loads(OUT.read_text(encoding="utf-8")).get("cities", [])}
    for c in CITIES:
        try:
            s = city_summary(c, start_d.isoformat(), end_d.isoformat())
            s["pulled_by"] = "GitHub Actions"
        except Exception as exc:  # noqa: BLE001 - some city firewalls refuse cloud runners
            if c["city"] not in prev:
                print(f"{c['city']}: FAILED ({exc}); no earlier pull to keep")
                continue
            s = prev[c["city"]]
            print(f"{c['city']}: FAILED ({exc}); kept the pull from {s.get('pulled_on', 'earlier')}")
        print(f"{s['city']}: {s['permits']} permits, median {s['median_days']} days, p90 {s['p90_days']}")
        out["cities"].append(s)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--end", help="YYYY-MM-DD, exclusive; default the first day of this month")
    main(ap.parse_args().end)
