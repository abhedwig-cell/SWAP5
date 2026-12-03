# SWAP5-NOMACRO-SCIENCE-AUDIT01 — independent first-pass findings
Date: 2026-12-03
Audit baseline: integration/f-ci-canonical @ `7292fd16383dbcee11486167006eb3e21c723d92` (confirmed Git compare identical)
Frozen named release: RC3 separately held; `docs/science/NOMACRO_RELEASE_STATUS_20261114.md` governs three named profiles.
Audit branch: `audit/nomacro-science-audit01-20261203`. Production source unmodified.
Method: independent review and cross-check of original SWAP4.3.1 reader, repository status, release requirements, migration gap matrix, 1841/1842/1843/1844 PR evidence and documented negative trials. **No independent Fortran compilation or simulation was run in this audit pass.** Previously reported runs are third-party evidence until reexecuted independently.

## Independent observations and discriminators
1. I confirmed by Git compare that canonical equals 7292fd16383dbcee11486167006eb3e21c723d92. Current `GAP_MATRIX.json.migration_progress.current_canonical` still states 306589fea3353cde0fe61d04d018d3bf93cef759. This is a stale checkpoint marker, not current branch authority. `CURRENT_ARCHITECTURE.md` and `TRACEABILITY.md` lead with "current50 pending" even though PR1843 and actual canonical admission have completed. The documents contain later append-only updates. Reader-facing top summaries are temporally stale.
2. Examined original `reference/swap-4.3.1/b1_11_frost_source/SWAP/readswap.f90` at pinned SHA, lines around 740–845: `SWKMEAN` accepts integers 1..7; `SWKMEAN=7` invokes `sub_Kavg_Szym`; `SWKMEAN=7 && SWKIMPL=1` is explicitly forbidden. Thus banning implicit mean7 matches historical reader, while failing to support valid *explicit* mean7 with its actual external tables remains an open composition/data-dependency issue. The same source produces a **warning** (not a hard rejection) for detailed weather plus snow. A coverage census must not treat a warning as an unreachable input combination, but cannot infer scientifically accurate snow sublimation either.
3. The canonical GAP_MATRIX reports an incomplete valid-input denominator, with 977 scoped typed reader calls and 293 bound local/host symbols; actual-valid reachability remains OPEN. All global counts of completely migrated families and remaining functional/numerical gaps are UNKNOWN. Consequently a blanket 100% functional completeness assertion is currently falsified by inadequate coverage evidence.
4. Tillage `SWTILL=1` is now functionally active in bounded corrected-water routes. The original source itself has confirmed invalid/stale hydraulic-cache and inconsistent redistribution behaviors, addressed via *explicit corrected reference variants*, not a claim of literal scientific equality. Current tillage field/management values are mostly explicitly synthetic. Many Windows/Ubuntu O0/O2 tests prove deterministic execution, numerical accounting and restart, not historical field validation or grid/time-step convergence.
5. The boundary/tillage50 contract retains two **zero-day** accepted attempts for active tillage paired-bottom9. Their correct refusal is not a positive supported configuration. Actual original reader permits the input tables, but physical/numerical compatibility for the requested dynamic scenario is unproven. Distinguish original-readable from actually executable and scientifically supported.
6. The release-status document makes exactly a restricted technical READY claim for Grassgrowth1827, Hupsel1096 and SaltFarm1461. It separately records original oxygen criterion FAIL, underqualified Hupsel reference comparisons, and no fully independently closed energy budget. This is compatible with a restricted technical release and incompatible with a blanket scientific equivalence PASS. Cross-platform maximal pressure spreads quoted there are reproducibility observations, not accuracy tolerances.
7. AGE dry-pond retained moments, independent full energy closure, original coefficient/Szymkiewicz data dependencies and incomplete valid reader-reachability remain unresolved. These are not automatically release blockers for the frozen named RC3, but block general nonmacro completeness or scientific equivalence claims in their respective scopes.

