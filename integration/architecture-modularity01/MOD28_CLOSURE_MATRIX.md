# SWAP5 modularity and practical scope, 28 December 2026

**Decision.** Independent build admitted. The combined architecture is in [draft #2144](https://github.com/abhedwig-cell/SWAP5/pull/2144), with [build repair #2145](https://github.com/abhedwig-cell/SWAP5/pull/2145) and [thermal verification repair #2147](https://github.com/abhedwig-cell/SWAP5/pull/2147) pending integrated CI. Registered nonmacro use is functionally closed. Complete historical and scientific equivalence remains open.

[Local results on the actual GitHub test merge](MOD28_PR2144_LOCAL.json) include all 47 source tests, PERF01, INT12-C evidence validation and fresh HYST/B1.12 O0/O2 tests. See [combined candidate details](#combined-candidate-for-review) below.

This record distinguishes model execution from agreement with the historical model. The observed baseline is `a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5`. Builder [PR #2138](https://github.com/abhedwig-cell/SWAP5/pull/2138) merged into canonical at `8a453b14502a3396fb547859575c59403d31118f` with the exact tested tree after 17 successful PR workflows. Executor [PR #2141](https://github.com/abhedwig-cell/SWAP5/pull/2141) is still under review. Its head `f01a8e110ba9810e1ca4f972ec889ba3a445c54b` and GitHub's test merge `3f152fc79669e58ec72c16a40529c04ef7eff7a3` share the verified source tree `03e733cf09d7b58e9dca7a20787bbd055bdb0635`.

| Scope | Verified behaviour | Remaining decision or test |
|---|---|---|
| Ordinary project build | #2138, `cbf6334c1b11badc5c93ec5ef521a05212ec46da`. Historical PERF01 passed [52275104938](https://github.com/abhedwig-cell/SWAP5/actions/runs/52275104938), including 242 build inputs. | GNU15 O0/O2 parity remains open on the separate native fallow route. Compare identical prepared inputs before attributing divergence to a solver. |
| Optional executor | [52274729898](https://github.com/abhedwig-cell/SWAP5/actions/runs/52274729898) compiled policy with one provider and core profile with 17 at O0/O2. Ordinary build drops seven concrete providers and adds two contracts. Native water injects the executor explicitly. [52275176789](https://github.com/abhedwig-cell/SWAP5/actions/runs/52275176789) passed real Richards, macro trial, reject/replay, restart and rollback. | Retain shared backend admission checks. No change to the concrete numerical trial routine, physical configuration or owner of committed state. |
| Hupsel | Public practical water route 1096 days. [52275403377](https://github.com/abhedwig-cell/SWAP5/actions/runs/52275403377) separately verifies the 120-day fallow case, including 5 to 30 to 120 disk restarts. | Full historical actual growth, water storage, export and energy still require comparison against the frozen bounds. Trace the first differing input/state. |
| Grassgrowth | Practical public execution for 1827 days. | Retain the original held-out stress and thermal discrepancy. The refined DTMAX 0.01 diagnostic is a separate result. Reconcile thermal and energy budgets on the original route. |
| SaltFarm | Registered practical application for 1461 days with independent water and solute checks. | Restrict claims to the registered domain. No general historical chemistry equivalence. |
| Andelst | Existing registered v5 water acceptance covers 481 days with a prescribed two-crop calendar, drainage and its own restart. | Keep historical sharp-contact physics, heat and chemistry, and independent full-season mutable biology (#2136) separate. Require complete seasonal state, mass, root, cold and rollback evidence on that composition. No cross-field validation inferred. |

## Local reproduction of the #2147 architecture workflow

[Paired results](MOD28_SPARSE_ARCH.json) and [raw logs, inputs to the checks and binary endpoints](MOD28_SPARSE_ARCH.tar.xz) bind the two sparse checkout patterns and the five native workflow command blocks to GitHub test merge `8bde37d92a9cb3504c83d552ed5bb675abb9b913`. A reused shallow clone passed 27 source controls and selected fresh native execution. GNU Fortran 14.2 rebuilt 189 shared sources per optimization. At each of O0 and O2, all nine base runs, six linked probes and seven cold events reproduced the corresponding #2145 streams. Direct and restored 404-byte endpoints match within and across builds. This covers the standard native2 test only.

The archive also records 24 failed canonical jobs in 12 workflows shared with #2144. Their last recorded step was checkout. The corresponding candidate definitions limit the checkout. The terminal failure cause and hosted result remain unverified. Inspect the [architecture run](https://github.com/abhedwig-cell/SWAP5/actions/runs/52312722762), [F-CI110](https://github.com/abhedwig-cell/SWAP5/actions/runs/52312722776) and the canonical-target checks before admission.

## Optional combination with rain draft #2146

The two siblings of #2145 merge cleanly in Git. The resulting source guard refuses the thermal workflow because its rain baseline predates #2147. The [conditional one-line correction](MOD28_DRAFT_COMPAT.patch) pins the exact #2147 parent in that combined tree only. Replaying it reproduced tree `23c8293cda9785c4c12fcbafee6b56bbb1b72d28`. Neither branch was changed. Do not apply to #2147 alone or require #2146 for architecture admission.

[Readback](MOD28_DRAFT_COMPAT.json) and [raw tests](MOD28_DRAFT_COMPAT.tar.xz) include 43 passing architecture checks, live and original thermal controls, and O0/O2 synthetic rain comparisons. One callback-only mutation of an inherited file was never read. The actual worktree alteration and tree substitution were both rejected. These checks do not qualify Andelst field performance or replace combined CI.

## Grassgrowth thermal qualification and first Andelst restart

[Draft #2147](https://github.com/abhedwig-cell/SWAP5/pull/2147) repairs the CI path after #2145. [Measured results](MOD28_THERMAL_OWNER.json) and [logs](MOD28_THERMAL_OWNER.tar.xz) distinguish the historical evidence, the source guard and the actual local simulations. GitHub test merge `8bde37d92a9cb3504c83d552ed5bb675abb9b913` has the same tree as the locally verified repair. The model executions used #2145. The only two changed files are the thermal workflow and its pinned entry in the source verifier.

* **Checkout and evidence.** The two active Grassgrowth jobs now omit only 2,342 nonmacro zip payloads. The old command failed before model execution because an exact five-path assertion saw 594 changed production files. Both immutable thermal owners now pass their original checks. Current code must pass the live verifier and the unchanged numerical jobs.
* **Grassgrowth, GNU 14.2.** All five current drivers passed at O0 and O2. Three original days with a day-one restart preserved the complete checkpoint within each build. Water, crop and conductive budgets and the physical payload match across builds. The executable binding, generated-source path and checksum are build-specific. Maximum absolute daily water residual was 2.362e-14 cm. Maximum absolute daily conductive residual was 4.741e-11 J/cm². Ten invalid streams and eight invalid profile cases were rejected per build. The historical seasonal discrepancy remains open.
* **Andelst, original macro input.** At day 1.017 the uninterrupted and day-one restart results match within each build and the physical payloads match across builds. Both builds rejected bad checksums, truncation and foreign bindings. The short run does not resolve late convergence, a full crop season or the separate corrected-source case.
* **Admission.** The stacked PR does not target canonical, so its status cannot supply the hosted thermal result. Check the combined canonical-target PR with its original runner and compiler settings. Sibling #2146 touches the same source verifier and needs explicit reconciliation if combined.

## Independent local qualification of the #2145 test merge

[Results](MOD28_MERGE_NATIVE.json) and [143 archived records](MOD28_MERGE_NATIVE.tar.xz) bind GNU Fortran 14.2 runs to test merge `232b5156efae10e7cba423f59ab5b9caf9ee5324` of #2145 into #2144. The tree equals the #2145 head. The production source tree equals #2144. These are local results. Hosted qualification and integration on canonical remain outstanding.

* **Standalone macro-off.** FKT22 and the poisoned workspace test each compiled their 170-source plan at O0 and O2 in a sparse worktree without the seven concrete providers. Both scripts passed, including their cross-optimization checks. The ordered paths and source hashes match those resolved in the joint tree.
* **Explicit injection and state.** Nine original native executions and six additional probes per optimization passed with identical stdout across O0/O2. An extra A8 test refused both missing and reset executors before any transaction or head calculation. Invalid replacements left the owned copy usable after the original executor went out of scope. Both FAHL49 ownership probes passed.
* **Restart.** The 404-byte endpoint was identical across continuous and cold restart runs at both optimizations. Six refusal controls preserved the origin. This covers the two-node native fixture. Andelst seasonal restart remains a separate claim.
* **Parallel and crop contracts.** The two parallel drivers matched the literal baseline pool implementations using the same dependency set. The crop codec passed its atomic reuse controls and reproduced the legacy negative controls at both optimizations. This does not qualify a growing season.
* **Source selection.** The depth-32 sparse checkout passed 27 scope, five closure and ten live literal tests. Seven original tests passed on the historical ARCH15 tree. The source-only worktree independently selected native execution. F-CI preflight and feedback ran as source checks. Local worktrees shared Git objects, and these checks do not represent runner timing.

## Current state ownership and local F-CI110 checks

Read the [source anchors and results](MOD28_FCI110_LOCAL.json) alongside the [original call graph](ACTUAL_CALLGRAPH.md). The [archive](MOD28_FCI110_LOCAL.tar.xz) includes a reproducible source comparison, the two distinct routes and raw test records. Static anchors show branch locations, not runtime coverage.

| Entry point | Who owns the state at test merge `232b5156`? |
|---|---|
| Original donor | `daily_coupling.py` prepares a private day and verifies its receipt. Discard drops the proposal. Accept verifies it again and publishes the checkpoint before moving the origin. A failed disk publication requires recovery. This wrapper matches canonical. |
| Native macro water | `main_water.f90` explicitly injects the executor, restores or creates committed water, captures a checkpoint and checks the supplied-source budget before committing. The concrete `runtime_execute` body is byte-identical to canonical. |
| Multi-column FMR | The dual-mode bootstrap compiles the concrete type but allocates it only when enabled. The backend owns its copy. The direct path commits through the backend. The ordinary and owned energy receipt paths additionally validate provenance before calling the transaction kernel. In all three cases F-KT owns physical publication. Receipt validation does not replace the physical mass check. |

All eleven F-CI110 owner scripts passed locally. Three of these reused the WU01 test with byte-identical output. Count this as one group of application cases. The first application fixture link failed before execution when the extracted compiler chose static libgfortran. A separate copy of the same compiler with the shared runtime restored passed the unchanged test at O0 and O2. Both attempts are retained. The 12 hydraulic comparisons kept identical iteration and backtracking counts. Maximum printed head difference was 1.049712e-6 cm (limit 0.05 cm), maximum mass metric 8.604228e-16 (limit 1e-12). The 40 scale initializations covered 1 to 10,000 tiles. No speed or hosted-run claim follows.

## Boundary checks and one separate historical discrepancy

[Verified results](MOD28_BOUNDARY_READBACK.json) and [raw local logs](MOD28_BOUNDARY_LOGS.tar.xz) cover the dependent repair. At 2026-12-28T13:28:15Z all 72 workflows for #2144 and all 7 for #2145 remained queued. The #2145 head `58df60d42d4fa708046ed9d93c42ae931052d92e` and its test merge `232b5156efae10e7cba423f59ab5b9caf9ee5324` have the same tree `3d216377de4bd5bf1ed014ecee7e5bb1c9fef6c8`. No production source changed relative to #2144. Do not merge either candidate on these local results alone. Recheck applicable CI on the actual combined head, then verify the resulting canonical tree.

| Question | Measured result | Limit or next action |
|---|---|---|
| Can the runtime compile without the concrete executor? | The crop/temperature target reaches 169 providers. Against canonical's 174, seven concrete dependencies leave and two contract/policy sources enter. The original 173-file expectation was stale. Checks now reject same-size substitutions. | This is one target. The separate ordinary build and injected runtime evidence remains below. |
| Can the legacy tests build? | The missing DRAMET3 provider blocked PERCH20. Repairing the compile order enabled its actual continuation and A9/MIGMAC11 at GNU 14.2 O0/O2, including retry and restart. A10 and PERCH20 restart also passed on #2144. | Both repaired plans have identical ordered inputs on the fetched #2145 head. Other legacy lists have pre-existing static warnings. No general build claim. |
| Is the prescribed flux boundary preserved? | The original independent gate passed at the exact #324 merge. The current independent runner passed WU02 and WU01 at O0/O2, including nonzero prescribed flux, exact end time, mass limit of 1e-12, context rejection and release. | WU02 now rejects unresolved storage/drainage roles before testing the explicit production roles. Original criteria retained. |
| Why does the corrected B1 source event stop? | The modified Andelst event passes on 8f3f2d487 and b49a8b625. The next first-parent merge ce599e02c rejects it. The failure is identical before ARCH-MOD01 on d56aaaaf5, on canonical and on #2144. | The original transaction result cannot be reused under the fresh check. This is separate from the 481-day water case and the invalid negative-head synthetic fixture. |

**Andelst diagnostic.** On side-branch commit [b2675fbe9](https://github.com/abhedwig-cell/SWAP5/commit/b2675fbe94ffe58e6ae710bba22de110601efc2c), the parent has the same src tree and test inputs as b49a8b625. The first provisional candidate at iteration 27 has the same node 2 head as the old accepted event. With all 112 printed heads unchanged, refreshing the exchange changes the total residual from 3.5233e-14 to 1.6206e-12, above 1e-12. Eight successive provisional candidates fail the fresh total test. At iteration 64 the node 22 head increment also exceeds its limit by a factor of 4.7827. The trace adds output only. Its stdout matches the uninstrumented refusal. Keep the fresh test. Examine the coupled corrections and source update at iterations 27 to 62 before reconsidering acceptance. Require fresh local and total balance, head convergence and transaction replay, commit and restart at both optimization levels. The original field case and general macropore science remain open.

## Comparison with admitted nonmacro output

The [admitted Ubuntu run](https://github.com/abhedwig-cell/SWAP5/actions/runs/47785891088) used source `820f3192bf5712bc3cfd5863357d44f4910d2daf`. I compared the actual O0 and O2 archives with the corresponding executor actor runs below. In all 12 comparisons (three projects, two optimization settings, full and restarted), the daily JSONL, result.end and macro.bin bytes match exactly. Per optimization, this covers 4,384 full daily rows and 4,378 restarted rows. Project input hashes match. Only binding.build differs in checkpoint.json. The original provider stays at O2, while optimization varies for the generated donor and kernel. This establishes preservation for the registered practical profiles. It does not show cross-build checkpoint interchangeability or compatibility with every SWAP 4.3.1 project.

[Machine-readable comparison and recovery record](MOD28_EXECUTOR_ONLY_READBACK.json) contains the original and new artifact digests, row counts, native hashes and first differences from the separate fallow study.

## Integration hold

[Dependent PR #2142](https://github.com/abhedwig-cell/SWAP5/pull/2142) corrects two ARCH drivers that omitted the concrete executor. The parent alone cannot be admitted as a successful switch test. The [isolated checkout proof](https://github.com/abhedwig-cell/SWAP5/actions/runs/52291771264) targets `e9aa601` only. A separate [combined tree](https://github.com/abhedwig-cell/SWAP5/commit/1f384abf336a2a344b95475b1e1c889df8ee2b24) preserves the two switch tests and the checkout controls. The checkout-only witness predates the later source controls and cannot certify the combined candidate.

## Combined candidate for review

[Draft #2144](https://github.com/abhedwig-cell/SWAP5/pull/2144) combines #2141, #2142 and [#2143](https://github.com/abhedwig-cell/SWAP5/pull/2143) without moving their branches. Candidate `d9f68d7500bc5e1e213690f1c687f65458e35332`, canonical `8a453b14502a3396fb547859575c59403d31118f`, GitHub test merge `05d1ddb23c316c0865863d730ecca8cc5f5dfd03`. The actual fetched merge and the locally qualified candidate have identical tree `1f0b9e57b5d66dfe38850f70ee24d181cff4db99`. The source, app and tools match the measured executor actor. The common src tree is `f81edd29eac4f61b619ed20856ca70110897bdca`.

| Evidence | Actual local result | Limit |
|---|---|---|
| GNU Fortran 14.2 build | O0 and O2. Ordinary project uses 233 providers without the concrete executor. Native water uses 205 with explicit injection. Nine ARCH executions per optimization include the off/on/off switch, rejected replacement and immediate retry. Seven native cold and refusal cases preserve the accepted endpoint. | Separate physical adapters remain. |
| Source and dependency controls | 27 ARCH, 5 closure, 8 live literal and 7 original ARCH15 tests. The original literal assertion failed when applied directly to a later tree. It now runs on its actual owner. The new suite compares the inherited proof to the original and exercises live refusals. 93 changes to trees and readers refused. | The selector reports BLOCKED_OWNER_SELECTION. F-CI source checks grant no numerical admission. |
| Historical and current INT12-C | Original owner `f2e825d99` and 33 controls passed. Five unchanged drivers linked on the current build with identical O0/O2 streams. Restricted Hupsel output matches the original hash. Eight real application drivers passed at both levels, including Black and Boesten. Nine evidence mutations refused. | The old standalone build also hits a compare-reals warning in current code. Current linked drivers use the existing ARCH build. No threshold changed. |
| Hydraulics and roots | 256 literal cases per optimization with zero mismatches. Seven certificate drivers on 180 providers gave identical O0/O2 output. The density and supply drivers matched across all eight direct, restarted and optimization runs. Rechecked 187 hydraulic and 292 root inputs. | Applies only to the tested forcing and root settings. |
| Concurrent execution and crop restart | Each worker driver matched its baseline and gave the same output at both optimization levels. All eight native schema files matched legacy bytes at O0 and O2. Atomic read, absent state and reuse controls passed. | This verifies codec and worker behaviour, not a crop-season qualification. |
| Evolving free drainage | Real macro switch and explicit pressure-history diagnostic matched across O0/O2. Midday in-memory continuation passed. | Default first-step temporal refusal persists. The 1000 versus 64000 interval pressure difference is 0.0094783 cm. The one-day continuation is matrix only. No default-policy or accuracy claim. |

The supported practical nonmacro scope is functionally closed according to the unchanged RELEASE06 authority. It lists no remaining practical blockers or dependencies. The twelve readbacks above show preservation on the same production sources. Keep specialist historical combinations, the censored case, oxygen, precision and thermal questions separate. No new release or denominator expansion.

[Joint source-bound tests](https://github.com/abhedwig-cell/SWAP5/blob/d9f68d7500bc5e1e213690f1c687f65458e35332/integration/architecture-modularity01/MOD28_JOINT_GNU14.tar.xz), SHA256 `46d5b24784888d6f6d2102e76a419fcc789f94e16771c2b4a1e0903c7c20d4ac`. [Supplementary local evidence](MOD28_INTEGRATION_GNU14.tar.xz), 124 members, SHA256 `cbf16b3ec75b6a35b316d493d0ada511bf1a33748cade7f38a4a260b9107ecbf`. The archive contains raw reports and a local comparison script. Its temporary execution paths identify the original runs. It is not a standalone executable distribution.

At submission 72 workflows were queued for this combined head. Inspect [ARCH-MOD01](https://github.com/abhedwig-cell/SWAP5/actions/runs/52299944916), [worker and codec](https://github.com/abhedwig-cell/SWAP5/actions/runs/52299943365), [canonical F-CI](https://github.com/abhedwig-cell/SWAP5/actions/runs/52299942888), [PERF01](https://github.com/abhedwig-cell/SWAP5/actions/runs/52299942971), [HYD](https://github.com/abhedwig-cell/SWAP5/actions/runs/52299945007) and [INT12-C](https://github.com/abhedwig-cell/SWAP5/actions/runs/52299943377) on the combined head. Reconcile all other checks against their owners. Verify current base, branches and tested tree before admission. Do not separately admit the superseded parent that lacks the switch repair.

## Direct evidence

The tested executor actor is `32a3f8ea4febdeb2a675b8e83e6fc662e58427eb`. The integration candidate `c2cdcea34da6f974db61fa93cf1e362d05f81f1f` adds source and evidence controls. The modularity archive SHA256 is `d78761c08e884b7fe3854fc620e8c6c2e5dcb25f6e0f0dff7506a5c3267387d7`. All six Hupsel outputs match the GNU13 builder runs for all five roles at both optimization levels. The original source trial is unchanged from the runtime_execute entry through the end of the module.

[GNU15 O2 practical run](https://github.com/abhedwig-cell/SWAP5/actions/runs/52277027243), artifact 18041744856, SHA256 `30b6b24cb0b1aeb4492c31f22758db925920109ff7da96037c8d5b465e7e33e1`. Independent readback checked all 4384 daily balances and 4378 resumed rows against the uninterrupted runs and both native endpoint members per project. Public discard, replay and recovery passed. The previous GNU13 preparation refusal [52276898044](https://github.com/abhedwig-cell/SWAP5/actions/runs/52276898044) was a compiler selection error before execution.

[GNU15 O0 practical run](https://github.com/abhedwig-cell/SWAP5/actions/runs/52277484635), artifact 18042836527, SHA256 `727e8279762ffe4a4c69b50f3ac41a63ea78068bc45ef12a6f027a97437538c7`. All 4384 days and all 4378 resumed rows were rechecked at O0 too. For each of the three projects the entire daily JSONL stream and the final result.end and macro.bin are byte-identical across O0/O2. Maximum absolute daily water residuals were 6.065593187549073e-14 cm (Grassgrowth), 9.996976916e-11 cm (Hupsel) and 5.1042634e-11 cm (SaltFarm), inside the original 1e-10 cm bound. Hupsel's margin is small. The distinct historical 120-day fallow case cannot be used to infer GNU15 equality on that native path.

[Andelst water O0 and O2](https://github.com/abhedwig-cell/SWAP5/actions/runs/52277129488) completed 481 days with the original 20-second process cap. Both full CSVs and all 481 daily native SHA256 values match across optimizations. Each own restart from day 480 reproduces the full daily history and native endpoint. Decimal recomputation from daily rows gives maximum absolute daily, cumulative and component residuals of 6.038e-13, 3.605047860e-11 and 6.49329e-13 cm respectively. This is the v5 prescribed water profile. The original source includes heat, which this explicit profile disables. Mutable biology and SWAP 4.3.1 model equivalence remain unqualified.

| Artifact | SHA256 |
|---|---|
| O0 18046505975 | `df8087fad734e51e79c864e1b99f8a2ca2e5e86b4141b17f286a0c2e1e714815` |
| O2 18044520389 | `28ca8cfd92bd087a8b113026632477302f6070fafa2e59e576e79a6defeacf78` |

## Existing authorities

- [Practical nonmacro scope](../f-ci/nomacro-complete01/RELEASE06_STATUS.json)
- [Historical project matrix](../dataqual12/MIGRATION_MATRIX.json)
- [Andelst prescribed water](../macro-release06/CANONICAL_ADMISSION_RECEIPT.json)

Full historical compatibility and whole scientific equivalence remain open. No release or change to Dot's #2140 is included.
