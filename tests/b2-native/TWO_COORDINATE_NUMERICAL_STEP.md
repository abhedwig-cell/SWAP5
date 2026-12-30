# Two-coordinate numerical proposal

Status: accepted bounded interface; implemented numerical helper, **not yet
integrated or qualified for an actual physical case**. Baseline:
ce92824743323b47bf5a2850d2dd54cacf5d138b. Initial O0/O2 algebra checks pass;
the persisted-postimage replay is the next recorded gate.
Owner: helper here; seasonal composition/physical probes remain with the native
seasonal owner. No native physical process or admitted default is changed.

The actual May17 witness has empty ground and a positive warm liquid canopy.
Late3150s trials move from Ts20.6259/Tw17.2764°C to Ts21.2233/Tw20.8945°C while
Rg/Rc move from +93433/+16757 to -455181/-56343J/m². At the latter point native
actual/potential root uptake is .99998345. This does not support attributing the
cycle to the Kalm root-pressure mechanism or altering its Aitken lower bound.

`trial_b2_two_coordinate_step(x,residual,jacobian,coordinate_scale,residual_scale,
lower,upper,trust_radius,out)` has no history, I/O, physical state or callbacks.
It solves the caller's general2x2 J*dx=-R, allowing nonsymmetric/indefiniteJ.
Scales are positive numerical coordinate/residual units; J is supplied in raw
residual/coordinate units. A common factor limits the scaled step and declared
coordinate bounds. No separate component clipping is performed. Output
`b2_two_coordinate_step_t` has available/status, candidate, delta,
predicted_residual, step_fraction and reciprocal_condition. It never declares
physical production or convergence. Nonfinite/malformed, singular, immobile or
unrepresentable numerical proposals are refused without publishing a candidate.
Wide numerical scratch solves the original raw matrix and checks exact rank
before row scaling can introduce an apparent nonzero determinant. Scales affect
trust/condition diagnostics, not the mathematical Newton step. An unrepresentable
reported common factor is refused. This is not a change to native calorics or
physical arithmetic.

The first caller scope is **warm bare ground plus a positive warm-liquid canopy**,
with x=[physical Ts, physical Tw]. Empty-ground qg is accumulated bookkeeping,
not an enthalpy coordinate. Finite PW31 stores use the owner's T/ice-fractionχ
coordinates; shared-surface dry/fog hc/4180 coordinates are another interface.
This helper interprets none of those. Cold/mixed/absent/inactive coordinates
remain on the original numerical route. The caller must invalidate/reinitialize
its model on any coordinate, mass/availability, phase or dry-dew/air topology
change. No stale Jacobian crosses those boundaries.

For native FD probes and each merit/backtracking sequence, hold the auxiliary
background fixed: hydraulic H/theta guess, conductivity/contact guess, actual
root donor temperatures, lagged wet-potential/dry-condensate phase streams,
soil-vapor guess and node donor guess. Physical initial water/T0/material/phase
inventories and forcing remain the original immutable interval base. Every probe
uses the same existing native water, heat, canopy, phase and atmosphere owners.
No physical law is copied into this helper. Current native surface receipts
must be re-materialized before residual assembly as in the original owner.

FD spacing is **not** a hardcoded1e-4K. The caller must measure native response
stability at two perturbation scales: the inner1e-5W/m² surface tolerance times
the interval duration can exceed the requested residual difference. Probe-domain
or active-class changes invalidate that derivative. Old successive outer pairs
are neither guaranteed independent directions nor fixed-background derivatives.

The predicted residual is a linear-model diagnostic only. The caller performs
actual full-native merit/backtracking and preserves all existing interface,
phase/supply, outer160 and independent whole-water/material-energy gates. A
fresh raw-candidate root sink certificate at the actual current potential and
current heat donorT remains mandatory; neither step damping nor a small change
between iterates can substitute for endpoint consistency. Rejected proposals
change no accepted state. Native reference and numerical opt-in controls remain
available; broader performance or actual-May resolution requires separate proof.
