# Independent salt-boundary forcing contract (candidate)

**Recovery checkpoint, not admission.** Parent `7740662e80dbbd609c53206c3492851f9a2aabeb`, exact tree `6c61f14b7e9dbbac7db47872e4e00d3cc1cee76f`. This extends the independent SWBOTB2 candidate, not canonical or PR #2136. Historical scope HOLD unchanged.

## Boundary and invariants

Move the two pre-existing dissolved-concentration forcing carrier types, unit identifier and three pure validation functions (20 declaration lines and 51 validator lines exactly preserved) from serialized Reference backend into `mod_fmr_salt_boundary_forcing_contract.f90`. Only `iso_fortran_env` and `ieee_arithmetic` are imported. Backend retains the public compatibility names. Production application bootstrap imports the two relevant trial validators directly from the actual independent owner. This is concentration/authority validation; flux routing, mixing, transport and transaction state remain their existing owners. No unit, accepted/rejected condition, formula, numerical gate, restart word, or physics is changed.

The independent owner compiled and executed GNU14.2 O0/O2 without the backend: 29 exact named checks with expected truth values, including wrong source/units/revision, finite coverage, legitimate zero concentrations, nonfinite corruption refusal, matrix-exclusive layout, macropore per-domain array shapes, missing/mismatched arrays, independent copied inputs. Direct stdout SHA256 `a79dbdc124102320b63f21bebb70b5ac322142972b10dd5085ffa54e78d21abc`. NaN/Inf checks are made without process-level invalid trap, intentionally testing the existing finite validation semantics.

## Next focused native evidence

Run original PPA-WU05-E mixed-salt typed application and fresh-process restart tests on exact baseline/candidate O0/O2; compare expected native evidence and actual physical hashes. Verify public compatibility API against independent owner. Exercise active macro concentration boundary through the native runtime/profile seam and targeted process conservation controls where appropriate; do not broaden existing admission. No broad repeat of the completed seasonal lower-boundary project tests or hosted CI. Preserve actual negative refusals and old scope authority.
