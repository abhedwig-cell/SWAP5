# SWAP5 modularity decision, 28 December 2026

**Hold canonical integration.** [#2138](https://github.com/abhedwig-cell/SWAP5/pull/2138) is admitted at `8a453b1450`. The executor in [#2144](https://github.com/abhedwig-cell/SWAP5/pull/2144) and the owner repairs in [#2149](https://github.com/abhedwig-cell/SWAP5/pull/2149) still need qualification together against canonical. No release.

GitHub test merge `149dec5318c611a6bc0f70126bd7d0c996fa4259` has the same tree as the locally tested [candidate](https://github.com/abhedwig-cell/SWAP5/commit/19feedd942773e97723ac992e4b96fe0cfd9f8ba). At 16:50 UTC, 72 workflows on #2144 and 17 on #2149 were queued or pending. No new hosted pass.

| Scope | Verified boundary | Remaining decision or test |
|---|---|---|
| Modular build | Independent policy and 17-source core profile at O0/O2. The ordinary Hupsel application and shared backend run without the concrete executor. The dual-mode bootstrap links it and allocates it only on activation. Native water injects it explicitly. Refused trials leave committed state unchanged. | Rerun architecture and owner checks on the final merge tree. The impact inventory reports 91 paths and grants no automatic admission. |
| Practical macro-off | Three registered projects, 4,384 days and 4,378 restarted daily records per optimization. Twelve full or restarted comparisons matched the admitted SWAP5 outputs. Current MC-SOL01 passed five grid cases, balances and cold restart at O0/O2. | Closed within that domain. Keep SaltFarm chemistry limited to the tested inputs. |
| Hupsel | Registered water route, 1,096 days. The local seven-day crop and two restarts passed. Oxygen failed its historical limit on day 584. | Cross the original GNU 15.2 inputs and builds in the 120-day fallow case. Verify growth, storage, export and energy against the original bounds. |
| Grassgrowth | Registered route, 1,827 days. Three original thermal days with restart passed. | Reconcile the held-out stress and energy differences using the original time step. |
| Andelst | Prescribed water profile, 481 days with restart. The four-cell dry and wet tests passed separately on the conditional stack. | Resolve the historical contact slowdown near day 2.81746 and node 25. Require full coupled heat, chemistry and mutable biology evidence. Keep [#2136](https://github.com/abhedwig-cell/SWAP5/pull/2136) separate. |

**[SETUP04 measurements](MOD28_STACK.json) and [raw evidence](MOD28_STACK.tar.xz).** The 40,000-column baseline crashed with an 8 MiB stack and ran with a 64 MiB stack. The compiled initialization routine reserved over 16 MB. Moving four test arrays to the heap before timing reduced the stack allocation to 2,104 and 5,720 bytes. Both versions ran at 8 MiB. All 18 flux and tangent sum pairs matched the earlier ones exactly. The incremental builds reused common objects. The 10,000 and 40,000 column speedups were 15.29 and 82.10 against minima of 3 and 8.

At 1,000 columns, the initial timing ratio failed at 1.103898 and the incremental build failed at 1.574948 against 1.10. A fresh build of the exact PR script measured 0.909594 (PASS), again with six matching sum pairs. Retain all observations. The script and solver limits stand. Require [SETUP04](https://github.com/abhedwig-cell/SWAP5/actions/runs/52339999114) and [MULTI04](https://github.com/abhedwig-cell/SWAP5/actions/runs/52339999056).

The original MULTI04-P1 worker ownership test on this head also fails compilation at `mod_drainage_dramet3_response.mod`. Its raw PROFILE04 list skips the dependency expansion. Rebuild and require the candidate commit and discard tests before admission.

**[Build dependencies](MOD28_DEPENDENCIES.json) and [logs](MOD28_DEPENDENCIES.tar.xz).** The paired builds now resolve DRAMET3. P1C passed locally. P2 missed the order-0 hybrid versus static limit (47.26 versus 38.06 ms, ratio limit 1.02). With the same worker binaries, 3 of 12 order-0 blocks and 0 of 12 order-1 blocks exceeded 1.02. All 96 observations matched within each order on flux and tangent sums. Diagnostic timings do not replace the original result.

**[F-SI39](MOD28_KSATEXM.json) and [logs](MOD28_KSATEXM.tar.xz).** The historical and current KSATEXM runs matched on the four checks at O0 and O2. All eight deliberate changes were rejected. The latest candidate passed the 42 source checks, stale fixture rejection, SETUP04 caller check and nine INT12-C negative controls.

**[Macro-off linkage](MOD28_LINK.json) and [logs](MOD28_LINK.tar.xz).** Earlier, eight cases passed at O0 and O2 with the concrete executor, inner provider and dual-mode bootstrap omitted from the checkout. All eight pairs matched. The ordinary Hupsel route and shared backend passed the independent link check. WU01 needs the concrete module at link time. Preserve that distinction.

**Parallel work.** A direct combination with [#2148](https://github.com/abhedwig-cell/SWAP5/pull/2148) and [#2150](https://github.com/abhedwig-cell/SWAP5/pull/2150) fails inventory validation because the earlier parent predates `verify_energy_owners.sh`. A local trial bound both guards to the actual intermediate parents. All 44 source tests passed. Six F-SI35 output files matched the noncombined run. Dry transfer was zero. In the wet case the reported storage change differed from transfer by 3.307e-18 cm against the 1e-12 cm limit. Rejection, rollback, restart and tenth-step recovery passed at O0/O2. This was a local test only. Use the actual integration parents and repeat the native tests if these branches are combined.

[Machine-readable results](MOD28_COLD_OWNER.json) · [Local logs and checksums](MOD28_COLD_OWNER.tar.xz) · [Prior evidence and limitations](MOD28_CLOSURE_MATRIX.md)
