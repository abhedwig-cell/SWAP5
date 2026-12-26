# MIGRATION18 — remaining cancelled owner workflows, source-bound triage (26 December)

Exact canonical a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5 vs actual prospective merge 0954a8a6145cfd71eab948edb64d7b52fbc21aaf (tree identical to draft #2136 c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce). All 56 changed paths are already mapped. These remaining automatic workflow conclusions **are not native failures or passes**.

| Workflow | Actual path trigger and entry | Actual job result |
|---|---|---|
| MC-NUT01 focused native | Three changed src/process/macropore files match broad src/process/** trigger. Three focused entry scripts. | [51785942386](https://github.com/abhedwig-cell/SWAP5/actions/runs/51785942386): checkout in progress at cancellation, compiler and all science pending. |
| F-KT22 current canonical qualification | Changed serialized Reference backend exact trigger; original runtime and compile runners directly include it, EB-I25 runner uses it and its accepted boundary/trajectory state. | [51785941973](https://github.com/abhedwig-cell/SWAP5/actions/runs/51785941973): lineage checkout cancelled; canonical, compile, runtime and EB-I25 jobs skipped. |
| DATAQUAL15 bounded joint contact | Changed solute main_water trigger; original joint entry runner also compiles changed sorptivity rate source. The build/shadow render path requires exact scoped analysis; change to main_water is not proof every component is affected. | [51785942503](https://github.com/abhedwig-cell/SWAP5/actions/runs/51785942503): checkout cancelled, all nine science steps skipped. |
| DATAQUAL15 contact and energy | Changed mod_ppa_wu05a6_sorptivity_rate.f90 matches macro component path; original actual contact/energy, stock and historical predecessor checks separate. | [51785942586](https://github.com/abhedwig-cell/SWAP5/actions/runs/51785942586): checkout cancelled, all scientific gates skipped. |
| DATAQUAL15 nonlinear thermal | Changed serialized Reference backend exact trigger; current thermal/inherited owner, sealed Windows evidence, accepted receipt and actual prefix are separate. | [51785942408](https://github.com/abhedwig-cell/SWAP5/actions/runs/51785942408): O2 and thermal-runtime checkout cancelled; O0 failed with checkout left in_progress. All native/receipt work skipped or pending. |

## Static MC-NUT01 result: do not infer a need for a broad kernel rerun from a wildcard

Independent reconstruction of the original focused runner-specific compile source/module closure on exact current and canonical sparse source trees. Source reads and authenticated historical archive-member extraction only, no compiler/link/native run. The two trees contain the same exact ordered compile input paths and raw SHA-256 values for each lane.

| Original focused lane | Canonical providers under src | Candidate providers under src | Added/removed/changed compiled inputs |
|---|---:|---:|---|
| B1.12 small production, retained split and day | 58 | 58 | 0 / 0 / 0 |
| Material process only | 2 | 2 | 0 / 0 / 0 |
| Reactive direct only | 15 | 15 | 0 / 0 / 0 |

All driver Git blobs identical. B112 runner imports MODULE_RE, USE_RE and INTRINSICS from a changed dependency resolver file; those three definitions are AST-identical in both trees and the reconstructed original ordered closure is independently identical. Its changed resolver blob remains recorded, not silently declared wholly unchanged. Material/Reactive original runner inputs and extracted generated providers independently equal. Direct reactive route does not select restart_publish C linkage. Full joint, physical, mineral/organic disk and other nonfocused routes not examined here.

[JSON companion](MIGRATION18_MC_NUT01_STATIC_CLOSURE_20261226.json) includes exact source path/blob/SHA inventories. Reproduce with `python -B integration/architecture-modularity01/dot-owner-witness-20261226/owner_nut_static_closure.py BASELINE_CHECKOUT CANDIDATE_CHECKOUT OUTPUT.json` on complete src and the indicated focused tests, source authority archive/stub. Script reconstructs the original three focused closure algorithms; it does not replace original native gates, infer scientific admission or reuse archived native PASS without verified source binding. Exact static receipt SHA256 9d8c2bf4ef682ed47ec61ddfa0881caf70d9d3280e80a23dd08fcdb7d1fa639c independently reproduced.

## Remaining action boundary

No new result should be inferred from cancelled GitHub badges or from exact static closure alone. First reuse an actual prior source-bound native receipt if provenance and all compared inputs are verified. F-KT22's directly affected runtime seam and EB-I25 owner are higher priority than repeating unchanged focused nutrient kernels; select original bounded runtime preservation after checking exact owner authority and accepted predecessor lineage. DATAQUAL15 contact/thermal and joint require distinct closure/owner decisions because source/shadow providers and historical scope guards are not interchangeable. Do not blanket rerun any long history, change tolerances, relax historical DATAQUAL12 guard, or proceed to canonical merge/release.
