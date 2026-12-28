# Andelst pond inflow experiment, MOD35

This is an isolated successor to MOD34 for SWAP5 migration issues #1386, #1458 and #2105. The public route, accepted input envelope and canonical branch are unchanged. The two patches are applied to private build copies only.

## Why the original trial failed on 28 October 1998

In the two MOD34 replays, 56 and 117 failed evaluations all reached the hydraulic wall guard in mod_ppa_wu05a15_exchange_derivative.f90 at line 69. The common event was positive redistribution of pond inflow across domains. The unavailable derivative triggered HeadCalc at line 1978 before its linear solve. Subdividing the time interval could move the failure but did not remove the condition.

Two mechanisms need separate treatment.

1. The limiter first computes each inflow fraction, then redistributes rejected surface water, then limits outgoing rates. At fixed geometry and prescribed top input, the redistribution cannot alter the matrix exchange derivative when the full outflow is payable from accepted stock alone. Require a strictly positive margin above the minimum in every domain, including rapid drainage demand, and unit outflow fractions. The old refusal remains in place for insufficient stock, missing fractions and the historical limiter. The existing low-rank projection still represents changes to the inflow fractions.
2. With the derivative alone in a diagnostic copy, all 173 trials converged in the matrix and then failed the domain capacity check. The legacy redistribution uses room measured before the current receipts. In each case the overshoot was positive and no larger than the transferred amount within 1e-10 cm. The experimental driver selects the existing conservative limiter, which subtracts accepted inflows and accounts for outflows before assigning transfers. That limiter alone still fails at the derivative guard.

Both seeds then complete day 301. O0 and O2 give identical endpoint bytes and interval logs per seed. The two groundwater levels are -25.9533 and -25.7835 cm. The 4.3.1 daily reference is -46.0905 cm. Numerical completion alone is insufficient to establish physical equivalence.

The derivative checks perturb each of the 112 heads in five actual fully saturated trials, with two centered differences per head. The comparison fixes geometry, source input and other state variables. It covers the full matrix exchange Jacobian, per-domain exchange, accepted top amounts and domain stock increments, including the transfer rule. The largest absolute discrepancies were below 3.6e-11 per day for the matrix and 2.3e-12 cm/cm for stock increments. No general tangent for stock-limited receivers or dry-wall switching is claimed.

## Run locally

Use a clean checkout with the same production sources as 1e40ebcc9a82ce2364351cd2830078125df77afd. The study is based on the test-only successor #2150 via MOD34. Run from the repository root with GNU Fortran 14.2 and Python 3.12. Supply the build006 directory of an existing local public Andelst O2 water build, with its compiled objects still in place. The bundle and object hashes are checked. Use new output directories outside the checkout.

```sh
study=research/andelst-pond35
python "$study/test_301.py" "$bundle"
python "$study/run.py" "$bundle" "$work" --days 10
python "$study/check_identity.py" "$bundle" "$work" "$controls"
```

The regression test uses the sibling MOD34 archive in a temporary directory. It checks the unmodified legacy behavior under the new derivative, the conservative limiter alone and both changes together. The paired test uses old material identities only inside the temporary diagnostic to match its seeds. It exports no restart. For O0 use the corresponding O0 public build and pass --mode both.

The independent runner creates a new physical-operator declaration and a distinct material identity from the same registered source bytes. It starts at the original initial state. Each next process checks the native handoff, the component and total balances, and rollback bytes when narrowing an uncommitted interval. The 20-second process cap is retained. The runner permits at most 32 subdivisions per day and retains the original target time and transaction checks. The external interval floor is distinct from internal transaction retries. An interrupted or rejected day has no accepted record. The public checkpoint and experimental checkpoint are deliberately incompatible.

The file day301.json records the two diagnostic paths and the first ten independently identified days. The three differing native words on those days are the material and derived source identifiers. Outside those words and the final checksum, every body byte matches the isolated experiment. The rates, thresholds and reference files used by the public application have not been replaced.

## A chained water calculation over all 481 days

The O2 experiment reached 26 April 1999 from 1 January 1998 with the prescribed Andelst crop calendar and the original source histories. Each process started with the previous day's unmodified endpoint. The signed levels and stocks below refer to the unchanged daily 4.3.1 reference. These comparisons quantify reproduction of one historical run. They do not measure error against field observations.

| Quantity in cm | Public MAE | Trial MAE | Public RMSE | Trial RMSE |
| --- | ---: | ---: | ---: | ---: |
| Groundwater level | 2.60218 | 1.88994 | 6.87403 | 5.62809 |
| Matrix water | 0.0732872 | 0.0332511 | 0.12234 | 0.0686801 |
| Macropore water | 0.0534509 | 0.0337463 | 0.144366 | 0.077833 |
| Ponded water | 0.0235104 | 2.39801e-07 | 0.114161 | 2.406e-06 |

The trial was closer on 317 days, farther on 163 and equal on one day. Its maximum absolute groundwater difference remained 64.0702 cm on day 410. The trial combines surface inflow, bounded redistribution, the conditional derivative and subdivision of uncommitted intervals. The change in period statistics cannot be attributed to one of them in isolation.

The audit checks 241,377 accepted intervals and 5 subdivisions. The last committed state and the state retrieved after each refusal matched byte for byte. Maximum absolute daily water residual was 5.921e-13 cm. The largest absolute running sum was 3.717e-11 cm. The largest reported child residual was 5.724e-15 cm. Every SWAP5 daily process finished within 20 seconds. O0 replays from identical O2 predecessors gave the same native bytes and interval log on days 104, 232, 301, 366, 410, 438 and 481. This is a sample of one-day replays.

