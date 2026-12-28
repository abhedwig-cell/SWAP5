# SWAP5 modularity decision, 28 December 2026

**Hold canonical integration.** [#2138](https://github.com/abhedwig-cell/SWAP5/pull/2138) is admitted at `8a453b1450`. [#2154](https://github.com/abhedwig-cell/SWAP5/pull/2154) at `32b5a0fec2759a191cc9eebea800259febc25a05` is still a draft. Its GitHub test merge `4a9814650194e4f54223ef8fea38272d2000e1bc` has the same tree `335c82cf08182a26fdefcd0e3677381edf4c5a99`. Its base is now integration/f-ci-canonical at 8a453b1450. A local merge-tree calculation against canonical also gives this tree. Neither calculation updates canonical. No release.

| Scope | Verified boundary | Remaining decision or test |
|---|---|---|
| Modular build | Independent policy and 17-source core profile at O0/O2. The ordinary Hupsel application and shared backend run without the concrete executor. The dual-mode bootstrap links it and allocates it only on activation. Native water injects it explicitly. Refused trials leave committed state unchanged. | Require hosted results and recheck the final integration tree. The latest #2154 delta has 112 paths. The selector still requires owner qualification. |
| Practical macro-off | Three registered projects, 4,384 days and 4,378 restarted daily records per optimization. Twelve full or restarted comparisons matched the admitted SWAP5 outputs. Current MC-SOL01 passed five grid cases, balances and cold restart at O0/O2. | Closed within that domain. Equivalence to every SWAP 4.3.1 case is unproven. Keep SaltFarm chemistry limited to the tested inputs. |
| Hupsel | At O0 and O2 the 1,096-day refined root profile matches canonical exactly, including all 32 saved states. Both trees meet 36 of 37 SWAP 4.3.1 bounds. The separate 525-day run ends before the divergence. | Diagnose the oxygen difference on day 584. Keep the 120-day fallow case separate and cross its GNU 15.2 inputs and builds. Verify remaining growth, storage, export and energy claims independently. |
| Grassgrowth | Registered route, 1,827 days. Three original thermal days with restart passed. | Reconcile the held-out stress and energy differences using the original time step. |
| Andelst | [PR #1855](https://github.com/abhedwig-cell/SWAP5/pull/1855) admitted a 481-day original-initial water and fixed-calendar profile with the v5 hydraulic wall and exact checkpoint chaining. This is historical evidence. Separately, the original-input research run completes two days with exact cold restart. | MIGMAC01 fails on canonical and #2154 alone. A local combination with #2148 and #2150 passes this short event. Qualify the combined changes separately. The free coupled contact control stalls after 34 logged segments. Resolve the step near day 2.81746 and node 25. Preserve the 90 s limit, five trials and rollback comparison. Full heat, chemical and biological equivalence remain open. |

### Direct checks and limits

[Results](MOD28_PERF73.json) and [inputs, checks and logs](MOD28_PERF73.tar.xz) bind the following local tests to 32b5a0fec2. The application bootstrap and poisoned workspace tests passed with identical O0 and O2 output. The SI39 historical and current logs matched. The four [KT22](MOD28_KT22.json) input sets matched their earlier execution. This is a source comparison for KT22.

All 20 paired runs against 82d9938976 matched the printed mass checksum and solver counts, with 5,000 calls per variant per pair. Median candidate to baseline wall time ratios were 0.947 for reference and 0.925 for directional. Individual ratios ranged from 0.762 to 1.197. These results do not establish a general speed advantage.

The 193 thermal inputs were checked against HEAD. Only the serialized backend differed from b3f161edc0. At both optimization levels, all four test outputs and the thermal CSV matched the earlier run byte for byte. Across three accepted intervals and 12 node records per build, the largest nodal error was 6.241e-13 J/cm² rounded up. This covers the thermal component and EB-I23 through EB-I25. [Full energy remains open](MOD28_THERMAL71.json).

The [cold Hupsel test](MOD28_OWNER72.json) used e0feb61dd3 before the workflow and guard update. Six CSVs and the checkpoint matched across O0 and O2 after 994,976 accepted substeps per build. Restart on day 2 matched. Recalculation over 526 windows from the printed stocks and fluxes gave +5.1145e-14 cm of water and -7.4032e-11 mg/cm² of solute, with zero stock discontinuities. These are SWAP5 consistency checks.

### Integration decision

At 22:09 UTC the [architecture](https://github.com/abhedwig-cell/SWAP5/actions/runs/52393432190) and [canonical](https://github.com/abhedwig-cell/SWAP5/actions/runs/52393430679) checks were pending. All 74 #2154 workflows awaited execution. Check why SI39, KT22 and PERF-CANON01 B1 have no recorded run on this head. Recheck the head, base, test tree and required owner results before merging.

In the older [#2149 workflow](https://github.com/abhedwig-cell/SWAP5/actions/runs/52341474580) both native contact jobs timed out in the five-trial executable after 90 seconds. The thermal job was cancelled separately. Neither counts as a #2154 result. Preserve the [contact controls](MOD28_CONTACT25.json) and verify the [current workflow](https://github.com/abhedwig-cell/SWAP5/actions/runs/52393434791).

[Local checkout proposal](MOD28_THERMAL74.patch) and [verification](MOD28_THERMAL74.json) are separate from #2154. The #2149 thermal job spent 453 s in checkout and was cancelled during compilation. Selecting 786 paths locally preserved all 193 thermal inputs, 42 scope tests, historical controls, 432 stock cases per build, fault checks and byte-identical thermal results. Only the thermal checkout and its guard pin change. Await the current job before applying. No hosted timing claim.

[Earlier matrix, owner evidence and run links](https://github.com/abhedwig-cell/SWAP5/blob/a62b87024b1e29c2f99c5e5bc885c6602d53af92/integration/architecture-modularity01/MOD28_DECISION.md)
