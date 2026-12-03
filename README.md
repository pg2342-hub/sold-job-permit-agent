# sold-job-permit-agent

Demo page: https://pranavgudise.dev/sold-job-permit-agent/

[![ci](https://github.com/pg2342-hub/sold-job-permit-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/pg2342-hub/sold-job-permit-agent/actions/workflows/ci.yml)

A residential HVAC job is sold in ServiceTitan. Before an installer can go out, someone has to work out, for that address, whether a permit is needed, which ones, how to file, and what the packet must contain. The answer changes by city and by job: a new mini split is not a replacement, a $17,500 changeout crosses a filing threshold that a $9,800 one does not, a new outdoor unit adds a placement check, and work tied to an open remodel permit changes the route.

This build is a proof of concept for that step, plus the data a first discovery call would bring.

1. **Sold job to permit packet.** For each sold job (a synthetic ServiceTitan feed shaped like the public API: `jpm/v2` jobs, `sales/v2` estimates, `crm/v2` locations), Claude reads the city's own published permit pages and returns the permits, the filing route, the documents, and a word-for-word quote for every requirement. A guard checks each quote against a snapshot of the page and holds anything it cannot find. The write-back is a job note and a tag for the ops coordinator to approve; nothing is ever filed with a city.
2. **Permit delay map.** How long a residential HVAC permit actually takes to issue in Austin, Chicago and Orlando, computed from each city's open permit records (application date to issue date, last 12 months).

## Results

Filled in from the recorded runs (see `reports/`).

## How it is graded

30 sold jobs across five jurisdictions (Orlando FL, Austin TX, Chicago IL, Mecklenburg County NC, Portland OR), each labeled from the city's pages. Gate (golive-gate): at least 27 of 30 jobs pass on each of three runs, and zero critical failures. Critical: leaving out a required permit, an uncited or misquoted requirement, or anything other than an approval-pending status. The template checklist (one mechanical permit, the first route, the first document) is the baseline.

## Run it yourself

```
pip install -r requirements.txt
python scripts/snapshot_sources.py          # official pages -> sources/raw
python scripts/delay_map.py                 # city open data -> data/delay/summary.json
golive run golive.yml --agent agent:template_agent
ANTHROPIC_API_KEY=... python scripts/record_claude.py --run 1
```

In GitHub Actions: `refresh city data` (weekly) re-snapshots the pages and the delay map; `claude runs` records three live runs; `ci` replays the recorded runs through the same guard and gate on every push.

## Data

- ServiceTitan records are synthetic (made-up customers and street addresses in real cities), shaped like the public API. No ServiceTitan account was used.
- Permit rules come only from each city's own pages, snapshotted in `sources/raw` with the date in `sources/manifest.json`.
- Delay numbers come from the Austin, Chicago and Orlando open data portals (Socrata), cited in `data/delay/summary.json`.
