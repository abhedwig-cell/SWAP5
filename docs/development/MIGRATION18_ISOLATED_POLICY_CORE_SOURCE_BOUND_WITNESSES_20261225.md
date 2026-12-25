# MIGRATION18 — isolated macropore policy/core source-bound witnesses

Evaluation target: PR #2136 draft, pinned candidate `c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce`, not a canonical admission. The current feedback registry marks these production paths as shared unresolved owner dependencies. This receipt recovers actual existing native evidence, not a new execution or general owner decision.

| Bounded witness | Actual model checkout (not workflow head) | Actual execution | Dependency carry-forward |
|---|---|---|---|
| Independent runtime policy | `8b1dde138acfbbc0cb544a49f017197ced873dda` | [Job 159371599245 / run 51565678309](https://github.com/abhedwig-cell/SWAP5/actions/runs/51565678309/job/159371599245): GNU Fortran 15.2.0, O0/O2 compile/link exactly one production provider and fixture, native PASS; [artifact 17758694071](https://github.com/abhedwig-cell/SWAP5/actions/runs/51565678309/artifacts/17758694071). | [Direct ancestor compare](https://github.com/abhedwig-cell/SWAP5/compare/8b1dde138acfbbc0cb544a49f017197ced873dda...c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce): behind 0, ahead 50, 31 changed files; neither compiled path changed. |
| Independent core profile | `ae849652bb77b5cc650d7f5bb6745794ae7f33eb` | [Job 159372678580 / run 51565999764](https://github.com/abhedwig-cell/SWAP5/actions/runs/51565999764/job/159372678580): actual O0/O2 compile/link of 17 production providers plus driver, native PASS; [artifact 17759828205](https://github.com/abhedwig-cell/SWAP5/actions/runs/51565999764/artifacts/17759828205). | [Direct ancestor compare](https://github.com/abhedwig-cell/SWAP5/compare/ae849652bb77b5cc650d7f5bb6745794ae7f33eb...c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce): behind 0, ahead 48, 31 changed files; none of 18 logged compiled paths changed. |

Policy compiled paths: `src/runtime/mod_macropore_runtime_policy.f90` and `tests/modularity/test_macropore_runtime_policy_independent.f90`. Actual markers `MACROPORE_RUNTIME_POLICY_INDEPENDENT_COMPILE_LINK_AND_VALIDATION_PASS` on both optimizer arms.

Core actual native marker `MACROPORE_CORE_PROFILE_INDEPENDENT_EXECUTOR_FREE_LINK_PASS` on both optimizer arms; authenticated receipt source digests:

| Exact compiled path | SHA-256 at historical model pin |
|---|---|
| `src/process/macropore/mod_macropore_dynamic_shrinkage.f90` | `aab6a789802c575adcb5e37dd17f5d925cb416a4d9c293802c9df0069f1ad8fb` |
| `src/runtime/mod_macropore_continuation_state.f90` | `ce0e8289429f7bacfb4c04ce49fbec4a6d2500f0d383ce7fb8970e34eb216dc6` |
| `src/process/macropore/mod_ppa_wu05a5_top_partition.f90` | `86f0af006c8ae3a2d58124b0bd1fa2a61d85813051da38eef84c8b9df946a001` |
| `src/process/macropore/mod_ppa_wu05a5_multi_domain_process.f90` | `6482e11f9c95f5e8ec338507238a230702355f7b53be311816f341d6a6cb10b7` |
| `src/process/macropore/mod_ppa_wu05a6_rapid_drain_rate.f90` | `75e49a060ff8bf5b8e45a95ac0ea7872daf7380afab95de244780e92f02dac94` |
| `src/process/macropore/mod_macropore_hydraulic_wall_exchange.f90` | `93d4d2fa8f0223d0707899f2abad148d51fb4eb8ef40ad7302e15a17de51744b` |
| `src/process/macropore/mod_ppa_wu05a6_saturated_exchange_rate.f90` | `f5b7da3d5e657812593b7851561d83fa7f64d69394d86216b1ae04ef23f5510e` |
| `src/process/macropore/mod_ppa_wu05a6_saturated_sources.f90` | `b352cbd98fec32eadeef31ee6dd42d065a491c90a4ae11d631d6af081fb1dec3` |
| `src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90` | `37961421cec5e24791e7721770d12df94ff2ca8d8caab5759aae8b19de0fece2` |
| `src/process/macropore/mod_ppa_wu05a6_unsat_absorption_rate.f90` | `d81c388c6f765e432b596d121da2ca96a7b8ee7b547d833e8602bb3198d7a6ee` |
| `src/process/macropore/mod_macropore_hydraulic_wall_rates.f90` | `20e7a2f7835a8ee0b9900dcb256ea6949f2ba6d444633aa66d807e4fc05e59c9` |
| `src/process/macropore/mod_ppa_wu05a6_top_inflow_limiter.f90` | `62bdc0e3b5891c41737f24f2b918182f495f15cbccd37642e3c7baf7e0503cd6` |
| `src/process/macropore/mod_ppa_wu05a6_rate_bundle.f90` | `30818a51fcc7e65ca9d44efa802a78a44a9462eb900c12a828fa9ca30b1105ef` |
| `src/process/macropore/mod_ppa_wu05a6_sorptivity_history.f90` | `ea1b5008abcf6241b82acc38e33526ca0833f9ac592884f729c42655c1b855c9` |
| `src/runtime/mod_fmr_macropore_configuration.f90` | `8c71e63e5d4787b1c1b8d167542c3226bcc37ac1c607c59e0823f663c149283c` |
| `src/runtime/mod_macropore_runtime_policy.f90` | `76821f1736b9bf5665bdd5e8cf1123d0b74b5b24c535d3ed261247c9230430de` |
| `src/runtime/mod_fmr_macropore_core_profile.f90` | `25df57d4567bf78a25893f420a8642d59b93dac2f164c4707ef7d7578974d90b` |
| `tests/modularity/test_macropore_core_profile_independent.f90` | `2537469ef9a2b7e3511f81099a4435da9dcc9af270ec449396469f27580fb315` |

Historical core closure explicitly excluded concrete single-column executor, inner provider and soil-water solver contract; the two additional paths now forbidden by the registry (Reference backend and abstract execution contract) were absent from those 18 actual inputs. The compare verifies unchanged inputs, not unchanged production dependencies outside that closure. Authenticated job logs and direct ancestry were read; artifact pointers retained, ZIP contents not extracted.

**Decision:** carry these two bounded source-bound native passes in the candidate owner map. Do not repeat their physical kernels merely to rediscover unchanged results. A separate bounded current-registry execution is justified only if its new registration/link inventory itself needs qualification; do not infer passing current registry, production bootstrap, macro/non-macro coupling, unified solver admission, or full moving F-CI. Keep historical hosted strict A7/A8 discrepancy separate from the exact local GNU14.2 strict witness. No release, canonical merge, source change, or new native run follows from this receipt.
