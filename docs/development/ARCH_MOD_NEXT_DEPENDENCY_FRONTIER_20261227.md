# Dependency frontier audit: existing accepted-water receipt authority

**Recovery checkpoint, not admission.** Exact source baseline `bc6708b3a99f271bff1737d67f1b6e662720bd5b`, tree `6c79bd6b7ab6cae4f5dce40467ffbc233d6d1d23`. The previous three independently tested owners are retained. The next decision is based on measured dependency exposure rather than code line count.

## Method and priority

`tests/arch_mod_next/audit_dependency_frontier.py` verifies complete tracked `src` and `app` Fortran source path materialization, resolves unique case-insensitive module declarations and explicit USE dependencies; source graph nodes are file providers, app files count as consumer-only. Intrinsics and unresolved legacy external providers are counted separately, not silently assigned internal providers. Multi-module files are conservatively represented as file dependency unions. Baseline 606 source and 123 application Fortran files, 599 unique source module providers, no ambiguous providers, 2416 source-file edges; 26 unresolved external module names recorded. This is static USE-closure information, not runtime invocation counts, wall-clock speed or whole-program link selection.

| Frontier | Direct source imports | Src + app consumer files | Transitive source dependencies | Priority judgment |
|---|---:|---:|---:|---|
| Reference serialized backend | 102 | 80 + 20 | 168 | High exposure; avoid risky whole-state split, first route existing receipt type directly. |
| Production bootstrap | 72 | 5 + 10 | 276 | Expected composition authority; no split merely for width. Typed input carrier decomposition may enable future reduction, with dedicated restart/physical gates. |
| Kernel transactions | 4 | 108 + 21 | 6 | Intentional central authority. Do not scatter transaction state or weaken commit/rollback. |
| Serialized MultiSWAP runtime | 18 | 14 + 10 | 175 | Depends on actual composition. Next review parameter/state carrier separation, not ad hoc direct solver bypass. |
| Crop-soil N day owner | 17 | 24 + 0 | 50 | Private coupled crop/N state and harvest ledger; separate interface analysis and explicit owner tests first. |
| Existing accepted-water trace contract | 2 | 4 + 0 | 5 | Already correct defining owner: read-only accepted observation, no Reference backend dependency. Lowest-cost high-return fix. |

Five receipt-only adapters import the same type via a compatibility re-export of Reference. Retarget only these exact USE statements to `mod_fmr_water_flux_trace_contract`; preserve the old backend public name for existing clients. No record type, payload, process algorithm, source sign, accepted/rejected condition, time policy or transaction/codec changes.

| Receipt-consumer standalone module | Baseline transitive source deps | Expected after direct import |
|---|---:|---:|
| surface age trace bridge | 171 | 8 |
| age route | 173 | 12 |
| mineral route | 173 | 11 |
| reactive N route | 191 | 29 |
| surface solute route | 170 | 16 |

The union of these five source closures is predicted 199→45 files (154 unique provider files removed; 802 summed per-consumer exposures removed, not 802 unique files). Reference and its three reachable legacy external module requirements (`MOD_grid`, `MOD_swap_base`, `variables`) disappear from the reduced receipt-only closure. Reference direct consumer files 100→95. Whole applications with their own real Reference dependency still compile that backend; do not claim every complete app shrinks. The meaningful gain is direct compilation/linking of actual transport receipt consumers without the hydraulic solver or its legacy context, matching the existing matrix and pond solute pattern.

## Qualification boundary

Prepared new standalone test includes actual daily mineral/reactive N receipt routes, independent water-rate oracle and rollback/replay; actual surface-solute input/whole balance and foreign source/replay rejection. Two original surface age controls are rendered from exact original source bytes by replacing only their receipt type import (all assertions retained). Initial local O0/O2 independent native stage passed all three drivers with 45 actual compiled providers and no Reference/legacy objects. Next pin source in Git, repeat only this 45-provider stand-alone suite on exact checkpoint, compare with actual original modules linked with the prior source-identical verified Reference objects. No rerun or relabel of older MC-NUT historical owner gates; no compatibility or numerical tolerance changes.
