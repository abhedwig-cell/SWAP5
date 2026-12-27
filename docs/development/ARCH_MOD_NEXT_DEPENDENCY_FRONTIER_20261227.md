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


## Terminal evidence: bounded dependency frontier exact

Tested checkpoint `c00e9b0c89b430b88bdd0b029ea507fbc6a55751`, exact tree `1460aa96cfe5f5fcbe18dd1afecddb04b3dce727`. Source delta exactly five provider-name replacements; the public receipt type and all consumer procedure bytes otherwise unchanged. The earlier parent native source `b892c8252f7c869ddb07b5d47fcea2c424ea2fa8` was source-identical to evidence-only `bc6708b3a99f271bff1737d67f1b6e662720bd5b`. The final evidence commit adds only documentation and a verifier.

Measured final graph confirms the predicted numbers: known source closure union **199 → 45** (154 unique provider files removed, 802 summed per-consumer exposures removed); individual closures 171→8, 173→12, 173→11, 191→29, 170→16. Global source-file USE edges remain 2416: they are redirected, not deleted. Direct Reference consumer files 100→95. All 606 source and 123 app files were inventoried; actual graph comparison confirms only the five declared source hashes differ. The exact graph JSON digests are baseline `09e55f5bbbbe6ec66e1ab05dc3bc2751fe9c84935da9bc79ef2da69c59646796` and candidate `45187c05af3650154296cfaa5ba974f6a1d902260f67c516954aed216fc8391f`.

The same receipt-only standalone resolver actually refuses the original graph before compilation: unresolved `MOD_grid` in the Reference legacy Richards binding. This is a dependency-acquisition refusal, **not a physical or numerical failure**. The original source routes were separately linked and executed successfully using 182 existing source- and object-verified prior native providers, plus 3, 5 and 25 additional compiles per optimizer for the three exact driver sources. The candidate actually compiled 45 providers with no Reference provider, legacy source or stub, and ran all three drivers in each O0/O2 arm. In all **12 actual native executions** (6 original linked, 6 candidate independent) the corresponding raw stdout/stderr are exact. No broad repeat of whole Reference application gates was needed.

- Two original accepted-trace age controls, rendered with only their receipt-type USE changed: original gross surface-age bridging + exfiltration/melt/stale-time refusal and soil/surface age handoff with default rejection, accepted opt-in transfer, closure and revision.
- Direct actual mineral and reactive-N routes consume a one-day water receipt with independent storage/outflow/root oracle (0.002 m outflow, 0.001 m root uptake, ending theta 0.33); compare existing owner step from independently specified water rates, preserve pre-rejection and repeated-receipt state. Mineral external N outflow 0.0008140012766034187 kgN/m², mass residual −5.2258544713801314e−17 kgN/m²; actual reactive nitrification 0.00022960182557286302 kgN/m² with residual −5.930585883495709e−17 kgN/m².
- Actual one-cell surface-solute receipt accepts independently computed concentration-weighted input 0.0125 mg/cm² and no external loss, mass residual −1.2906342661267444e−17 mg/cm². Foreign source and repeated receipt refuse with unchanged state. These controlled accepted-receipt process tests do not create a new live hydrological trajectory or establish field validation.

The exact aggregate JSON SHA256 `ff65ed6eb16806051f3211f06024e972ee069a98d408a9b32cddfb01429705c9` is checked by `tests/arch_mod_next/verify_trace_frontier_relocation.py`. Raw measured graph, source- and object-bound comparator records, resolver refusal and all native outputs are preserved in verified `SWAP5_RECEIPT_FRONTIER_NATIVE_EVIDENCE_20261227.zip` (40 manifest-listed files, 393312 bytes, SHA256 `b60ae97f1562152c2584f6402fb8a54f2fa6df49544e193d90091bcb88928900`). The archive was read back after cloud reconnection; all 40 file digests and bytes, aggregate and verifier were rechecked. No native rerun after reset.

## Next bounded development decision

1. **Now complete:** keep the existing trace contract as sole observation authority and this independently testable five-consumer route as the next reversible candidate. Preserve the old public re-export and existing matrix/pond direct-import pattern. Do not silently widen historical MC-NUT/DATAQUAL owner authority.
2. **Next design investigation, not an automatic split:** compare current explicit carrier consumers before considering parameter/forcing or physical-state interface extraction. The exploratory import census of the now 95 Reference consumer files identifies 8 parameter-only, 3 forcing-only, 8 parameter+forcing-only, and 11 state-only files; the remaining 65 are mixed or wildcard. Focus first on the 19 parameter/forcing-only consumers (especially elastic-storage descriptor/row/host bindings and the explicit groundwater/irrigation forcing adapters). Measure independent source/compile closure with a proposed stable carrier boundary; inventory type-bound parameter identity methods, immutable profile inputs, actual serialization state and validation. Only select a source candidate after an independently demonstrable closure reduction and a bounded current native owner/restart test plan; preserve source compatibility.
3. **Defer high-risk composition refactor:** the large bootstrap and MultiSWAP runtime are composition points. Preserve the kernel transaction owner (high fan-in, small dependency closure), exact state/restart and groundwater coupling; do not extract solely because of line counts. A private crop-soil N-state/harvest contract merits a separate scientific design, not a mechanical relocation now.
4. **Formal admission remains separate:** historical literal source scopes, current owner selection and cross-platform admission remain explicit HOLD; no attempt to erase or bypass them through this direct receipt wiring.

**Bounded goal achieved.** Current five-route frontier is a genuine measured dependency reduction and a native independent testability gain. No canonical merge, release, scientific admission or CI request. No further mechanical source split justified solely by the present graph.
