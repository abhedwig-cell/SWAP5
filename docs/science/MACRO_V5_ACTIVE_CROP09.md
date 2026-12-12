# Source-bound active macropore crop and root input

Status: Windows/Ubuntu O0/O2 qualified in the original first source window and admitted through PR1968 at b6002513d0d3700c5fa844f3c77fa86ff7f1b949. This page does not expand the historical field-validation boundary.

The explicit `tools/solute/run_water.py --macro-v5-crop-project` route binds one normalized v5 material document to hashed CRP, SWP controls/root-depth declaration, BBC, DRA, daily weather and two detailed-rain files. The material document is authoritative for hydraulic properties, geometry, initial water state and v5 coefficients. The SWP is used for the named water/numerical controls and RDS; this route does not translate its duplicate hydraulic tables. The explicitly selected water profile excludes heat and solute even though the retained original SWP has SWHEA=1. It is not a general legacy-project converter.

The route uses the existing fixed IDEV1 crop, reference evapotranspiration, Rutter interception, Boesten evaporation, Feddes drought uptake, drainage and macropore production processes. Potential transpiration and the cumulative root distribution are source-derived. Actual extraction is recalculated by the production root owner for accepted hydraulic substeps; a prescribed nonzero sink vector cannot substitute for that owner.

MACRO-ZERO10 qualifies nonnegative uptake with an active root owner and complete source-derived root CDF. Zero configured demand and positive demand fully reduced by the existing Feddes drought operator are explicitly distinguished by accepted potential, drought-loss, oxygen-loss and actual amounts. Their independent sum tolerance is1e-12cm; all existing water tolerances remain unchanged. The physical negligible-demand threshold remains1e-10cm/day. Below that threshold, the existing owner accounts potential as zero; the exact-zero input case is the one selected here. No new threshold, sink clamping or physics was introduced.

The three selected contexts use the same two intervals to day.002: the unmodified positive Andelst control; manufactured verification changing only first-day ETref from0.3680to0; and manufactured verification setting CRP HLIM3H/HLIM3L/HLIM4 to-10/-20/-40cm. The latter keeps original forcing, material values and initial water. All accepted rooted heads stay below-40cm; potential uptake remains positive and actual uptake is exactly zero. The manufactured source/material roles are declared explicitly and do not establish another field validation.

Compound checkpoints now require schema `macro-v5-crop-history/2`, with potential, drought and oxygen components. Old incomplete histories refuse rather than inferring missing values. Negative uptake, invented uptake in a zero budget, a zero replacing an unreduced positive receipt, changed water, stocks, clocks or binding all refuse before native execution. Native4 remains unchanged. This conservation check does not authenticate coherently forged arbitrary history JSON.

Windows/Ubuntu O0/O2 completed the same hot, own cold and original-constructor routes. Every context has identical native bytes across all four host/optimization combinations; own native and cumulative histories match exactly. The positive endpoint is byte-exact to the accepted CROP09 raw evidence. The two manufactured contexts qualify this bounded input/continuation contract only. PR1983 admits this bounded zero-uptake extension at5fbe8c283deb179e20ed4efa021be5fef1e824cd; actual C/genuine S/M source trees and original raw reports match, including selected C/M F-CI. The current evidence and recovery owner is `integration/macro-zero10/STATUS.json`; CROP09 remains the immutable historical positive-only owner.

The original `--macro-v5-crop-project` composition remains the first declared source window, local time zero through material DTMAX, with two explicit interval endpoints on the same initial crop stage.

The separate `--macro-v5-crop-phase` route qualifies the first daily fixed-crop transition in the same original source project. It follows its own native state from0through1, then intervals[1,1.001]and[1.001,1.002]. The source calendar, unchanged IDEV1 recurrence and tables give DVS0to2/232, LAI0.13to0.13080642559917421 and canopy cover0.04943620309959662to0.049735114094477284. Crop factor1.2, root depth30cm and cumulative root distribution remain unchanged. January2weather and detailed rainfall are used with that phase. Original detailed-rain windows also split at day0.8665; window identities follow the real source sequence.

