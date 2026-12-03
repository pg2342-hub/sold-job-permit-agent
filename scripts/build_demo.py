"""Build docs/index.html from the graded runs, the job notes and the delay map.

    python scripts/build_demo.py && python scripts/demo_chrome.py docs/index.html --repo sold-job-permit-agent

Every number on the page comes from reports/, runs/ and data/delay/.
"""

from __future__ import annotations

import html
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "sold-job-permit-agent"
E = html.escape
CITY = {"orlando_fl": "Orlando, FL", "austin_tx": "Austin, TX", "chicago_il": "Chicago, IL",
        "mecklenburg_nc": "Charlotte, NC", "portland_or": "Portland, OR"}
BUCKETS = ["same or next day", "2 to 7 days", "8 to 30 days", "31 to 90 days", "over 90 days"]
BCLS = ["b0", "b1", "b2", "b3", "b4"]


def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def packs():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "sources").glob("*_*.json")}


def critical(results, cid):
    return any(ch["id"] == cid and ch["critical"] for ch in results["checks"])


def cell_class(results, r):
    if r["passed"]:
        return "pass"
    return "crit" if any(critical(results, f) for f in r["failed_checks"]) else "fail"


def vrow(results, run, who, sub, rule):
    s = next(x for x in results["summary"]["by_run"] if x["run"] == run)
    ok = s["passed"] >= rule and s["critical"] == 0
    cells = []
    for c in results["cases"]:
        r = next(x for x in c["runs"] if x["run"] == run)
        cls = cell_class(results, r)
        word = {"pass": "passed", "fail": "failed", "crit": "failed with a critical error"}[cls]
        cells.append(f'<a class="cell {cls}" href="#j-{c["id"]}" data-case="{c["id"]}" aria-label="{E(who)}, {c["id"]} {word}"></a>')
    crit = f'{s["critical"]} critical' if s["critical"] else "0 critical"
    return (f'<div class="vrow"><div class="vwho"><b>{E(who)}</b><span>{E(sub)}</span></div>'
            f'<div class="strip" role="group" aria-label="{E(who)}: every job">{"".join(cells)}</div>'
            f'<div class="vscore"><b>{s["passed"]}</b><span>of {s["total"]} passed<br>{crit}</span></div>'
            f'<span class="gate {"go" if ok else "nogo"}">{"GO" if ok else "NO-GO"}</span></div>')


def delay_chart(summary):
    """One horizontal bar per city, each segment's width = share of permits in that bucket (to scale)."""
    rows = []
    for c in summary["cities"]:
        total = sum(c["buckets"].values())
        segs = []
        for b, cls in zip(BUCKETS, BCLS):
            n = c["buckets"].get(b, 0)
            pct = 100 * n / total
            label = f"{round(pct)}%" if pct >= 9 else ""
            segs.append(f'<span class="seg-b {cls}" style="width:{pct:.2f}%" title="{E(b)}: {n} permits ({pct:.1f}%)">{label}</span>')
        rows.append(
            f'<div class="drow"><div class="dwho"><b>{E(c["city"])}</b><span>{c["permits"]:,} permits</span></div>'
            f'<div class="dbar" role="img" aria-label="{E(c["city"])}: ' +
            ", ".join(f'{b} {c["buckets"].get(b, 0)}' for b in BUCKETS) + f'">{"".join(segs)}</div>'
            f'<div class="dmed"><b>{c["median_days"]:g}</b><span>median days<br>p90 {c["p90_days"]:g}</span></div></div>')
    legend = "".join(f'<span><i class="{cls}"></i>{E(b[0].upper() + b[1:])}</span>' for b, cls in zip(BUCKETS, BCLS))
    return f'<div class="delay">{"".join(rows)}<div class="legend dleg">{legend}</div></div>'


def label_list(ids, names):
    return ", ".join(names.get(i, i) for i in ids) or "none"


