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
