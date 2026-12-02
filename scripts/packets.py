"""Write the job notes the pilot would post back to ServiceTitan for one run (mocked write-back).

    python scripts/packets.py --run 1     # writes runs/claude/packets_1.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from permit.data import job_view  # noqa: E402
from permit.guard import finalize  # noqa: E402
from permit.writeback import packet  # noqa: E402


def main(run: int) -> None:
    rows = [json.loads(x) for x in (ROOT / "runs" / "claude" / f"run_{run}.jsonl").read_text(encoding="utf-8").splitlines()]
    out = []
    for r in rows:
        view = job_view(r["jobId"])
        out.append({"jobId": r["jobId"], **packet(view, finalize(r["decision"], view["jurisdiction"]))})
    (ROOT / "runs" / "claude" / f"packets_{run}.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=int, default=1)
    main(ap.parse_args().run)
