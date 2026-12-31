# Post-pilot stopping diagnosis, registered before alternative runs

Causal parent: corrected D1 baseline run [52931416306](https://github.com/abhedwig-cell/SWAP5/actions/runs/52931416306), commit `b122e44bdec42cb7c7dd2c6c80aeeb0e063783ba`. Results: ten of 14 cases pass at both O0/O2. All six controls pass; dry C=.005 both representations fail independent head guard, wet C=.020 both reach 40 iterations without native convergence. The latter preserve committed revision/time and ledger origin; the physical candidate residual is already about -2.36e-16 m/s but MF6 convergence is false for all 40 iterations. Dry C=.005 actual native model IN-OUT ~-1.05e-11 to -1.09e-11 m3/day meets the existing 4.32e-11 budget gate but head error exceeds 5e-10 m. These are separate stopping effects, not aggregation errors.

The linear confined cell has dq_GW/dH=C/(0.5*86400) per second; the smallest value is 1.1574074e-7 /s. Observed SWAP slopes in D1 are negative, so the local physical residual slope magnitude is at least the groundwater contribution over these tested brackets. Allocating half the 5e-10 m head guard to native equation residual gives (0.5 * 5e-10 * 0.005 / 0.5 d) * 1 m2 = **2.5e-12 m3/day**. This is a conservative internal solver target derived for this synthetic geometry, not an accepted bound for other models. The independent physical and native-budget gates are untouched. Native head errors and actual component residuals must still be measured. The baseline trace initially reduces head error by about a factor 0.1 per iteration, then some high-C cases stall at small increments and never reach native convergence. MF6/IMS defaults and damping are hypotheses, not established causes.

## Minimal discriminating cases and configurations

Only four previously failed D1 cases (dry C=.005 and wet C=.020, explicit and effective), O0/O2. Original baseline unchanged and not overwritten. Each diagnostic changes only production MF6 IMS configuration; the independent fresh WEL oracle uses the baseline IMS profile, so its root is unchanged. Fortran fixed-budget profile, geometry, material, time window, qbot predictor and corrector, transaction, 40-iteration ceiling, solver head tolerances, MF6 version and all acceptance rules remain frozen.

- `tight_rclose`: internal STRICT rclose 2.5e-12 m3/day, all other IMS controls identical.
- `tight_rclose_no_relax`: same rclose; additionally explicit `UNDER_RELAXATION NONE`, to discriminate the influence of relaxation on the linear confined MF6 solve. This is not a proposed global production default.

Report both individual outcomes, native convergence trace, independent physical residual/head error, native listing/binary API balance, and committed mass/revisions. Check achieved native residual against the derived target as a diagnostic; existing native gate remains exactly 4.32e-11. If both variants fail, retain refusals and review the underlying native solve without relaxing gates. If one passes all four cases, select the least changed passing variant for a separately identified 14-case D1 replay including all controls and fresh repeats. No full D0/D2 until that replay and required review. This diagnostic is not canonical admission, retuning of E1 fit, replacement of pilot 1/3, or part of the 24-case scientific matrix.

```bash
SCALE_E1P_PHASE=stopping-diagnostic SCALE_E1P_OUTPUT=/absolute/new/evidence/diagnostic \
  bash tests/fgc/scale_e1p/run_scale_e1p.sh
```
