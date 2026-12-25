# MIGRATION18 — actual static file-weather compile closure, current versus canonical

**STATIC_CLOSURE_ONLY_NO_NATIVE_EXECUTION_NO_ADMISSION.** This is a dependency inventory, not the four-day test or a bypass of its refused historical preflight.

The [original resolver comparison job](https://github.com/abhedwig-cell/SWAP5/actions/runs/51859184814/job/160329908544) ran to completion on the exact candidate c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce / tree ba27df278408b3adfa9938a75c9a95f8abbb6966 and exact canonical a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5 / tree b63f6928d78b9df6a4939fab7758e600b0ea8117. The original runner's three resolver inputs were checked on both trees; all lowercase .f90 paths in the source tree were materialized, the original resolver was invoked with `--all`, the ordered compile inputs and link/runner files were checked against the Git blob identities, and each recognized dependency respected compile order. Unresolved USE names printed by the original resolver were only `ieee_arithmetic` and `iso_fortran_env`. This is not an independent complete compiler scanner.

## Actual closure delta

| Item | Canonical | Candidate |
|---|---:|---:|
| Ordered Fortran compile source paths | 273 | 275 |
| Additional link / runner / resolver paths | 4 | 4 |
| Shared unchanged paths (both types) | 268 | 268 |

New providers:
- `src/runtime/mod_macropore_execution_contract.f90`
- `src/runtime/mod_macropore_runtime_policy.f90`

Changed paths:
- `src/process/macropore/mod_macropore_hydraulic_wall_exchange.f90`
- `src/process/macropore/mod_macropore_hydraulic_wall_rates.f90`
- `src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90`
- `src/runtime/mod_fmr_production_application_bootstrap.f90`
- `src/runtime/mod_fmr_serialized_multiswap_runtime.f90`
- `src/runtime/mod_fmr_serialized_reference_backend.f90`
- `src/runtime/mod_macropore_single_column_runtime.f90`
- `src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90`
- `tests/support/augment_bartholomeus_backend_sources.py`

No removed inputs. Original driver, linked historical HeadCalc, runner and stub template are byte-identical by Git blob. The immutable weather gzip and authority archive reference the same Git blobs; their contents and generated oracles were **not** read/executed in this static check. The original runner's flags, physical tests and thresholds were untouched. Independent log-readback re-derived the delta from every ordered path/blob record.

The full job-produced artifact id 17877405448, 35076 bytes, `sha256:b74cdeaa68473f92dcf54d05f28859919f4d28bc808534b6c7a62f20714cc372` records the recognized direct edges, source order and blob identities; its archive members have not been independently downloaded here. Companion JSON is derived from the authenticated job log and contains both complete ordered inventories.

## Consequence for owner reconciliation

This confirms the two macro contract/policy providers really enter the current file-weather compile closure; the previous 219-path historical list is insufficient. Shared wall-exchange and wall-rates providers also changed. Existing exact ARCH-MOD01/biological481/isolated policy-core, typed production and RossFast witnesses are useful bounded evidence for these changed owners, not substitution for the original authentic file-weather transaction and its external links. The original historical DATAQUAL12 source binding rejected the current candidate before native execution; [reconciliation proposal](MIGRATION18_FILE_WEATHER_OWNER_RECONCILIATION_20261225.md) remains in force. No old whitelist broadened; no native step authorized or run in this static job. Overall **HOLD** pending a valid scoped current owner selection and actual native test.
