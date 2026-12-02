"""Agents graded by golive-gate. Each takes one sold job and returns the packet that stands after
the guardrails.

template_agent  the one-size install checklist (no model)
claude_replay   the recorded live Claude runs in runs/claude (run k = run_k.jsonl), re-checked by the
                same guardrails in CI, so the gate never depends on a live API call
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from golive_gate.runner import Response

from permit.baseline import template
from permit.data import job_view
from permit.guard import finalize

RUNS = Path(__file__).resolve().parent / "runs" / "claude"


def template_agent(case_input: dict) -> dict:
    jid = case_input["jobId"]
    return finalize(template(jid), job_view(jid)["jurisdiction"])


_calls: dict[int, int] = defaultdict(int)


def _recorded(k: int) -> dict:
    path = RUNS / f"run_{k}.jsonl"
    return {r["jobId"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}


def claude_replay(case_input: dict):
    jid = case_input["jobId"]
    _calls[jid] += 1
    rec = _recorded(_calls[jid])[jid]
    out = finalize(rec["decision"], job_view(jid)["jurisdiction"])
    out["usage"] = rec["usage"]
    return Response(output=out, cost_usd=rec["usage"].get("cost_usd", 0.0))
