# MOD38. Independent manufactured pressure pulse and actual binding limit test

Canonical baseline cd00a529353ceeb01e0e265d79c9fd1a33f41920 (merged #2154 and #2155). Follow-up to [MOD37](https://github.com/abhedwig-cell/SWAP5/tree/6a0b9d0395d9d2053b9a3b7df0c9215090559886/research/andelst-pond37), #2105, #1386 and #1458. No production source, admission guard, reference archive or canonical ref is modified.

## Source availability and current integration

Verified every original swap.swp listed in the archived distribution manifest against its SHA256 and length. Hupsel, Grassgrowth and the salinity template all have SWMACRO=0; only Andelst has SWMACRO=1. The prepared salinity 04dS variant also has SWMACRO=0. This establishes the limit of the repository's authentic case set, not the absence of other field data elsewhere. The admitted normalized public project is an explicit manufactured verification, not a second authentic site. Its unchanged two-interval example passed at both O0 and O2.

The modular runtime and selected WU05 qualification have now been integrated in #2154 and #2155. These decisions exclude free Andelst contact, full energy and untested routes. The MOD35 Andelst candidate's conservative storage policy and derivative extension have not been admitted by those merges.

## Independent pressure-only numerical experiment

Use the admitted general07 five-cell material and its own initial hydrostatic profile, with rapid drain level set to -20 cm (above the initial equilibrium at -50 cm), so drainage is effectively inactive. Subdivide each 20 cm layer into two 10 cm cells with half the static macro volume, exactly preserving total depth and domain geometry. Keep the two original domains and material coefficients. The new forcing consists of five contiguous 0.001 day intervals: no input, +1 cm/day bottom flux, no input, -1 cm/day bottom flux, no input. Opposite pulses add and remove 0.001 cm of water. No rain, surface forcing, root, irrigation or matrix drainage. This makes saturated pressure and matrix–macro exchange respond without Andelst-specific weather, pond input, or moving boundary level. All five intervals are specified before running. Both paths use the same public numerical profile (including 30 Newton iterations, 4 backtracks, 4 retries, 16 committed substeps, 1 cm temporal and 1e-9 cm outer mass budgets).

The five-cell route completes. The ten-cell 0.001-day route refuses on the fifth (zero-flux recovery) interval after completing four intervals. At O0 and O2, a private read-only runtime observer reports 11 solver rejections, zero temporal and zero mass rejections; both transcripts are byte-identical. Individual failures reach 30 iterations; the final two rejected half solves have width 4.78515625e-5 day. All failed whole intervals retain byte-exact initial native owners, including the cold retry. No completed endpoint is published. This is a separate failure from the MOD36 historical-ceiling temporal rejection.

Subdivide *all five* forcing intervals by factors 2 and 4, not just the failed interval. Preserve identical material, imposed rates and integrated forcing. Both refined grids complete through the final time of 0.005 day. The test changes explicit source interval boundaries, not solver tolerances or retry budgets. This is evidence of sensitivity to the numerical partition, not a general resolution of the nonlinear mechanism.

| Grid and interval | O0 and O2 accepted | Maximum independently checked water imbalance (cm) |
| --- | ---: | ---: |
| 5 cells, 0.001 day | 5 / 5 | 7.106e-15 |
| 10 cells, 0.001 day | 4 / 5 | 7.106e-15 (prefix) |
| 10 cells, 0.0005 day | 10 / 10 | 9.437e-15 |
| 10 cells, 0.00025 day | 20 / 20 | 9.437e-15 |

O0 and O2 match every accepted native initial/end state and stdout within each path (78 total accepted intervals, 2 coarse refuses), under the existing explicit separate-rounding compiler policy. Cold restarts match complete history, CSV and every continued native endpoint; the coarse refusal repeats exactly. The largest common-endpoint pressure difference between the two completed 10-cell resolutions is 0.000778175 cm, and their final pressure difference is 0.000000831 cm. Maximum groundwater and macro stock differences are 0.000768091 cm and 3.90278e-8 cm, respectively. All budgets remain unchanged.

A private differential uses the same canonical source/objects, a driver selecting conservative storage bounds and explicit experimental composition authority, and the exact MOD35 redistribution-independent derivative patch. On these pressure-only configurations every accepted initial/final native byte and stdout reproduces the unmodified public reference; the ten-cell coarse refusal persists. This tests that subset of MOD35 only, not its Andelst-specific pond forcing or outer adaptive host. No private output becomes a public restart capsule.

## Actual binding ceiling component

Compile the actual wall exchange and conservative storage-limit routines directly at O0 and O2. Independently integrate the wet and dry wall rate over the same physical cell by a midpoint quadrature of each affine interval. Compare the limiter to an independently computed one-domain inventory. The 15 input combinations (five cases × three upper limits) match exactly across optimization levels and satisfy the oracle to 1e-14 cm. In hydrostatic equilibrium the wall rate vanishes. For a nonhydrostatic donor level -5 cm, macropore level -8 cm, separately supplied global zero crossing -8 cm and 0.10 cm stock, the positive inflow rate is 0.0525 cm/day. For the deliberately exaggerated 4-day frozen-rate component step, geometric capacity permits 0.21 cm of receipt, raising the stock to 0.31 cm; the donor-potential cap permits 0.15 cm, ending at its 0.25 cm capacity. The historical zero-crossing cap permits zero at this stock, even for the short 0.001 day test. At a static equal donor and zero-crossing level the two cap formulations agree. A cap below existing stock does not instantaneously remove old stock.

These are scalar frozen-rate component tests, not a 4-day permitted runtime step or a coupled moving-cap tangent qualification. They establish that the donor-potential cap can bind for extrapolated potential rates, while an unrelated zero-crossing bound can block flow along the physical head gradient. They do not prove a global maximum principle for nonhydrostatic mixed-domain soil. Keep the conservative geometric bounds and report the other cap as an explicit research alternative, not a production feature.

## Decision and replay

The revised Andelst candidate has now been exercised on an independently constructed pressure-only application, but the unrefined 10-cell counterexample remains open. Do not mask it as a pass or tune a tolerance. Next work should instrument the first failed Newton solve at the exact 4th-interval checkpoint, compare the wall/constitutive tangent against same-candidate residual finite differences on both sides of near hydrostatic exchange, and qualify any correction on fixed 5/10-cell, refined, original example and Andelst cases. A second authentic source project still requires actual field inputs. No formal full migration or release claim.

Run the scripts from a separate checkout at the pinned canonical SHA with GNU Fortran 14.2 and Python 3; do not apply the research patch to canonical itself. Use a fresh external output directory.

    bash replay.sh /absolute/path/canonical-checkout /absolute/path/new-scratch

The published results verify actual native receipts, including both failed clock and stock rollback. The compact native subset retains input files, accepted histories, endpoint documents and cold/refusal samples. Full interval SHA lists are in results.json; the two raw solver transcripts and component oracle output are retained separately. The replay script assembles the individual commands used in the experiments; the complete one-command script was syntax-checked, not executed again from a fresh build.
