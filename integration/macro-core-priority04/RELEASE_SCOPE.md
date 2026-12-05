# Optional hydraulic-potential macropore core

Status: qualified candidate; canonical admission pending. Physical source tree
9e246577a1246a7d97f18cefd06d4b7f48cea169. This boundary names the explicitly
selected hydraulic-potential-wall-v5 operator. Earlier named operators and their
positive/negative findings retain their original reference scopes.

## Physical and execution boundary

Use the existing Full Richards kernel, standard macropore storage/rates and
production application bootstrap. Select SWKIMPL0, standard SWMBF1/SWABS1,
the common-potential wall operator and the existing coupled policy with source-
reduction retry disabled. The stock-limiter policy and thresholds are retained.
The numerical policy and the physical operator remain separate configuration.

Reconstruct matrix potential in each cell by H_mt=h_c+z_c. Evaluate wet-wall
Darcy, the unsaturated contact contribution and dry seepage at common heights.
The two water ledgers receive the same limited exchange with opposite signs.
The existing clock formula is retained; the theoretical reference uses accepted
unsaturated endpoint contact. No extra physical reservoir is introduced.

Configure the explicit operator before binding a material identity or owner:

```fortran
call configure_fmr_macropore_core_operator(parameters%macropore,0,ok, &
  hydraulic_potential_wall=.true.)
call configure_fmr_macropore_core_iteration(policy,ok)
```

The application selects standard_macropore and supplies this policy. Certified
original-grid native use also selects certified_standard_macropore. An opaque
native owner and its immutable material/grid declaration stay bound together.
Standalone native4 preserves physical/process state; cumulative output history
is carried by the separately linked accepted receipts.

## Qualified observations

- Pure wall quadrature, equilibrium/contact limits and analytic tangent controls;
  actual frozen original rate/stock tangent; genuine rejected trial, exact
  rollback, direct smaller retry and own native continuation.
- Representative preferential infiltration, exchange, wet/dry recession and
  rapid drainage. Predeclared temporal and2/4/8cell integrated-stock checks.
- One independent documented rain/drainage/dry production application.
- Authentic original input from day0through its inclusive481day water/calendar
  period, O0/O2. All480daily native sets agree exactly. Independent original-
  initial water inventory stays below1e-9cm. Own cold checks cover1,65,66,67,
  the232harvest boundary and the final480/481window.
- Actual Windows/Ubuntu O0/O2 artifacts for the bounded core/independent
  applications and affected existing root/bootstrap/dispatch owner contracts.

The final lookback uses the actual accepted clock479.99800000000477days.
Its rounded nominal alternative is a different numerical partition; the
failed comparison and the earlier20second two-day O0censor remain preserved.
The O2owner caller uses-fno-inline after recorded compiler censors. Physical
kernel optimization, source/oracles and the20second model cap are unchanged.

## Deliberate limits

The selected application is water/calendar with fixed crop forcing, Rutter/
Boesten surface state, ordinary drainage and the original bottom response.
Literal thermal PDE/output, salt/solute transport, frost/snow, compensated
uptake and broad historical combinations have no new qualification here.
Active cross-domain top-input redistribution has no qualified v5tangent;
derivative availability is refused there. General field calibration, universal
convergence and full historical scientific equivalence are not claimed.

This evidence does not relabel changed-source nonmacro applications as their
closed predecessors. Existing admitted source/evidence authorities retain their
exact identities. Current global Status-A judgments remain separately owned.

## Durable evidence

ADMISSION_INPUTS.json pins the original application archives in immutable Git.
verify_macro_science_archive.py independently reads native bytes, complete
calendar/cumulative chains and inventory, with CRC-correct false-water,
identity, missing-observation, runtime and incomplete-period refusal controls.
The full scientific receipt is under integration/macro-complete01 at
4358898220ef6753088e1e295bb422d5df518844. The portable owner artifacts bind
run47470933361to1d204395138542a8cb1a8b7c441dc249ceecac8f; source/producer
inheritance requires an exact relevant dependency comparison.