## Which differences depend on the reference time step?

Each sensitivity run starts from its own model's unchanged history through the previous day. The table shows signed groundwater levels in cm relative to the surface. The two right columns count 4.3.1 jumps larger than 30 cm within a day. The original maximum step and the SWAP5 outer interval are both nominally 0.002 day. The reduced values are 0.001 day. The solvers determine their internal steps separately.

| Day | Original | Original reduced | Trial | Trial reduced | Original jumps | Reduced jumps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 104 | -158.9305 | -100.3538 | -96.5351 | -96.5352 | 41 | 31 |
| 301 | -46.0905 | -26.1067 | -25.9536 | -25.9597 | 0 | 0 |
| 410 | -138.9815 | -76.1456 | -74.9113 | -74.9114 | 1 | 2 |
| 438 | -80.3242 | -80.0162 | -77.0458 | -77.0458 | 22 | 26 |

The final step on day 410 is 4.506 seconds. The reported original level falls by 63.04 cm during that step. Halving the proposed step ceiling changes the endpoint by 62.84 cm while the time-weighted daily level changes by only 0.049 cm. With a 0.0005 day ceiling the endpoint is -75.7296 cm, with 30 jumps above 30 cm. Proximity of two endpoints does not establish convergence of the internal trajectory. Day 438 also has large within-day excursions with a much smaller endpoint shift.

Day 300 has three pressure sign changes in the original and one in the trial. On day 301, independently locating the deepest zero-pressure crossing recovers both reported levels. The original crossing lies between nodes 40 and 41. The trial crossing lies between 26 and 27. The maximum absolute volumetric water content difference on that day is 0.000149838. The groundwater difference drops to 0.5858 cm on day 302. See profiles.json for the brackets, pressures and all sign changes.

The original day 301 endpoint moves by 19.9838 cm when shrinking its time step ceiling on that day alone. The absolute gap to the standard trial then falls to 0.1531 cm. Starting the reduction on day 300 instead and carrying through day 301 gives -26.1789 cm in the original and -25.9601 cm in the trial. The latter is a separate two-day experiment. All standard statistics above retain the unmodified original. The reference sensitivity makes a single endpoint a weak test of the exchange physics. It does not establish which trajectory is physically correct. A next test should compare synchronized pressure profiles and exchange increments through the wetting event, including the intervals where the saturated zone disconnects.

## Reproducing the period checks

The full-period diagnostic and the separately identified runner share the same hydraulic changes. The diagnostic uses the prior study's identifier to support byte comparisons against its saved states. Its checkpoints stay private and are incompatible in meaning with public restarts. The published accepted.jsonl holds hashes, signed groundwater levels, stocks, component amounts, total residuals and subdivision counts. It contains no importable state. Use run.py for new work. It assigns a separate identifier and rejects mismatched imports.

The comparison uses end-of-day values in cm for days 1 to 481. The difference is SWAP5 minus 4.3.1, so a positive value indicates a shallower water table. Each day has equal weight. The 95th percentile uses nearest rank. No days were removed or replaced. MOD34 supplies the paired original and public columns. To regenerate the tables directly from the receipts, run the following in a fresh checkout with both study directories present.

```sh
study=research/andelst-pond35
python "$study/compare.py" "$study/accepted.jsonl" "$output"
cmp "$output/daily.csv" "$study/daily.csv"
cmp "$output/summary.json" "$study/summary.json"
```

For a numerical replay, provide build006 paths as in the paired test above. The O0 build is optional. Its presence enables the O0 case replays and the O2 window tests. The diagnostic uses temporary storage. It checks all recorded daily values, identity links, balances and hashes. The profile check also needs the MOD34 daily34.txt file for the water view and NumPy.

```sh
python "$study/replay.py" "$bundle" --days 481 --cross "$bundle_O0" \
  --reference ../b34/O2fixedwater/obs_water/daily34.txt
```

The measured sequence used individual processes and a separate pass over native bytes, recorded interval logs and start and end inventories. The packaged replay was tested on the opening eight days and on selected restarts including days 104, 300, 301, 410 and 438. It has not been rerun as a second complete 481-day sequence. The independent identifier check covers the first ten days only.

The original reference sensitivity tests require the sibling b33 and b34 build and input directories described in MOD34, including the observed water reference. Start with a new sibling b35 for those trials. The observer rebuilds only the archived main program in a temporary working copy, with the original objects and inputs. It records steps before integral(3). The proposed step is limited before integral(2) on the specified day or two-day period only. The limits are 0.001 day and 0.0005 day. SWAP5 uses a shorter outer interval in a separate experiment. Its internal integration steps can be smaller. The two controls are different.

```sh
mkdir ../b35
for day in 0 104 301 410 438; do python "$study/events.py" O2 water "$day"; done
python "$study/events.py" O2 water 410 quarter
python "$study/events.py" O2 water 300 pair
python "$study/measure.py" ../b35/events.json --pair
cmp ../b35/events.json "$study/events.json"
```

Each original run must finish with its success marker, status 100 and 482 daily records including initialization. All prior daily records must match byte for byte. The passive observer must match the full MOD34 daily file. The time-weighted level is the sum of step-end levels times the accepted durations over one complete day. The count of jumps above 30 cm describes adjacent accepted values including the preceding daily endpoint. This descriptive threshold is unrelated to solver acceptance.
