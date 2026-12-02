"""Template reader: the one-size checklist many shops start from. Every sold install gets a
mechanical permit, the city's first listed route and its first listed document, cited to the first
line of the first source. No reading of thresholds, new versus replacement, or occupancy."""

from __future__ import annotations

from .data import job_view, jurisdiction


def template(job_id: int) -> dict:
    view = job_view(job_id)
    j = jurisdiction(view["jurisdiction"])
    first = j["sources"][0]
    line = next((x for x in first["text"].split("\n") if len(x) >= 20), first["title"])
    main = j["permit_types"][0]["id"]
    return {"permit_required": True, "permits": [main], "permit_type": main, "route": j["routes"][0]["id"],
            "documents": [j["documents"][0]["id"]],
            "cites": [{"source_id": first["id"], "quote": line[:200], "supports": "permit required"}],
            "notes": "Standard install checklist."}
