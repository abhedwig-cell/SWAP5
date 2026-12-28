# Reproduction and limits

Run from the root of the MOD36 research checkout with GNU Fortran 14.2, Python 3.12 and NumPy. Use the MOD34 setup for the verified Andelst reference build, water inputs and unmodified daily trace in sibling b33 and b34 directories. The two public build006 directories must have their compiled objects. See the [previous experiment](../andelst-pond35/README.md) for identity and driver controls. Use new external working paths. Run Python with assertions enabled.

```sh
study=research/andelst-pond36
previous=research/andelst-pond35
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$scratch"
python "$study/reference.py" O2 water 0 base "$scratch"
python "$study/reference.py" O2 water 301 base "$scratch"
python "$study/reference.py" O2 water 301 quarter "$scratch"
python "$study/reference.py" O2 water 300 pair "$scratch"
python "$study/replay36.py" "$bundle_O2" "$bundle_O0" "$scratch" --bounds
python "$study/compare36.py" "$scratch" "$previous" "$results"
for n in 104 301 410 438; do
  python "$study/ceiling.py" "$scratch" "$n"
done
python "$study/ceiling_results.py" "$scratch" "$results/metrics.json" "$results/ceiling.json"
cmp "$study/hourly.csv" "$results/hourly.csv"
cmp "$study/metrics.json" "$results/metrics.json"
```

## Verification scope

The study ran with private, hash-verified MOD35 daily predecessors supplied via the optional `--seeds` directory. Without it, replay36.py regenerates the predecessors sequentially from day 1 and verifies the handoffs against the MOD35 ledger. The regeneration path was not repeated for this study. No public checkpoint is made from the experimental trajectories. The runtime budget remains 20 seconds per SWAP5 day. Runtime, executable location and compiler-specific formatted logs can depend on the machine. Audit and intervention receipts contain timings.

The original observer records 112 heads, 112 water contents, 112 signed net exchange rates, five domain stocks, top inflows, rapid discharge and lower boundary flux after SoilWater(3). The counterfactual rejoins the same observer. Both use the absolute 4.3.1 clock. At day 104 the final canopy observation precedes the final integral(3) update by 0.000005532 cm of canopy water. This is recorded separately. Matrix water, macropore water, pond, heads, water contents and groundwater level are checked against the final daily log. Original rates are reconciled with independently accumulated daily counters. Macropore stock changes are checked against net exchange, rapid discharge and total top input. The original passive daily file must reproduce the archived daily values.

SWAP5 has 112 matrix layers and five macropore domains. The diagnostic reads pressure and storage from each committed outer endpoint and fluxes from each accepted internal substep. The time axes need not coincide. The analysis linearly interpolates cumulative amounts to hourly boundaries, which allocates each accepted amount by time overlap. It checks that all volumes sum back to the native totals. Groundwater means use the native step-end level weighted by its interval length. Hourly endpoint levels and pressures are interpolated separately. Neither interpolation defines a new hydraulic state. Times with several pressure sign changes are a diagnostic of topology, not an independent groundwater observation.

In hourly.csv the hour ends at 1 through 24 in model time. Flow columns are hourly amounts in cm of water over column area. Exchange is positive towards the matrix. Top includes lateral input, not an additional amount to add to it. Rapid is positive out of the macropores. Bottom follows the model convention, positive into the column. Headers h21 through h76 select one-based nodes. Flow differences in metrics.json are second run minus first. Summing absolute differences over layers and hours counts compensating differences separately. It is not a water-budget residual.

## Main-domain controls

The passive calculation in shadow.py evaluates the alternative capacity on the unmodified MOD35 path. Match each accepted child to the same 112 exchange rates, step length and rapid discharge. Some repeated solver evaluations are indistinguishable by this key on days 300 and 301. For each child compute both extrema over all matching evaluations. The aggregate bounds coincide at the reported precision. The projected single-step reductions cannot be summed as a prediction of a new coupled trajectory.

The active SWAP5 comparison in limit36.py uses the main-domain volume profile and the accepted groundwater level supplied to the inner provider. The historical variant checks the 1e-7 cm excess threshold. The zero-deadband variant removes only that excess threshold and retains the source-rate threshold. Both preserve the MOD35 lower storage bound, accepted-day criteria and adaptive controls. Neither reproduces the entire 4.3.1 storage model. The printed refusals on three dry cases are required negative results. bounds.json records the O0 and O2 evidence independently, including pre/post rollback hashes. Shadow and active experiments were executed and replayed as separate processes. The combined command above uses the same component functions.

For the converse intervention in ceiling.py, the archived 4.3.1 main-domain cap switches back to total domain volume for the named day. All other parameters, the lower limit, time-step controls, the remaining domains and all previous days are preserved. Require the exact prior trajectory, 482 daily records including initialization and the original completion marker. The counterfactual is a causal test within this program and case only.
