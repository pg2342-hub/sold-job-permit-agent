"""What goes back to the job in ServiceTitan: a job note and a tag (mocked; shaped like
POST jpm/v2/jobs/{id}/notes). Nothing is filed with a city."""

from __future__ import annotations

from .data import jurisdiction

TAGS = {
    "awaiting_ops_approval": "Permit packet ready: ops approval needed",
    "no_permit_needed": "No permit needed (cited)",
    "held_for_review": "Permit check held for review",
}


def packet(view: dict, out: dict) -> dict:
    j = jurisdiction(view["jurisdiction"])
    types = {t["id"]: t["label"] for t in j["permit_types"]}
    docs = {d["id"]: d["label"] for d in j["documents"]}
    lines = [f"{j['name']}: " + ("permit required, " + types.get(out.get("permit_type"), "?") if out.get("permit_required") else "no permit required")]
    for d in out.get("documents", []) if out.get("permit_required") else []:
        lines.append(f"[ ] {docs.get(d, d)}")
    for c in out.get("cites", []):
        lines.append(f"Source: {c.get('source_id')} \"{c.get('quote', '')[:160]}\"")
    return {
        "endpoint": f"POST /jpm/v2/tenant/{{tenant}}/jobs/{view['jobId']}/notes",
        "body": {"text": "\n".join(lines), "pinToTop": out["status"] != "no_permit_needed"},
        "tag": TAGS[out["status"]],
        "status": out["status"],
    }