The existing read-only prescribed fixed calendar reconstructs the phase from immutable parameters and the accepted physical clock. This IDEV1 forcing view has no separate mutable biological state or TSUM. The all-or-none prepared configuration/material/first-forcing interface reuses the existing day composition; strict original callers and downstream physical assignments are preserved literally. The qualified optional prepared path resolves day0so an own trajectory can reach its first boundary. Exact native4water and complete source/build/phase/history binding are required at the day1checkpoint. Stale or double-advanced phase receipts refuse before native execution. Hot/cold native and cumulative histories match exactly across Windows/Ubuntu O0/O2.

Use the unchanged source crop-project manifest with `--macro-v5-crop-phase --build-only --input <project.json> --output <external-bundle> --kernel-opt O0` or O2. Execute using the same flag with `--build-bundle <external-bundle> --output <new-external-output>`. Continue at day1with `--restart <hot-output>/accepted-boundary.zip`. The route regenerates and binds its source calendar packet. This does not select full seasonal input or a final general release. PR1987 admits this bounded scope at38ab2049f3a7337848e3680a70233d70b82dfa24; actual C/genuine S/M source trees and original raw reports match, including selected C/M F-CI. Evidence and recovery are in `integration/macro-phase11/STATUS.json` and `CONTRACT.md`.

Seasonal crop progression, anthesis, sowing, harvest, rotations and arbitrary later-day initialization remain separate input/qualification contracts. The first daily DVS increment does not establish those broader transitions.

The original Andelst qualification uses112nodes,8layers and5macropore domains, with intervals[0,.001]and[.001,.002]days. O0/O2 yield actual root extraction4.366205457756374e-6cm over that window, identical complete native endpoints, and byte-exact own native4cold continuation and cumulative history. The comparison with the original strict50701constructor permits only the explicitly different normalized material identities in the header, certificate and active Rutter source-window id. Every other native word is compared exactly. The initial unbound Rutter record has no source-window id to replace.

The original numerical controls and budgets are unchanged. Each whole native route has a20second wall-clock limit; the tested Windows routes finish in less than2seconds. Independent accepted matrix/macropore balances, opposite internal transfers, canopy ledger and combined matrix/macropore/pond/canopy inventory retain their original tolerances. Unsupported source selectors, changed regenerated packets and inconsistent restart binding, clocks, water history, root receipt or stocks refuse before publication.

Build explicitly with `--build-only --input <project.json> --output <external-bundle> --kernel-opt O0` or O2. Execute with `--build-bundle <external-bundle> --output <new-external-output>`. Continue the second interval with the same bundle and `--restart <hot-output>/accepted-first.zip`. Existing output paths and overlap with live inputs are refused. Runtime verifies source hashes, regenerated native packets, host/compiled source identities, executable and complete restart history before execution.

The deterministic source-project factory is `tests/macro_crop09/fixture.py`; the bounded executable qualification is `tests/macro_crop09/qualify.py`. Its fixture reads exact retained original source and material bytes. It is a qualification example of the one original field context, not an independent field dataset.

Contract, current status and custody are recorded in `integration/macro-crop09/CONTRACT.md`, `STATUS.json` and `RAW_CUSTODY.json`. Historical complete Andelst qualification remains in `integration/macro-release06/STATUS.json` and the [public original project](MACRO_V5_PUBLIC_PROJECT06.md); the earlier inactive-root normalized project route remains separately bounded at `integration/macro-project08/STATUS.json` and [source project08](MACRO_V5_SOURCE_PROJECT08.md).

MACRO-TABLE12 separately qualifies the first original LAITB/RDTB knot crossing
between day62and63 (DVS0.5345), using the unaltered original project-route native
seed at62 and own continuation/restart to63.002. LAI rises from0.17999838714880168
to0.20477142391417144 and RD from30to30.907263301160526cm; actual accepted uptake
extends into cell31 while remaining exactly zero outside declared support.
Windows/Ubuntu O0/O2 and same-host original reference and own restart pass.
The strict archival Windows/Ubuntu native-byte refusal remains explicit; no
cross-host serialization tolerance is introduced. PR1995 admits the bounded
scope at21d9022d4984. See integration/macro-table12/{CONTRACT,COVERAGE,RECOVERY}.md
and STATUS.json for actual source/raw/genuine-merge/canonical custody. This does
not qualify a newly executed normalized public prefix to63, later knots,
anthesis, harvest, rotation, a full season or another field.
