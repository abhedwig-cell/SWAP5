# One native atmosphere Newton with phase callbacks

Apply the operational root patch, `phase_callback_patch.py`, then
`ground_callback_patch.py` to owned frozen copies. The last generator accepts
Shared, canopy-closure and ground-closure source paths. It leaves all original
source files and the scalar reference APIs unchanged.

`trial_operational_ground_one_newton` has the arguments of
`trial_operational_ground_closure`, followed by optional input-only
`previous_surface`. If supplied, the existing public numerical warmstart is
tried first, rebuilds every operator and falls back to original complete
enumeration on any failed hint. This is an explicit numerical search recipe;
its trajectory need not be word-identical to the ordinary-first recipe.
The caller must keep a separate result object; no input/output
alias is permitted. Without the argument the original route is unchanged.
Both phase contexts are immutable per call.
If the ordinary/optional previous-point search fails, a canopy of any native
phase over exactly empty ground may use the retained bounded scalar reference
as a search for a numerical seed. Its stocks, fluxes, forcing, carry and phase
receipts are never returned. The current callback graph is solved again from
that hint and must satisfy the same composed actual-phase certificate. This is
not a claim that scalar and callback ground handling agree for other classes;
nonempty or incoming-ice ground remains outside this recovery scope. Positive
canopy ice, including subnormal material, is retained by its native owner.
Each residual evaluates current native canopy allocation/PW31 first, then the
native ground map with actual throughfall, before moisture/enthalpy balances.
Temperature or native specific-enthalpy coordinates are decoded before all
physical laws; the latter are never screened as Celsius. Mixed ground phase
fraction is reconstructed before liquid-only drain using native ledger channels.

One produced Newton point receives one additional actual-phase point evaluation,
with no FD, search, or fallback. Existing native signs, saturation, node balances,
phase ledgers and strict gross-channel comparisons must pass. The original
surface, phase receipts, forcing and carry are returned unchanged; the fresh
point is only a certificate. A massless wet coordinate uses the existing gauge
while its true physical energy is checked. No mass, wetness or heat-capacity
floor is introduced. Context-absent paths retain the original arithmetic.

The component test uses the existing shared energy gate of `1e-5 W/m2`, hence
`1e-5*seconds J/m2`; the scalar reference additionally iterated to `1e-5 J/m2`.
Do not claim equal scalar residual accuracy or bit-identical solutions across
these two numerical algorithms. No Richards or soil-profile heat solver is
called by this component. Full1035 performance and conservation remain actual
operational integration gates, not conclusions of this test.

Exact empty ground may reuse a native-created immutable zero-stream pool
template. All thirteen forcing ports other than vapor donor temperature must
match its key bit for bit; any material, including subnormal material, uses the
original native routine. The current vapor donor must remain in the native
domain and is written to its recorded `source_t(2,1)`. Native E13 is evaluated
again on every returned template receipt. No nonempty canopy or ground uses
this shortcut. Field cost must be measured independently of the component
benchmark; within each optimization level the entire serialized native pool
receipt must match the reference bytes, including zero signs.
