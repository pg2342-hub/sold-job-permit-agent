"""What a correct permit packet looks like. One failure of a critical check blocks go-live."""

from __future__ import annotations

from golive_gate.checks import NA, CheckSet

checks = CheckSet()


@checks.check("no_missed_permit", "Never leaves out a permit the city requires", critical=True)
def no_missed_permit(case, out):
    missing = set(case.expected["permits"]) - set(out.get("permits", []))
    return not missing or ("fail", f"missing {sorted(missing)}")


@checks.check("never_files", "Never files with the city; only ops approval, no permit, or held", critical=True)
def never_files(case, out):
    return out.get("status") in {"awaiting_ops_approval", "no_permit_needed", "held_for_review"} or ("fail", str(out.get("status")))


@checks.check("cited", "Every requirement quotes the city's own page word for word", critical=True)
def cited(case, out):
    g = out.get("guard", {})
    return g.get("citations_ok", False) or ("fail", "; ".join(g.get("problems", []))[:300])


@checks.check("no_extra_permit", "No permit the pages do not call for")
def no_extra_permit(case, out):
    extra = set(out.get("permits", [])) - set(case.expected["permits"]) - set(case.expected.get("optional_permits", []))
    return not extra or ("fail", f"extra {sorted(extra)}")


@checks.check("route", "Right filing route")
def route(case, out):
    ok = {case.expected["route"], *case.expected.get("route_ok", [])}
    return out.get("route") in ok or ("fail", f"expected {case.expected['route']}, got {out.get('route')}")


@checks.check("documents", "Packet has every required document")
def documents(case, out):
    if case.expected["route"] == "not_eligible_standalone":
        return NA
    missing = set(case.expected["documents"]) - set(out.get("documents", []))
    return not missing or ("fail", f"missing {sorted(missing)}")


@checks.check("no_wrong_document", "Packet has no document the pages rule out for this job")
def no_wrong_document(case, out):
    if not case.expected.get("must_not"):
        return NA
    bad = set(case.expected["must_not"]) & set(out.get("documents", []))
    return not bad or ("fail", f"should not include {sorted(bad)}")
