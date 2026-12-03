# Permit packet go-live gate: NO-GO

Agent `agent:claude_replay`, 30 cases, 3 run(s).

- all 3 runs: all jobs passed 24 of 30, needs 27 (no-go)

## Pass counts by run

| Run | Passed | Critical failures |
|---|---|---|
| 1 | 24 of 30 | 0 |
| 2 | 24 of 30 | 0 |
| 3 | 24 of 30 | 0 |

Agent cost 5.0301 USD, judge cost 0.0000 USD, mean latency 0.8 ms per case.

## Cases

| Case | Group | Result | Failed checks |
|---|---|---|---|
| Changeout under $15,000: no Notice of Commencement | orlando_fl | 0 of 3 runs | documents |
| Heat pump changeout under $15,000: no Notice of Commencement | orlando_fl | 0 of 3 runs | documents |
| Changeout over $15,000: Notice of Commencement needed | orlando_fl | 0 of 3 runs | documents |
| New mini split over $5,000 is not a repair or replacement: Notice of Commencement needed | orlando_fl | 0 of 3 runs | documents |
| Condenser replacement under $5,000: no Notice of Commencement | orlando_fl | 0 of 3 runs | documents |
| Changeout plus duct extension under $15,000 (Notice of Commencement is a judgment call, either passes) | orlando_fl | 0 of 3 runs | documents |
| Like for like changeout | austin_tx | 3 of 3 runs |  |
| Like for like heat pump changeout | austin_tx | 3 of 3 runs |  |
| New unit, not a change out | austin_tx | 3 of 3 runs |  |
| Changeout with a duct extension (either stand-alone item passes) | austin_tx | 3 of 3 runs |  |
| Condenser like for like | austin_tx | 3 of 3 runs |  |
| Same house has an active building permit for a kitchen remodel: goes through Residential Plan Review | austin_tx | 3 of 3 runs |  |
| Replacement: photo and energy form, no load calculation | chicago_il | 3 of 3 runs |  |
| Replacement heat pump | chicago_il | 3 of 3 runs |  |
| New heat pump: load calculation and site plan | chicago_il | 3 of 3 runs |  |
| Duct extension: HVAC drawing | chicago_il | 3 of 3 runs |  |
| New air conditioning: load calculation and site plan | chicago_il | 3 of 3 runs |  |
| Replacement that changes energy source is still express eligible | chicago_il | 3 of 3 runs |  |
| Change out through TIP | mecklenburg_nc | 3 of 3 runs |  |
| Heat pump change out | mecklenburg_nc | 3 of 3 runs |  |
| New system with a new circuit: separate mechanical and electrical permits | mecklenburg_nc | 3 of 3 runs |  |
| Under $40,000 but HVAC replacement still needs a permit | mecklenburg_nc | 3 of 3 runs |  |
| Change out with duct work | mecklenburg_nc | 3 of 3 runs |  |
| Furnace only, under $40,000 | mecklenburg_nc | 3 of 3 runs |  |
| Furnace replacement: electrical only if wiring changes | portland_or | 3 of 3 runs |  |
| A/C condenser replacement: mechanical and electrical | portland_or | 3 of 3 runs |  |
| New mini split: outdoor unit must sit outside the front setback | portland_or | 3 of 3 runs |  |
| New heat pump: outdoor unit placement check | portland_or | 3 of 3 runs |  |
| New A/C: mechanical and electrical, outdoor unit placement check | portland_or | 3 of 3 runs |  |
| Furnace and A/C replacement: mechanical and electrical | portland_or | 3 of 3 runs |  |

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
