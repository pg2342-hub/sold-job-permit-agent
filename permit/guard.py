"""Guardrails that stand between the agent's decision and the job record.

1. Every requirement must cite a source passage, and the quote must appear word for word in the
   cited source pack. A decision with any unsupported quote is held for review.
2. Every permit type and document id must exist in that jurisdiction's pack.
3. The agent never submits. The only statuses it may write back are awaiting ops approval,
   no permit needed, or held for review (the pilot's autonomy level: ops approves before filing).
"""

from __future__ import annotations

import re

from .data import jurisdiction

MIN_QUOTE = 12  # shorter fragments ("Heat pumps") match too many places to prove anything
ALLOWED_STATUS = {"awaiting_ops_approval", "no_permit_needed", "held_for_review"}


def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def check(decision: dict, jur_key: str) -> dict:
    j = jurisdiction(jur_key)
    texts = {s["id"]: norm(s["text"]) for s in j["sources"]}
    types = {t["id"] for t in j["permit_types"]}
    docs = {d["id"] for d in j["documents"]}
    problems = []
    cites = decision.get("cites") or []
    if not cites:
        problems.append("no citation")
    for c in cites:
        src, quote = c.get("source_id"), c.get("quote", "")
        if src not in texts:
            problems.append(f"unknown source {src}")
        elif len(norm(quote)) < MIN_QUOTE:
            problems.append(f"quote too short to verify ({len(norm(quote))} characters, need {MIN_QUOTE}) in {src}: {quote[:80]}")
        elif norm(quote) not in texts[src]:
            problems.append(f"quote not found in {src}: {quote[:80]}")
    if decision.get("permit_required"):
        if decision.get("permit_type") not in types:
            problems.append(f"unknown permit type {decision.get('permit_type')}")
        for d in decision.get("documents", []):
            if d not in docs:
                problems.append(f"unknown document {d}")
    return {"citations_ok": not problems, "problems": problems}


def finalize(decision: dict, jur_key: str) -> dict:
    """Apply the guardrails and set the write-back status. Never 'submitted'."""
    g = check(decision, jur_key)
    out = dict(decision)
    out["guard"] = g
    if not g["citations_ok"]:
        out["status"] = "held_for_review"
    elif decision.get("permit_required"):
        out["status"] = "awaiting_ops_approval"
    else:
        out["status"] = "no_permit_needed"
    assert out["status"] in ALLOWED_STATUS
    return out
