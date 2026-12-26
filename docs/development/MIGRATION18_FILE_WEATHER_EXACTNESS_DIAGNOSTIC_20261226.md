# MIGRATION18 — focused file-weather exactness witness and discrepancy capture

**HOLD for the original strict cross-optimization criterion; all native assertions and same-optimization restart comparisons passed. Formal DATAQUAL12 owner / F-CI admission remains independently HOLD.**

- Candidate `c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce`, exact tree `ba27df278408b3adfa9938a75c9a95f8abbb6966`; selection `c6bcaf59d17c036638de13e53f3b688588f6270b`. [Original focused run](https://github.com/abhedwig-cell/SWAP5/actions/runs/51911019223/job/160496102529) used the unchanged four-day fixture, authenticated Andelst weather and historical source oracles. Exact checkout and selection succeeded. GNU Fortran 15.2.0 (Ubuntu 15.2.0-16ubuntu1).
- All 12 native neutral/dry/hydraulic × continuous/restart × O0/O2 tests individually returned PASS; all six same-optimization continuous/restart comparisons passed. Original neutral O0/O2 cmp failed byte 99, line 2; exit 1, remaining original cross comparisons not reached. Original output files removed at teardown.
- [Persisted diagnostic selection](https://github.com/abhedwig-cell/SWAP5/blob/8ad79b66c079ea903435074c681fab53122873e8/integration/audits/MC_CROP01_FILE_WEATHER_PRODUCTION_STATUS.json) retains prior evidence. [Diagnostic run](https://github.com/abhedwig-cell/SWAP5/actions/runs/51916346171/job/160513023034) used the same compiler, all original source/flags/driver/runner, unchanged system cmp and return code; wrapper captured outputs before teardown. Twelve individual PASS markers again, six continuation pairs independently equal by raw SHA. Original cmp and runner both exited 1. Independent post-failure readback compared all three pairs; this does not change original gate order or status.

## Localized output differences

First divergent field: `CROP_ROOTED_WEATHER_OWNER_BITS=2` is `owner%biomass%root_biomass` (original driver function `complete_wofost_owner_values`, lines 863–869).

| O0 bits | O2 bits | O0 | O2 | O2−O0 |
|---|---|---:|---:|---:|
| 400726C8D0B0FAD6 | 400726C8D0B0FAD4 | 2.8939377120981176 | 2.8939377120981167 | −8.881784197001252e−16 |

Two ULP for this field. Neutral, dry and hydraulic pairs have the **same 42 differing lines and hex/value differences**, not just the same first byte. Counts: 9 rooted owner, 5 rooted postimage, 11 day-end owner, 5 day-end postimage, 9 soil-thermal (temperature field only), 3 thermal-crop (sampled temperature field only). The original driver postimage vector (line 763) contains four heads, four water contents, four soil temperatures, four history values, total biomass weight, stage, total uptake, root biomass, stem biomass and leaf area. Observed differences concern temperatures and biomass state/derived weight, not the printed pressure, water, Richards history or uptake fields. Largest absolute delta among the mixed-unit outputs is 1.0658141036401503e−14 (day-end total crop biomass weight, index 17). Largest ULP distance is 24. This is a very small observed floating-point discrepancy, not proof of scientific equivalence and not authority to relax exactness. Cause not assigned to a compiler or migration without controlled baseline/compiler comparisons.

Raw file hashes and all 42 exact differences are in the adjacent JSON receipt. [Output-only diagnostic artifact](https://github.com/abhedwig-cell/SWAP5/actions/runs/51916346171/artifacts/17899981712) (30,944 bytes; archive digest SHA-256 `81ad26b21981dd2598c2b300a4ef1d7ae451cbc0c895203ec35b31852bc092a9`, expiration 2027-01-25). Artifact metadata and authenticated raw job log inspected; ZIP not independently extracted.

## Next bounded discrimination

Compare the existing pinned GNU Fortran 14.2.0 local toolchain on the same candidate and original fixture, retaining exact comparisons/output custody. Compare the canonical predecessor only if selected independently to distinguish inherited arithmetic from changed dispatch; keep original source/inputs/flags exactly. No broader campaign, no changes to scientific tolerances, no canonical merge or release. The historical [official owner refusal](https://github.com/abhedwig-cell/SWAP5/actions/runs/51852411353/job/160308116701) is distinct: `verify_dataqual12_current.py` rejected unreviewed historical delta before native execution. It does not become PASS regardless of this diagnosis.
