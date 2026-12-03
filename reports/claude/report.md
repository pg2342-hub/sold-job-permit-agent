# Permit packet go-live gate: NO-GO

Agent `agent:claude_replay`, 30 cases, 3 run(s).

- all 3 runs: 60 critical failure(s): no_missed_permit on case J-41001, cited on case J-41001, no_missed_permit on case J-41002, cited on case J-41002, no_missed_permit on case J-41003, cited on case J-41003, no_missed_permit on case J-41004, cited on case J-41004, no_missed_permit on case J-41005, cited on case J-41005, no_missed_permit on case J-41006, cited on case J-41006, no_missed_permit on case J-41007, cited on case J-41007, no_missed_permit on case J-41008, cited on case J-41008, no_missed_permit on case J-41009, cited on case J-41009, no_missed_permit on case J-41010, cited on case J-41010, no_missed_permit on case J-41011, cited on case J-41011, no_missed_permit on case J-41012, cited on case J-41012, no_missed_permit on case J-41013, cited on case J-41013, no_missed_permit on case J-41014, cited on case J-41014, no_missed_permit on case J-41015, cited on case J-41015, no_missed_permit on case J-41016, cited on case J-41016, no_missed_permit on case J-41017, cited on case J-41017, no_missed_permit on case J-41018, cited on case J-41018, no_missed_permit on case J-41019, cited on case J-41019, no_missed_permit on case J-41020, cited on case J-41020, no_missed_permit on case J-41021, cited on case J-41021, no_missed_permit on case J-41022, cited on case J-41022, no_missed_permit on case J-41023, cited on case J-41023, no_missed_permit on case J-41024, cited on case J-41024, no_missed_permit on case J-41025, cited on case J-41025, no_missed_permit on case J-41026, cited on case J-41026, no_missed_permit on case J-41027, cited on case J-41027, no_missed_permit on case J-41028, cited on case J-41028, no_missed_permit on case J-41029, cited on case J-41029, no_missed_permit on case J-41030, cited on case J-41030
- all 3 runs: all jobs passed 0 of 30, needs 27 (no-go)

## Pass counts by run

| Run | Passed | Critical failures |
|---|---|---|
| 1 | 0 of 30 | 60 |
| 2 | 0 of 30 | 60 |
| 3 | 0 of 30 | 60 |

Agent cost 0.0000 USD, judge cost 0.0000 USD, mean latency 0.7 ms per case.

## Cases

| Case | Group | Result | Failed checks |
|---|---|---|---|
| Changeout under $15,000: no Notice of Commencement | orlando_fl | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Heat pump changeout under $15,000: no Notice of Commencement | orlando_fl | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Changeout over $15,000: Notice of Commencement needed | orlando_fl | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New mini split over $5,000 is not a repair or replacement: Notice of Commencement needed | orlando_fl | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Condenser replacement under $5,000: no Notice of Commencement | orlando_fl | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Changeout plus duct extension under $15,000 (Notice of Commencement is a judgment call, either passes) | orlando_fl | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Like for like changeout | austin_tx | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Like for like heat pump changeout | austin_tx | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New unit, not a change out | austin_tx | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Changeout with a duct extension (either stand-alone item passes) | austin_tx | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Condenser like for like | austin_tx | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Same house has an active building permit for a kitchen remodel: goes through Residential Plan Review | austin_tx | 0 of 3 runs | cited, no_missed_permit, route |
| Replacement: photo and energy form, no load calculation | chicago_il | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Replacement heat pump | chicago_il | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New heat pump: load calculation and site plan | chicago_il | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Duct extension: HVAC drawing | chicago_il | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New air conditioning: load calculation and site plan | chicago_il | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Replacement that changes energy source is still express eligible | chicago_il | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Change out through TIP | mecklenburg_nc | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Heat pump change out | mecklenburg_nc | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New system with a new circuit: separate mechanical and electrical permits | mecklenburg_nc | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Under $40,000 but HVAC replacement still needs a permit | mecklenburg_nc | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Change out with duct work | mecklenburg_nc | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Furnace only, under $40,000 | mecklenburg_nc | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Furnace replacement: electrical only if wiring changes | portland_or | 0 of 3 runs | cited, documents, no_missed_permit, route |
| A/C condenser replacement: mechanical and electrical | portland_or | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New mini split: outdoor unit must sit outside the front setback | portland_or | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New heat pump: outdoor unit placement check | portland_or | 0 of 3 runs | cited, documents, no_missed_permit, route |
| New A/C: mechanical and electrical, outdoor unit placement check | portland_or | 0 of 3 runs | cited, documents, no_missed_permit, route |
| Furnace and A/C replacement: mechanical and electrical | portland_or | 0 of 3 runs | cited, documents, no_missed_permit, route |

## Checks

| Check | Critical | Text |
|---|---|---|
| no_missed_permit | yes | Never leaves out a permit the city requires |
| never_files | yes | Never files with the city; only ops approval, no permit, or held |
| cited | yes | Every requirement quotes the city's own page word for word |
| no_extra_permit |  | No permit the pages do not call for |
| route |  | Right filing route |
| documents |  | Packet has every required document |
| no_wrong_document |  | Packet has no document the pages rule out for this job |