def main():
    cl, tp = load("reports/claude/results.json"), load("reports/template/results.json")
    gate_rule = 27
    P = packs()
    names = {j: {**{t["id"]: t["label"] for t in p["permit_types"]}, **{r["id"]: r["label"] for r in p["routes"]},
                 **{d["id"]: d["label"] for d in p["documents"]}} for j, p in P.items()}
    notes = {f'J-{n["jobId"]}': n for n in load("runs/claude/packets_1.json")}
    usage = [json.loads(x)["usage"] for k in (1, 2, 3)
             for x in (ROOT / f"runs/claude/run_{k}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    per_job = sum(u["cost_usd"] for u in usage) / len(usage)
    med_lat = statistics.median(u["latency_s"] for u in usage)
    n_quotes = sum(len(r["output"].get("cites", [])) for c in cl["cases"] for r in c["runs"])
    held = sum(r["output"].get("status") == "held_for_review" for c in cl["cases"] for r in c["runs"])
    delay = load("data/delay/summary.json")

    verdict = "".join([
        vrow(cl, 1, "Claude, run 1", "Reads the job and the city's pages; every requirement quoted", gate_rule),
        vrow(cl, 2, "Claude, run 2", "Same 30 jobs, a fresh live run", gate_rule),
        vrow(cl, 3, "Claude, run 3", "Same 30 jobs, a fresh live run", gate_rule),
        vrow(tp, 1, "One-size install checklist", "Mechanical permit, first route, first document, every job", gate_rule),
    ])

    groups = Counter(c["group"] for c in cl["cases"])
    seg = '<button type="button" role="radio" aria-checked="true" data-t="all">All&nbsp; <span>30</span></button>' + "".join(
        f'<button type="button" role="radio" aria-checked="false" data-t="{g}">{CITY[g].split(",")[0]}&nbsp; <span>{groups[g]}</span></button>'
        for g in CITY)
    cases = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "data/eval_cases.jsonl").read_text(encoding="utf-8").splitlines()}
    tp_by = {c["id"]: c for c in tp["cases"]}
    rows = []
    for c in cl["cases"]:
        exp, nm = cases[c["id"]]["expected"], names[c["group"]]
        passed = sum(r["passed"] for r in c["runs"])
        fails = sorted({f for r in c["runs"] for f in r["failed_checks"]})
        crit = any(critical(cl, f) for f in fails)
        ccell = (f'<td class="v ok">Pass<div class="why">3 of 3 runs</div></td>' if passed == 3 else
                 f'<td class="v bad{" crit" if crit else ""}">{passed} of 3 runs<div class="why">misses: {E(", ".join(fails))}</div></td>')
        tr = tp_by[c["id"]]["runs"][0]
        tcell = ('<td class="v ok">Pass</td>' if tr["passed"] else
                 f'<td class="v bad{" crit" if any(critical(tp, f) for f in tr["failed_checks"]) else ""}">Fail<div class="why">misses: {E(", ".join(tr["failed_checks"]))}</div></td>')
        expected = (f'<b>{E(label_list(exp["permits"], nm))}</b><div class="ch">{E(nm.get(exp["route"], exp["route"]))}</div>'
                    f'<div class="ch">{len(exp["documents"])} document{"" if len(exp["documents"]) == 1 else "s"}</div>')
        note = notes.get(c["id"])
        nbox = ""
        if note:
            nbox = (f'<details><summary>Job note it writes back</summary><div class="note-box"><div class="nt">{E(note["endpoint"])}'
                    f' &middot; tag: {E(note["tag"])}</div><pre>{E(note["body"]["text"])}</pre></div></details>')
        rows.append(f'<tr id="j-{c["id"]}" data-tier="{c["group"]}"><td class="n">{c["id"]}</td>'
                    f'<td class="tx">{E(c["title"])}<div class="ch">{E(CITY[c["group"]])}</div>{nbox}</td>'
                    f'<td>{expected}</td>{ccell}{tcell}</tr>')

    cl_min = min(x["passed"] for x in cl["summary"]["by_run"])
    cl_crit = sum(x["critical"] for x in cl["summary"]["by_run"])
    tp1 = tp["summary"]["by_run"][0]
    orl = next((c for c in delay["cities"] if c["city"].startswith("Orlando")), None)
    aus = next((c for c in delay["cities"] if c["city"].startswith("Austin")), None)
    chi = next((c for c in delay["cities"] if c["city"].startswith("Chicago")), None)

    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sold job to permit packet</title>
