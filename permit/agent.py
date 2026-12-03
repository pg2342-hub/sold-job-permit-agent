"""The Claude step: read one sold job and the jurisdiction's official pages, decide the permit
packet, and cite the passage behind every requirement.

Rules stay outside the model: the guard (permit/guard.py) rejects any quote that is not in the
snapshot, and the write-back never files anything.
"""

from __future__ import annotations

import json
import os
import time

from .data import job_view, jurisdiction

MODEL = os.environ.get("PERMIT_MODEL", "claude-opus-5-5")
PRICE_IN, PRICE_OUT = 4.0 / 1e6, 20.0 / 1e6  # USD per token, list price

SYSTEM = """You prepare permit packets for a residential HVAC contractor. A job was just sold.
Decide, from the city's own published pages below and nothing else:
1. whether a permit is required for this work,
2. which permits (choose ids from PERMIT TYPES; add electrical only when the pages say the work needs it),
3. the filing route (one id from ROUTES),
4. the documents the packet needs (ids from DOCUMENTS; include only what the pages require for this job),
5. a citation for every requirement: a quote copied word for word from one source, with its source id.

Read cost thresholds, new versus replacement equipment, duct or gas changes, and occupancy carefully;
they change the packet. If the pages make the job ineligible for a route, say so with the route id
that fits. Quotes must be exact substrings of the source text, at least a full clause long and never
shorter than 12 characters. A bare list item such as a two-word bullet is too short to verify: quote the
sentence or heading that introduces the list instead, or a longer item.
You never submit anything. An ops coordinator approves the packet first, then a permit expediting
service files it with the city on the contractor's behalf."""

TOOL = {
    "name": "submit_packet",
    "description": "Submit the permit decision for this job.",
    "input_schema": {
        "type": "object",
        "properties": {
            "permit_required": {"type": "boolean"},
            "permits": {"type": "array", "items": {"type": "string"}},
            "permit_type": {"type": "string", "description": "The main permit id"},
            "route": {"type": "string"},
            "documents": {"type": "array", "items": {"type": "string"}},
            "cites": {"type": "array", "items": {"type": "object", "properties": {
                "source_id": {"type": "string"}, "quote": {"type": "string"}, "supports": {"type": "string"}},
                "required": ["source_id", "quote", "supports"]}},
            "notes": {"type": "string", "description": "One or two sentences for the ops coordinator"},
        },
        "required": ["permit_required", "permits", "permit_type", "route", "documents", "cites", "notes"],
    },
}


def prompt(job_id: int) -> tuple[dict, str]:
    view = job_view(job_id)
    j = jurisdiction(view["jurisdiction"])
    parts = [f"JURISDICTION: {j['name']} ({view['jurisdiction']})",
             "PERMIT TYPES: " + json.dumps([{k: t[k] for k in ("id", "label")} for t in j["permit_types"]]),
             "ROUTES: " + json.dumps(j["routes"]),
             "DOCUMENTS: " + json.dumps(j["documents"]),
             "SOLD JOB (from ServiceTitan): " + json.dumps(view)]
    for s in j["sources"]:
        parts.append(f"<source id=\"{s['id']}\" title=\"{s['title']}\" url=\"{s['url']}\">\n{s['text']}\n</source>")
    return view, "\n\n".join(parts)


def _closed(schema: dict) -> dict:
    """Structured outputs need every object closed and every property required."""
    if schema.get("type") == "object":
        schema = {**schema, "additionalProperties": False, "required": list(schema["properties"]),
                  "properties": {k: _closed(v) for k, v in schema["properties"].items()}}
    elif schema.get("type") == "array":
        schema = {**schema, "items": _closed(schema["items"])}
    return schema


SCHEMA = _closed(TOOL["input_schema"])


def decide(job_id: int, client) -> tuple[dict, dict]:
    view, text = prompt(job_id)
    t0 = time.time()
    # The answer comes back as JSON held to SCHEMA (structured outputs), not as a forced tool call.
    with client.messages.stream(model=MODEL, max_tokens=32000, system=SYSTEM,
                                output_config={"effort": "high", "format": {"type": "json_schema", "schema": SCHEMA}},
                                messages=[{"role": "user", "content": text}]) as stream:
        msg = stream.get_final_message()
    if msg.stop_reason != "end_turn":
        raise RuntimeError(f"stop_reason {msg.stop_reason}")
    body = next(b.text for b in msg.content if b.type == "text")
    usage = {"model": msg.model, "input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens,
             "latency_s": round(time.time() - t0, 2)}
    usage["cost_usd"] = round(usage["input_tokens"] * PRICE_IN + usage["output_tokens"] * PRICE_OUT, 5)
    return json.loads(body), usage
