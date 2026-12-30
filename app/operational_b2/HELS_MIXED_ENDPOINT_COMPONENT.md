# Captured Helsinki752 ground mixed-chart endpoint check

This component uses the real failed Helsinki752 ground forcing at clock
12869855.999999866 s, dt144.00000013411045 s. Original ground L/I, rain, snow,
throughfall, infiltration and exfiltration are exactly zero. Native deposition
is **9.0080151404544644e-15 mm**, donor12.733912151930012 C. The initial empty
ground temperature and all declared PW31 properties are copied from the typed
failure receipt. No checkpoint, crop body, guessed soil profile or atmospheric
request is imported. This is a fixed-ground-chart component, not a global
atmospheric root or field-completion claim.

Eight unchanged modules from the frozen752 native build are compiled at O0
and O2. Native coordinate decoding, materialization, PW31 and E13 reproduce
the captured half-ice heat word **-2.4240145241980035e-8 J/m2** and both actual
positive L/I endpoint words. Native liquid and ice chart endpoints give
-2.2737698396703634e-8 and -2.5742592087256434e-8 J/m2 respectively. The
native E13 affine mixed-phase heat span is only **3.0048936905528003e-9 J/m2**.
All deposition and native stocks remain present; even the ice endpoint's
2.2908229340224685e-30 mm liquid remainder is preserved.

For this fixed Tground=0 chart, the other CURRENT ground-row operands remain
fixed. The component reconstructs that *diagnostic row only* from the observed
R3 and Q, in real128: common=R3+Q/dt, then R3(chi)=common-Q(chi)/dt. It does not
implement another heat or phase law. Across the complete native chi0..1 heat
interval, R3 remains 1131.4125381524232..1131.4125381524441 W/m2. Thus this
specific mixed chart cannot close that row. The real64 R3 values at the actual
eta plus/minus1e-4 probes are identical, explaining the measured exactly-zero
Jacobian column. No mass, heat capacity, pivot or phase floor is used.

Reproduce with `hels_mixed_endpoint_run.py --base <frozen752build> --output
<new-unique-protected-proof> --build-root <new-reproducible-build-root>`.
The compact JSON pins the original output-only replay, native source bytes,
driver, recipe, raw receipt and O0/O2 physical stream. All FULL PW31/E13
transactions must be admissible. Unique proof is protected before running;
only reproducible build directories are registered for cleanup.

## Proposed numerical search seam — not implemented here

The smallest next experiment is one current-point inverse chart trial, with
a default-false flag. At a failed ground-mode2 zero column, first evaluate the
two native FULL phase endpoints on the same immutable request and point. Only
when both are valid, preserve all original stocks and gross input channels and
both ground-row residuals are positive outside the existing closure bound,
try a ground-mode1 pure-liquid chart seeded from the CURRENT native original
ground temperature (12.375251080575028 C here). Initially restrict
this to the captured domain: empty original ground, no raw/throughfall/soil
material input or withdrawal, and genuine negative vapor deposition.

Copy CURRENT contexts and raw x1/x2/x4/x5; change only the selected ground
chart and x3. Set the material-coordinate hint after valid packing, so an
unchanged mixed canopy coordinate is not reset. Disable this new retry and
both mixed-chart retry flags in the child to prevent cycles. The child is an
ordinary fresh native solve; every original residual, sign, root, PW31/E13,
gross-port and whole water/heat gate remains mandatory. On failure retain
the original failure and fallback. Existing pure-temperature attempts from
other initial points do not prove this CURRENT-point trial succeeds. No
implementation or field success is asserted by this component.