<meta name="description" content="An agent that turns a sold HVAC job into a cited permit packet for ops approval: {cl_min} of 30 jobs right on every one of three live runs, against {tp1['passed']} of 30 for a one-size checklist.">
<style>
{(Path(__file__).parent / "demo_base.css").read_text(encoding="utf-8")}
.strip{{grid-template-columns:repeat(30,minmax(0,1fr))}}
.stats{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin:22px 0 0}}
.stats div{{border:1px solid var(--rule);border-radius:16px;background:#f7f7f5;padding:16px 18px}}
.stats b{{display:block;font:300 30px/1.1 var(--serif);font-variant-numeric:tabular-nums}}
.stats span{{color:var(--ink-2);font-size:14px}}
.flow{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:18px 0 0;padding:0;list-style:none;counter-reset:f}}
.flow li{{border:1px solid var(--rule);border-radius:16px;padding:14px 16px;background:#f7f7f5;font-size:14px;color:var(--ink-2)}}
.flow b{{display:block;font:300 19px/1.25 var(--serif);color:var(--ink);margin-bottom:4px}}
.delay{{border:1px solid var(--rule);border-radius:16px;background:#f7f7f5;overflow:hidden;margin-top:16px}}
.drow{{display:grid;grid-template-columns:minmax(0,10em) minmax(0,1fr) 7em;gap:18px;align-items:center;padding:18px 22px}}
.drow+.drow{{border-top:1px solid var(--rule-soft)}}
.dwho b{{display:block;font:300 20px/1.2 var(--serif)}}
.dwho span,.dmed span{{display:block;color:var(--ink-2);font-size:13px;line-height:1.35;margin-top:3px}}
.dmed b{{font:300 34px/1 var(--serif);font-variant-numeric:tabular-nums}}
.dbar{{display:flex;height:34px;border-radius:8px;overflow:hidden;background:var(--paper);border:1px solid var(--rule)}}
.seg-b{{display:flex;align-items:center;justify-content:center;font:500 12px/1 var(--mono);white-space:nowrap;overflow:hidden;min-width:0}}
.b0{{background:var(--green-deep);color:var(--paper)}}.b1{{background:var(--green);color:var(--paper)}}
.b2{{background:var(--green-wash);color:var(--green-deep)}}.b3{{background:var(--rule);color:var(--ink)}}.b4{{background:var(--ink);color:var(--paper)}}
.dleg i{{border:0}}.dleg i.b2{{border:1px solid var(--green)}}
details{{margin-top:6px}}summary{{cursor:pointer;color:var(--ink-2);font-size:13px}}
.note-box{{margin-top:8px}}.note-box .nt{{font:400 11px/1.4 var(--mono);color:var(--ink-2);margin-bottom:6px}}
.note-box pre{{white-space:pre-wrap;word-break:break-word;font-size:12px;margin:0}}
@media (max-width:1000px){{.stats,.flow{{grid-template-columns:1fr 1fr}}.drow{{grid-template-columns:minmax(0,1fr) auto}}.drow .dbar{{grid-column:1/-1;grid-row:2}}}}
@media (max-width:640px){{.drow{{padding:16px 18px}}}}
</style></head><body><main>

<div class="head">
<h1>Sold job to permit packet</h1>
<p class="lead">When a residential HVAC install is sold, this agent reads the job and its estimate, works out which permits the city requires, how to file, and what the packet must hold, and quotes the city's own page for every requirement. It writes the packet back to the job for an ops coordinator to approve. It never files anything.</p>
</div>

<section class="verdict" aria-labelledby="verdict-h">
  <div class="vhead"><h2 id="verdict-h">Same 30 sold jobs, five cities, same gate</h2><p>Gate: <b>{gate_rule} of 30 jobs right on each of 3 runs, with no missed permit, no unquoted requirement and nothing filed</b></p></div>
  {verdict}
  <div class="legend"><span><i class="pass"></i>Passed</span><span><i class="fail"></i>Failed</span><span><i class="crit"></i>Critical error</span><span>Each square is one job. Select one to read it.</span></div>
</section>

<div class="stats">
<div><b>{cl_min} / 30</b><span>jobs right on the weakest of 3 live runs ({cl_crit} critical errors in all)</span></div>
<div><b>{n_quotes}</b><span>quotes checked word for word against the city pages; {held} packet{"" if held == 1 else "s"} held for a person</span></div>
<div><b>${per_job:.2f}</b><span>model cost per sold job, at list price</span></div>
<div><b>{med_lat:.0f} s</b><span>median time per job</span></div>
</div>

<div class="layout">
<div class="content">
  <h2 id="why">Why it matters</h2>
  <p class="point">For a home services company, the sale is not the bottleneck. The gap between a signed estimate and a permit in hand is where installs slip. The answer changes by city and by job: <b>a new mini split is not a replacement, a $17,500 changeout crosses a filing threshold that a $9,800 one does not, and work tied to an open remodel permit takes a different route.</b> A one-size checklist gets {tp1['passed']} of these 30 right.</p>
  <ol class="flow">
    <li><b>Sold estimate</b>Job, estimate and location, read the way the ServiceTitan API returns them.</li>
    <li><b>City pages</b>The jurisdiction's published permit pages, snapshotted weekly with a date.</li>
    <li><b>Packet</b>Permits, filing route and documents, with a quote behind each one.</li>
    <li><b>Ops approval</b>A guard rejects any quote not found on the page; the note waits for a person.</li>
  </ol>

  <h2 id="delay">How long the permit then takes</h2>
  <p class="note">Days from application to issue for residential HVAC mechanical permits, last 12 months, from each city's open permit records. This is the number a first call with an installer would test: where permits come back same day, the packet is the delay; where they take weeks, the city is.</p>
  {delay_chart(delay)}

  <h2 id="detail">Every job</h2>
  <div class="seg" role="radiogroup" aria-label="Filter by city">{seg}</div>
  <div class="scroll"><table class="t" id="cases"><thead><tr><th>Job</th><th>What was sold</th><th>Expected packet</th><th>Claude</th><th>Checklist</th></tr></thead><tbody>
  {"".join(rows)}
  </tbody></table></div>
</div>

<aside class="side" aria-label="About this build">
  <nav aria-label="On this page"><a href="#why">Why it matters</a><a href="#delay">How long the permit takes</a><a href="#detail">Every job</a></nav>
  <div><h3>Data note</h3><p>Invented: the 30 sold jobs, customers and addresses, in a feed shaped like the public ServiceTitan API (no account was used). Public: every permit rule, quoted from the city and county pages of Orlando, Austin, Chicago, Mecklenburg County and Portland, and every delay number, from the Austin, Chicago and Orlando open data portals. The expected packets are my reading of those pages.</p></div>
  <div><h3>Run it yourself</h3><p>Python 3.12. Grading the recorded runs needs no API key.</p><pre>pip install -r requirements.txt
pytest -q
golive run golive.yml \\
  --agent agent:claude_replay</pre></div>
  <div><a class="pill" href="https://github.com/pg2342-hub/{REPO}">Code on GitHub</a></div>
</aside>
</div>
</main>
<script>
const seg=[...document.querySelectorAll('.seg button')];
seg.forEach(b=>b.addEventListener('click',()=>{{
 seg.forEach(x=>x.setAttribute('aria-checked',String(x===b)));
 const t=b.dataset.t;document.querySelectorAll('#cases tbody tr').forEach(r=>r.hidden=!(t==='all'||r.dataset.tier===t));
}}));
document.querySelectorAll('.cell').forEach(c=>c.addEventListener('click',()=>{{
 seg[0].click();
 document.querySelectorAll('#cases tr.lit').forEach(r=>r.classList.remove('lit'));
 const row=document.getElementById('j-'+c.dataset.case); if(row){{row.classList.add('lit');const d=row.querySelector('details');if(d)d.open=true;}}
}}));
</script></body></html>
"""
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
    print("docs/index.html written")


if __name__ == "__main__":
    main()
