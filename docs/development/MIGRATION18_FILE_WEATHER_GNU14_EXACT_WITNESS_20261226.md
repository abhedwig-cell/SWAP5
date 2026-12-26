# MIGRATION18 — exact local GNU Fortran 14.2 file-weather witness

**Focused local exact PASS, original hosted GNU15.2 strict FAIL unchanged, formal owner / F-CI admission HOLD.**

- Candidate `c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce`, exact tree `ba27df278408b3adfa9938a75c9a95f8abbb6966`; [separately persisted local diagnostic selection](https://github.com/abhedwig-cell/SWAP5/blob/48b6964d3f0d5e85be176d40c0d2b1b71d2598a0/integration/audits/MC_CROP01_FILE_WEATHER_PRODUCTION_STATUS.json), tree `698d3a1f9e71726da27f74186cafb577e4b48036`. Exact sparse checkout: complete src, nine immutable blob checks, raw historical authority archive restored from Git, clean source diff, original `--check-selection file_weather_gnu14_local_diagnostic` returned `SELECTED_NOT_QUALIFIED`. All original authenticated weather/member hashes matched.
- Local GNU Fortran Debian 14.2.0-19 restored from exact Debian package files. Prior A7/A8 local witness used this version. Same original `tests/fmig431/run_crop_file_weather_production.sh`, flags, driver, native case matrix, comparator and thresholds; only compiler/linker search paths and output capture external to runner. Actual compiler O0/O2 + OpenMP smoke passed. Compiler custody restored freshly and smoke passed again.
- Original runner terminal exit **0**, actual 417 s wall time (not a benchmark); all 12 individual native neutral/dry/hydraulic × continuous/restart × O0/O2 tests PASS, all six same-optimization continuous/restart comparisons and all three original cross-optimization comparisons reached and PASS. Independent raw readback verified all nine pairings and all four terminal original markers.

| Native stdout per mode (all four copies equal) | Lines | SHA-256 |
|---|---:|---|
| Neutral | 162 | `10c448afc26895f6b0ea82615307ceed87407a7d45a9e1bfe4789e84c2564c77` |
| Dry | 163 | `d8f9ce25d52ab5fbb75b6df46b9e0bacd0f68ec4144f8c786b30778a7d71f636` |
| Hydraulic | 163 | `5f7d2c0754f66b7a25dd35e352b3ebd80e667f2887d2fb6c04baef113024c79e` |

**All 12 local stdout SHA-256 values additionally equal their corresponding hosted GNU15.2 O0 stdout** in [diagnostic run 51916346171](https://github.com/abhedwig-cell/SWAP5/actions/runs/51916346171/job/160513023034). Hosted GNU15.2 O2 differed in 42 rooted/day-end crop and temperature records; original hosted strict gate still exits 1. This is a strong bounded toolchain contrast across different hosts, not a proof of compiler-only causation. The exact same-compiler canonical baseline was separately selected and is being evaluated, without changing either candidate or canonical code.

Original native log SHA-256 `608589d4caa9f7cc2b521e6a2da0c1bdf2db4db9ba4a816cf2024fa9b6c51081` (28212 bytes), raw output/diagnostic SHA-256 and exact pass markers in adjacent JSON. The paired output archive and compiler restore package are retained in private Library custody, byte hashes recorded; no input archive or project source is redistributed. No tolerances changed, no official DATAQUAL12 owner preflight waiver, no broad physics/admission claim.
