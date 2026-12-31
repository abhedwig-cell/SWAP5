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

## 2026-12-31: follow-up discriminator, registered after selected profile replay

The full selected-profile D1 run [52932667593](https://github.com/abhedwig-cell/SWAP5/actions/runs/52932667593) returned 13/14 PASS at O0, O2 and fresh O0. All six controls pass. The sole refusal is wet C=.005 effective, at 40 native iterations, final candidate head error -1.892e-10 m and physical flux residual +5.225e-17 m/s, both within existing gates but native MF6 convergence false; committed ledger and state remain origin. From iteration 3 the head is already within 2e-10 m of the root but changes by about 1e-13 m per iteration. Native convergence is independently required. It is not permissible to combine one baseline-profile accepted case with thirteen accepted cases from the new profile and claim a common 14-case experiment.

The saturated, confined, constant-property one-active-cell GWF matrix is symmetric (the fixed CHD neighbor is prescribed and the API response changes only the scalar diagonal/source). Conjugate gradient is a legitimate linear-solver choice for that limited configuration. Register exactly one additional discriminator: `tight_rclose_no_relax_cg` changes only explicit IMS `LINEAR_ACCELERATION CG` relative to the selected profile, with the same rclose, outer and inner head tolerances, no underrelaxation, 40 coupling iterations, unchanged physical/native/component/transaction gates, unchanged independent oracle. The observed small native progress does not establish a general cause beyond this fixture; the new profile is not a proposed general MODFLOW default.

Run the entire D1 matrix, O0/O2 plus fresh O0, so no successful cases are silently replaced or mixed. If any case still refuses, stop refinement and retain the evidence for owner diagnosis rather than tuning further after the fact. Check D0/D2 only after a common-profile D1 PASS and the existing owner gate verification. The existing owner gate has already been verified successful on exact pinned baseline `cd00a529353ceeb01e0e265d79c9fd1a33f41920` ([run 52487647633](https://github.com/abhedwig-cell/SWAP5/actions/runs/52487647633)); unchanged production/owner-test sources justify not repeating this expensive gate. No production admission is claimed.

```bash
SCALE_E1P_PHASE=pilot SCALE_E1P_IMS_PROFILE=tight_rclose_no_relax_cg \
  SCALE_E1P_REPEAT_O0=1 SCALE_E1P_OUTPUT=/absolute/new/evidence/cg_pilot \
  bash tests/fgc/scale_e1p/run_scale_e1p.sh
```
