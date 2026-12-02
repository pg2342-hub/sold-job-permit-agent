import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from permit import guard  # noqa: E402
from permit.data import RAW, job_view, jurisdiction, jurisdictions  # noqa: E402
from permit.writeback import packet  # noqa: E402

CASES = [json.loads(x) for x in (ROOT / "data" / "eval_cases.jsonl").read_text().splitlines()]


def test_thirty_cases_across_five_jurisdictions():
    assert len(CASES) == 30
    assert sorted({c["group"] for c in CASES}) == jurisdictions()
    assert len(jurisdictions()) == 5


def test_labels_use_ids_from_each_pack():
    for c in CASES:
        j = jurisdiction(c["group"])
        e = c["expected"]
        types = {t["id"] for t in j["permit_types"]}
        assert set(e["permits"]) | set(e.get("optional_permits", [])) <= types
        assert e["route"] in {r["id"] for r in j["routes"]}
        docs = {d["id"] for d in j["documents"]}
        assert set(e["documents"]) | set(e.get("must_not", [])) <= docs
        assert job_view(c["input"]["jobId"])["jurisdiction"] == c["group"]


def _fake_pack(monkeypatch):
    pack = {"name": "Test City", "sources": [{"id": "s1", "title": "t", "url": "u", "text": "A mechanical permit is required to replace a furnace."}],
            "permit_types": [{"id": "mechanical", "label": "m"}], "routes": [{"id": "r", "label": "r"}], "documents": [{"id": "d", "label": "d"}]}
    monkeypatch.setattr(guard, "jurisdiction", lambda key: pack)


def test_guard_accepts_exact_quote(monkeypatch):
    _fake_pack(monkeypatch)
    out = guard.finalize({"permit_required": True, "permit_type": "mechanical", "documents": ["d"],
                          "cites": [{"source_id": "s1", "quote": "mechanical permit is required to replace a furnace"}]}, "x")
    assert out["status"] == "awaiting_ops_approval"


def test_guard_holds_invented_quote(monkeypatch):
    _fake_pack(monkeypatch)
    out = guard.finalize({"permit_required": True, "permit_type": "mechanical", "documents": ["d"],
                          "cites": [{"source_id": "s1", "quote": "no permit is needed for furnace replacement"}]}, "x")
    assert out["status"] == "held_for_review"


def test_guard_holds_unknown_document(monkeypatch):
    _fake_pack(monkeypatch)
    out = guard.finalize({"permit_required": True, "permit_type": "mechanical", "documents": ["made_up"],
                          "cites": [{"source_id": "s1", "quote": "mechanical permit is required to replace a furnace"}]}, "x")
    assert out["status"] == "held_for_review"


def test_never_files(monkeypatch):
    _fake_pack(monkeypatch)
    for d in ({"permit_required": True, "permit_type": "mechanical", "documents": [], "cites": []},
              {"permit_required": False, "cites": [{"source_id": "s1", "quote": "A mechanical permit is required"}]}):
        assert guard.finalize(d, "x")["status"] in guard.ALLOWED_STATUS


@pytest.mark.skipif(not any(RAW.glob("*.txt")), reason="source snapshots not pulled yet")
def test_writeback_note_shape():
    from permit.baseline import template
    c = CASES[0]
    view = job_view(c["input"]["jobId"])
    note = packet(view, guard.finalize(template(view["jobId"]), view["jurisdiction"]))
    assert note["endpoint"].startswith("POST /jpm/v2/")
    assert note["status"] != "submitted"
