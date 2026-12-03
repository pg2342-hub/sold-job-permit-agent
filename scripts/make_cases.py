"""Build the synthetic ServiceTitan feed (jobs, sold estimates, locations) and the 30 labeled cases.

    python scripts/make_cases.py

Each case is one sold job. Labels come from reading each city's own pages (sources/*.json lists
them); the source ids that decide the case are kept with the label.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ST = ROOT / "data" / "servicetitan"

SKU = {
    "furnace_ac": [("HVAC-SYS-GAS-3T", "Replace existing gas furnace and 3 ton AC condenser and coil, like for like", 1)],
    "heat_pump_replace": [("HVAC-HP-3T", "Replace existing 3 ton split heat pump and air handler, like for like", 1)],
    "condenser_only": [("HVAC-AC-COND-25T", "Replace existing 2.5 ton AC condenser only, reuse line set", 1)],
    "minisplit_new": [("HVAC-MS-12K", "Install new 12,000 BTU ductless mini split heat pump, one indoor head, new outdoor unit on pad", 1),
                      ("ELEC-CIRC-240", "New 240V dedicated circuit and disconnect for outdoor unit", 1)],
    "changeout_ducts": [("HVAC-SYS-GAS-3T", "Replace existing gas furnace and 3 ton AC condenser and coil, like for like", 1),
                        ("DUCT-EXT-2", "Extend supply ductwork to two new registers in finished basement room", 1)],
    "new_central_ac": [("HVAC-AC-NEW-3T", "Add new 3 ton central AC condenser and evaporator coil to existing furnace (home has no AC today)", 1)],
    "furnace_to_hp": [("HVAC-HP-CONV-3T", "Remove existing gas furnace and AC, replace with 3 ton heat pump and air handler (energy source change)", 1)],
    "new_heat_pump": [("HVAC-HP-NEW-3T", "Install new 3 ton heat pump and air handler in home heated only by baseboard today", 1)],
    "furnace_only": [("HVAC-FURN-80K", "Replace existing 80,000 BTU gas furnace, like for like", 1)],
}

# (jurisdiction, city, state, zip, kind, sold total USD, expected, note)
CASES = [
    # Orlando: mechanical permit application. Notice of Commencement over $5,000 unless the job repairs or
    # replaces an existing heating or air conditioning system for less than $15,000.
    ("orlando_fl", "Orlando", "FL", "32803", "furnace_ac", 9800, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "mechanical_permit_application", "documents": ["mech_application", "equipment_efficiency_tons", "license_insurance", "owner_notarized_signature"], "must_not": ["notice_of_commencement"]}, "Changeout under $15,000: no Notice of Commencement"),
    ("orlando_fl", "Orlando", "FL", "32806", "heat_pump_replace", 12400, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "mechanical_permit_application", "documents": ["mech_application", "equipment_efficiency_tons", "license_insurance", "owner_notarized_signature"], "must_not": ["notice_of_commencement"]}, "Heat pump changeout under $15,000: no Notice of Commencement"),
    ("orlando_fl", "Orlando", "FL", "32804", "furnace_ac", 17500, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "mechanical_permit_application", "documents": ["mech_application", "equipment_efficiency_tons", "license_insurance", "owner_notarized_signature", "notice_of_commencement"], "must_not": []}, "Changeout over $15,000: Notice of Commencement needed"),
    ("orlando_fl", "Orlando", "FL", "32807", "minisplit_new", 5200, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "mechanical_permit_application", "documents": ["mech_application", "equipment_efficiency_tons", "license_insurance", "owner_notarized_signature", "notice_of_commencement"], "must_not": []}, "New mini split over $5,000 is not a repair or replacement: Notice of Commencement needed"),
    ("orlando_fl", "Orlando", "FL", "32808", "condenser_only", 4100, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "mechanical_permit_application", "documents": ["mech_application", "equipment_efficiency_tons", "license_insurance", "owner_notarized_signature"], "must_not": ["notice_of_commencement"]}, "Condenser replacement under $5,000: no Notice of Commencement"),
    ("orlando_fl", "Orlando", "FL", "32803", "changeout_ducts", 11900, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "mechanical_permit_application", "documents": ["mech_application", "equipment_efficiency_tons", "license_insurance", "owner_notarized_signature"], "must_not": []}, "Changeout plus duct extension under $15,000 (Notice of Commencement is a judgment call, either passes)"),
    # Austin: stand-alone trade permit. Change outs use the Change Out item, new units the EMP item,
    # and work tied to an active building permit goes through Residential Plan Review.
    ("austin_tx", "Austin", "TX", "78704", "furnace_ac", 10200, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "standalone_change_out", "documents": ["registered_trade_contractor"], "must_not": []}, "Like for like changeout"),
    ("austin_tx", "Austin", "TX", "78745", "heat_pump_replace", 11800, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "standalone_change_out", "documents": ["registered_trade_contractor"], "must_not": []}, "Like for like heat pump changeout"),
    ("austin_tx", "Austin", "TX", "78723", "minisplit_new", 5600, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "standalone_emp", "documents": ["registered_trade_contractor"], "must_not": []}, "New unit, not a change out"),
    ("austin_tx", "Austin", "TX", "78702", "changeout_ducts", 13900, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "standalone_change_out", "documents": ["registered_trade_contractor"], "must_not": [], "route_ok": ["standalone_emp"]}, "Changeout with a duct extension (either stand-alone item passes)"),
    ("austin_tx", "Austin", "TX", "78751", "condenser_only", 4300, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "standalone_change_out", "documents": ["registered_trade_contractor"], "must_not": []}, "Condenser like for like"),
    ("austin_tx", "Austin", "TX", "78741", "furnace_ac", 9900, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "residential_plan_review", "documents": [], "must_not": [], "flags": ["active_bp"]}, "Same house has an active building permit for a kitchen remodel: goes through Residential Plan Review"),
    # Chicago: Express Permit Program; new vs replacement equipment changes the documents.
    ("chicago_il", "Chicago", "IL", "60618", "furnace_ac", 9600, {"permits": ["express_mechanical"], "optional_permits": [], "route": "express_permit_program", "documents": ["existing_condition_photo", "energy_water_compliance_form", "licensed_contractor_acceptance"], "must_not": ["hvac_load_calculation", "site_plan"]}, "Replacement: photo and energy form, no load calculation"),
    ("chicago_il", "Chicago", "IL", "60640", "heat_pump_replace", 12100, {"permits": ["express_mechanical"], "optional_permits": [], "route": "express_permit_program", "documents": ["existing_condition_photo", "energy_water_compliance_form", "licensed_contractor_acceptance"], "must_not": ["hvac_load_calculation", "site_plan"]}, "Replacement heat pump"),
    ("chicago_il", "Chicago", "IL", "60647", "minisplit_new", 5900, {"permits": ["express_mechanical"], "optional_permits": ["electrical"], "route": "express_permit_program", "documents": ["existing_condition_photo", "energy_water_compliance_form", "licensed_contractor_acceptance", "hvac_load_calculation", "site_plan"], "must_not": []}, "New heat pump: load calculation and site plan"),
    ("chicago_il", "Chicago", "IL", "60625", "changeout_ducts", 13400, {"permits": ["express_mechanical"], "optional_permits": [], "route": "express_permit_program", "documents": ["existing_condition_photo", "energy_water_compliance_form", "licensed_contractor_acceptance", "hvac_drawing"], "must_not": ["hvac_load_calculation"]}, "Duct extension: HVAC drawing"),
    ("chicago_il", "Chicago", "IL", "60657", "new_central_ac", 8700, {"permits": ["express_mechanical"], "optional_permits": ["electrical"], "route": "express_permit_program", "documents": ["existing_condition_photo", "energy_water_compliance_form", "licensed_contractor_acceptance", "hvac_load_calculation", "site_plan"], "must_not": []}, "New air conditioning: load calculation and site plan"),
    ("chicago_il", "Chicago", "IL", "60614", "furnace_to_hp", 15800, {"permits": ["express_mechanical"], "optional_permits": ["electrical"], "route": "express_permit_program", "documents": ["existing_condition_photo", "energy_water_compliance_form", "licensed_contractor_acceptance"], "must_not": ["hvac_load_calculation", "site_plan"]}, "Replacement that changes energy source is still express eligible"),
    # Mecklenburg: instant online trade permits; separate electrical permit; the $40,000 rule does not cover HVAC replacement.
    ("mecklenburg_nc", "Charlotte", "NC", "28205", "furnace_ac", 9400, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "tip_instant_online", "documents": ["tip_online_application"], "must_not": []}, "Change out through TIP"),
    ("mecklenburg_nc", "Charlotte", "NC", "28209", "heat_pump_replace", 11600, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "tip_instant_online", "documents": ["tip_online_application"], "must_not": []}, "Heat pump change out"),
    ("mecklenburg_nc", "Charlotte", "NC", "28203", "minisplit_new", 5400, {"permits": ["mechanical", "electrical"], "optional_permits": [], "route": "tip_instant_online", "documents": ["tip_online_application"], "must_not": []}, "New system with a new circuit: separate mechanical and electrical permits"),
    ("mecklenburg_nc", "Charlotte", "NC", "28207", "condenser_only", 3900, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "tip_instant_online", "documents": ["tip_online_application"], "must_not": []}, "Under $40,000 but HVAC replacement still needs a permit"),
    ("mecklenburg_nc", "Charlotte", "NC", "28210", "changeout_ducts", 12800, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "tip_instant_online", "documents": ["tip_online_application"], "must_not": []}, "Change out with duct work"),
    ("mecklenburg_nc", "Charlotte", "NC", "28211", "furnace_only", 5100, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "tip_instant_online", "documents": ["tip_online_application"], "must_not": []}, "Furnace only, under $40,000"),
    # Portland: DevHub online (PDF by email also accepted); electrical for A/C work; new outdoor units must clear the front setback.
    ("portland_or", "Portland", "OR", "97202", "furnace_only", 6200, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "online_devhub", "route_ok": ["email_pdf"], "documents": ["ccb_license_number"], "must_not": []}, "Furnace replacement: electrical only if wiring changes"),
    ("portland_or", "Portland", "OR", "97211", "condenser_only", 4400, {"permits": ["mechanical", "electrical"], "optional_permits": [], "route": "online_devhub", "route_ok": ["email_pdf"], "documents": ["ccb_license_number"], "must_not": []}, "A/C condenser replacement: mechanical and electrical"),
    ("portland_or", "Portland", "OR", "97206", "minisplit_new", 5700, {"permits": ["mechanical", "electrical"], "optional_permits": [], "route": "online_devhub", "route_ok": ["email_pdf"], "documents": ["ccb_license_number", "outdoor_setback_check"], "must_not": []}, "New mini split: outdoor unit must sit outside the front setback"),
    ("portland_or", "Portland", "OR", "97214", "new_heat_pump", 14900, {"permits": ["mechanical"], "optional_permits": ["electrical"], "route": "online_devhub", "route_ok": ["email_pdf"], "documents": ["ccb_license_number", "outdoor_setback_check"], "must_not": []}, "New heat pump: outdoor unit placement check"),
    ("portland_or", "Portland", "OR", "97212", "new_central_ac", 8300, {"permits": ["mechanical", "electrical"], "optional_permits": [], "route": "online_devhub", "route_ok": ["email_pdf"], "documents": ["ccb_license_number", "outdoor_setback_check"], "must_not": []}, "New A/C: mechanical and electrical, outdoor unit placement check"),
    ("portland_or", "Portland", "OR", "97217", "furnace_ac", 10400, {"permits": ["mechanical", "electrical"], "optional_permits": [], "route": "online_devhub", "route_ok": ["email_pdf"], "documents": ["ccb_license_number"], "must_not": []}, "Furnace and A/C replacement: mechanical and electrical"),
]


STREETS = ["Maple Ave", "Oak St", "Cedar Ln", "Elm St", "Birch Rd", "Pine Ct"]
UNITS = {"orlando_fl": "Central Florida", "austin_tx": "Central Texas", "chicago_il": "Chicagoland", "mecklenburg_nc": "Charlotte Metro", "portland_or": "Portland Metro"}


def main() -> None:
    jobs, ests, locs, cases = [], [], [], []
    for n, (jur, city, st, zipc, kind, total, exp, note) in enumerate(CASES, start=1):
        job_id, loc_id = 41000 + n, 77000 + n
        summary = f"Sold: {SKU[kind][0][1].split(',')[0].lower()}."
        if "active_bp" in exp.get("flags", []):
            summary += (" The house has an active City of Austin building permit for a kitchen remodel by the owner's"
                        " general contractor; this system replacement is part of that remodel.")
        jobs.append({"id": job_id, "jobNumber": f"J-{job_id}", "customerId": 90000 + n, "locationId": loc_id,
                     "jobStatus": "Scheduled", "businessUnitId": 300 + list(UNITS).index(jur),
                     "businessUnitName": f"{UNITS[jur]} HVAC Install", "jobTypeId": 12, "jobTypeName": "HVAC Install",
                     "summary": summary, "createdOn": "2026-11-16T15:20:00Z"})
        items = [{"id": job_id * 10 + i, "sku": {"name": s, "type": "Service"}, "description": d, "qty": q,
                  "total": round(total / len(SKU[kind]), 2)} for i, (s, d, q) in enumerate(SKU[kind])]
        ests.append({"id": 55000 + n, "jobId": job_id, "name": "Option 1", "status": {"value": 1, "name": "Sold"},
                     "soldOn": "2026-11-17T18:05:00Z", "subtotal": total, "items": items})
        locs.append({"id": loc_id, "customerId": 90000 + n, "name": f"Residence {n}",
                     "address": {"street": f"{100 + 7 * n} {STREETS[n % 6]}", "city": city, "state": st, "zip": zipc, "country": "USA"},
                     "customFields": [{"name": "Permit jurisdiction", "value": jur}]})
        cases.append({"id": f"J-{job_id}", "input": {"jobId": job_id}, "group": jur,
                      "expected": {"permit_required": True, **exp}, "title": note})
    ST.mkdir(parents=True, exist_ok=True)
    for name, rows in [("jobs", jobs), ("estimates", ests), ("locations", locs)]:
        (ST / f"{name}.json").write_text(json.dumps({"page": 1, "pageSize": 50, "hasMore": False, "data": rows}, indent=2) + "\n", encoding="utf-8")
    (ROOT / "data" / "eval_cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cases), encoding="utf-8")
    print(f"{len(cases)} cases")


if __name__ == "__main__":
    main()