## Findings (audit-owned)
- **F01 CRITICAL for blanket historical completeness:** valid original functional denominator remains incomplete. Source: GAP_MATRIX coverage + readswap. Result FAIL (sufficiency of evidence), not proof that all uncounted functions are absent.
- **F02 MAJOR for generalized tillage scope:** authentic tillage scientific calibration and numerical convergence across vertical grids/time steps unqualified; synthetic bounded tests cannot support general soil-process scientific equivalence. Result NOT_QUALIFIED.
- **F03 MAJOR for general process-combination readiness:** original-readable tillage + paired bottom9 has explicit zero-day numerical refusals. Result FAIL for tested cases, broader domain INCONCLUSIVE.
- **F04 MAJOR for scientific equivalence:** original oxygen criterion FAIL, selected Hupsel reference uncertainty, incomplete independent energy closure, and confirmed legacy physics bugs under explicit corrected-reference policy. Result NOT_QUALIFIED.
- **F05 MINOR for provenance/decision process:** canonical status summaries and GAP_MATRIX canonical metadata lag actual Git head; single source-of-truth claim must not rely on outdated textual headers. Result FAIL for freshness; branch provenance itself verified.
- **F06 MAJOR methodological:** no independently executed timestep refinement, mesh refinement or full same-state discrete residual reconstruction was demonstrated in this audit. Result NOT_TESTED, not a model FAIL.

## Provisional adjudication (not certification)
- NAMED_RELEASE_READINESS: **REPORTED_READY_IN_QUALIFIED_SCOPE / INDEPENDENT_REEXECUTION_NOT_DONE**. Current audit found no evidence justifying revocation of the previously qualified narrow 3-profile technical claim; verification remains document-level.
- NOMACRO_FUNCTIONAL_COMPLETENESS: **NOT_QUALIFIED**. The denominator is unknown and known valid/input/combination domains are unresolved.
- NOMACRO_SCIENTIFIC_EQUIVALENCE: **NOT_QUALIFIED**. Reference/defect partition and independent discretization checks are incomplete.
- General scientific release approval: **NOT_SUPPORTED by the reviewed evidence**.

## Immediate, bounded independent verification required
1. Reconstruct valid call/reader/dependency domains and label inherited versus truly missing physical functions, using pinned original source and independent dataflow reachability. Start with tillage, explicit mean7, AGE dryout, weather/snow and bottom9.
2. Run independent reduced physical oracles (not using production evaluators) for soil/macro-free Richards and mass flux, tillage density-hydraulic updated caches and conservative redistribution.
3. Pre-register `DTMAX`/grid refinement across one wet-dry profile, one drainage/groundwater profile and one active management/thermal profile. Compare heads, water stocks, ET, discharge, solute and energy where defined.
4. Re-run a clean standalone RC3 three-profile cohort on a separately provisioned compiler environment, binding actual source/config/Fortran SHA and fixed original inputs. Recompute daily independent budgets from raw data. Do not copy previous PASS labels as fresh audit.
5. Keep original legacy FAIL/uncorrected reference and corrected successor results in separate rows.

## References
- `AGENTS.md`, `docs/status-a/{CURRENT_STATUS,CURRENT_ARCHITECTURE,TRACEABILITY}.md`
- `integration/f-ci/nomacro-complete01/GAP_MATRIX.json`
- `docs/science/{SWAP5_FUNCTIONAL_CLOSURE,NOMACRO_RELEASE_STATUS_20261114,NOMACRO_BOUNDARY_UNIT_TILLAGE50_CONTRACT_20261203,NOMACRO_TILLAGE_ORIGINAL_DEPTH49_CONTRACT_20261203}.md`
- Original source `reference/swap-4.3.1/b1_11_frost_source/SWAP/readswap.f90`
- PR #1841 #1842 #1843; PR #1844 remains independently unadmitted at first review
- Audit charter issue #1825
