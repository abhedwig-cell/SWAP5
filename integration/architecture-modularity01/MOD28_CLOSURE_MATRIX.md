# SWAP5 modularity and practical scope, 28 December 2026

This record distinguishes model execution from agreement with the historical model. The observed baseline is `a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5`. Builder [PR #2138](https://github.com/abhedwig-cell/SWAP5/pull/2138) merged into canonical at `8a453b14502a3396fb547859575c59403d31118f` with the exact tested tree after 17 successful PR workflows. Executor [PR #2141](https://github.com/abhedwig-cell/SWAP5/pull/2141) is still under review. Its head `f01a8e110ba9810e1ca4f972ec889ba3a445c54b` and GitHub's test merge `3f152fc79669e58ec72c16a40529c04ef7eff7a3` share the verified source tree `03e733cf09d7b58e9dca7a20787bbd055bdb0635`.

| Scope | Verified behaviour | Remaining decision or test |
|---|---|---|
| Ordinary project build | #2138, `cbf6334c1b11badc5c93ec5ef521a05212ec46da`. Historical PERF01 passed [52275104938](https://github.com/abhedwig-cell/SWAP5/actions/runs/52275104938), including 242 build inputs. | GNU15 O0/O2 parity remains open on the separate native fallow route. Compare identical prepared inputs before attributing divergence to a solver. |
| Optional executor | [52274729898](https://github.com/abhedwig-cell/SWAP5/actions/runs/52274729898) compiled policy with one provider and core profile with 17 at O0/O2. Ordinary build drops seven concrete providers and adds two contracts. Native water injects the executor explicitly. [52275176789](https://github.com/abhedwig-cell/SWAP5/actions/runs/52275176789) passed real Richards, macro trial, reject/replay, restart and rollback. | Retain shared backend admission checks. No change to the concrete numerical trial routine, physical configuration or owner of committed state. |
| Hupsel | Public practical water route 1096 days. [52275403377](https://github.com/abhedwig-cell/SWAP5/actions/runs/52275403377) separately verifies the 120-day fallow case, including 5 to 30 to 120 disk restarts. | Full historical actual growth, water storage, export and energy still require comparison against the frozen bounds. Trace the first differing input/state. |
| Grassgrowth | Practical public execution for 1827 days. | Retain the original held-out stress and thermal discrepancy. The refined DTMAX 0.01 diagnostic is a separate result. Reconcile thermal and energy budgets on the original route. |
| SaltFarm | Registered practical application for 1461 days with independent water and solute checks. | Restrict claims to the registered domain. No general historical chemistry equivalence. |
| Andelst | Existing registered v5 water acceptance covers 481 days with a prescribed two-crop calendar, drainage and its own restart. | Keep historical sharp-contact physics, heat and chemistry, and independent full-season mutable biology (#2136) separate. Require complete seasonal state, mass, root, cold and rollback evidence on that composition. No cross-field validation inferred. |

## Comparison with admitted nonmacro output

The [admitted Ubuntu run](https://github.com/abhedwig-cell/SWAP5/actions/runs/47785891088) used source `820f3192bf5712bc3cfd5863357d44f4910d2daf`. I compared the actual O0 and O2 archives with the corresponding executor actor runs below. In all 12 comparisons (three projects, two optimization settings, full and restarted), the daily JSONL, result.end and macro.bin bytes match exactly. Per optimization, this covers 4,384 full daily rows and 4,378 restarted rows. Project input hashes match. Only binding.build differs in checkpoint.json. The original provider stays at O2, while optimization varies for the generated donor and kernel. This establishes preservation for the registered practical profiles. It does not show cross-build checkpoint interchangeability or compatibility with every SWAP 4.3.1 project.

[Machine-readable comparison and recovery record](MOD28_EXECUTOR_ONLY_READBACK.json) contains the original and new artifact digests, row counts, native hashes and first differences from the separate fallow study.

## Integration hold

[Dependent PR #2142](https://github.com/abhedwig-cell/SWAP5/pull/2142) corrects two ARCH drivers that omitted the concrete executor. The parent alone cannot be admitted as a successful switch test. The [isolated checkout proof](https://github.com/abhedwig-cell/SWAP5/actions/runs/52291771264) targets `e9aa601` only. A separate [combined tree](https://github.com/abhedwig-cell/SWAP5/commit/1f384abf336a2a344b95475b1e1c889df8ee2b24) preserves the two switch tests and the checkout controls. Its local verification covers the two source guard layers only. Reconcile open heads and run the applicable checks on the actual candidate before integration.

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
