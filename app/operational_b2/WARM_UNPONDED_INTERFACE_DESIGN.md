# Warm unponded native interface

Owner contract for the bounded implementation. This addresses the observed common63ba
Catshrub and maize discontinuity at vanishing canopy throughfall. It does not
qualify a full trajectory or replace the cold/ponded phase owner.

## Ports and eligibility

Keep `soil_vapor_mm = Es` (native REVA request), add
`surface_liquid_vapor_mm = Ep` (native EPD), and retain `pool_vapor_mm = Ei`
(native ice sublimation/deposition). Their signed sum is the atmospheric ground
vapor flux. FULL native phase transfers determine liquid and ice vapor channels;
target ice fraction is not a vapor-origin classifier. Negative vapor has Es=0.
The separately allocated warm Ep is retained as its own gross channel, even
when Ep is subnormal beside Es and their real64 aggregate rounds to Es. It is
never reconstructed by subtracting two large aggregate fluxes. The native pool
copy exposes its already computed signed liquid/ice phase-transfer channels to
numerical probes; FULL native E13 remains the final channel authority.

The new composition applies to the combined canonical ground/Pond owner at a
strictly positive trial temperature, an unponded frozen native origin, and no
old or incoming ice/snow. All represented liquid input is retained, including
subnormals. No cutoff on throughfall, stock, or wet fraction selects this path.
Cold/mixed and genuinely ponded origins retain their phase route; their liquid
phase vapor is EPD, not REVA. A final zero endpoint must be demonstrated by the
native receipt, never imposed by clipping.

For positive atmospheric potential E, allocate the surface-funded contribution
first: Ep=min(E,W), where W is the existing native available surface-material
budget, excluding any requested soil source and accounting for fixed actual
withdrawal when actual ports are supplied. Evaluate the unchanged native Boesten
operator on max(0,E-Ep), with native actual downward wetting and the frozen
empirical state. Cap only this residual Es by the original native Darcy envelope.
Neither EPD nor ice vapor is capped by a soil evaporation envelope.

Thus W→0 implies Ep→0 and Es→the original soil response. If the surface pool
covers demand, Es=0. Real finite inputs are never reclassified as zero.

## Numerical proposal versus actual material

Add request `operational_actual_ground_ports`, false by default. Boundary sets
it to `actual_context AND operational_actual_ports_ready`; a NEXT fallback
explicitly uses false. The context constructor/validator accepts final optional
`actual_water_ports` and retains it in the immutable key.

Before a native water result exists, the callback may propose the soil liquid
draw required by Es and the remaining downward liquid flow. These are explicitly
unadmitted numerical ports, not a new soil inventory or an exterior source.
Boundary uses the produced forcing's exfiltration-infiltration+runoff as the
predictor qtop. Fresh actual HeadCalc qtop, runoff, and pond endpoint replace
those proposal ports for certification. REVA must never be added again to actual
qtop's upward liquid material source. Current bases, raw inputs, and all final
native water/phase/root checks remain authoritative.

## Heat identity and unchanged native owners

Let U=max(qtop,0), D=max(-qtop,0)+runoff. The canonical phase balance is

    M1-M0 = raw_material + U - D - (Es+Ep+Ei).

The unchanged PW31/materialize/E13 owner supplies the corresponding Q. Its
accounting identity is

    Q = U1-U0 + H_liquid_out + H_vapor_out - H_raw_in - H_soil_up_in.

This is a derivation/check, not another implemented caloric formula. For a warm
empty interface with no raw input, U=Es and D=0: native Q equals
Es*(h_vapor(Tskin)-h_liquid(Tsoil)). This is precisely the previous bare-ground
vapor-minus-soil-sensible term, now inside one canonical receipt. With real
throughflow the same native ledger also retains its donor sensible enthalpy.

Add receipt/probe `canonical_vapor_heat`, false by default and true for the new
canonical warm map. Shared and wrapper energy checks apply the legacy bare
vapor/sensible correction only when this flag is false. Otherwise the ground
row is (Rn-H-G)-Q/seconds. This avoids counting Es twice. Native pool states,
receipts, donor temperatures and all gross channels remain unchanged objects.

## Ownership and checks

`warm_unponded_interface_patch.py` owns only frozen provider and Shared hooks.
Apply `patch_pool` after native prepared/probe pool generation, `patch_callback`
after regional's ground/Pond callback generator, and `patch_shared` after the
Shared probe/ground/Pond/profile hooks and before the geometry memo. Regional owns native
BoundTop, Boundary, Dispatch, actual Pond ownership, and daily Es/Ep/Ei plumbing.
All typed dependents must be rebuilt. No field variant precedes component GO.

Required checks include exact-zero and subnormal throughfall continuity, real
rain, native soil-demand limitation, surface-only evaporation, actual ports
replacing proposed sources, genuine insufficient actual supply refusal, signed
cold deposition classification, unchanged legacy/noncombined controls, and
native FULL/probe agreement. FULL PW31/E13 and fresh raw water/root/heat gates
remain mandatory before any physical admission.


## Cold zero-endpoint extension (component-qualified only)

The same interface can operate at T<=0 only in the physical-temperature chart,
with exactly no old/incoming ice or snow and no native pond, when accessible
surface liquid after fixed actual withdrawal is no greater than potential vapor.
All that liquid is independently retained as Ep; remaining Es uses the unchanged
native Boesten/Darcy envelope. Predictor upward supply is a numerical request;
actual evaluation retains the actual qtop ports, without adding Es a second time.
Native PW31/E13 remains the owner of all phase/heat channels. The cold extension
requires its FULL condensed endpoint to be exactly zero; retained ice/liquid is
never discarded. For availability greater than potential, the original finite
freezing operator remains authoritative. Mixed charts and any old/incoming ice
remain outside this extension.

The controlled fixture uses the authentic observed Bratmaize stock amount
3.4694469519536142e-18 mm, constructed through the public native owner, with a
manufactured 0.01 mm potential (not a complete historical request). At T=-1e-7,
0,+1e-7 C and actual upward supply at requested Es plus -1/0/+1 ULP, all nine
FULL evaluations are available with native zero condensed endpoints, O0/O2.
The existing native exhaustion arithmetic is unchanged. This establishes only
those tested throughflow packets, not arbitrary actual-supply mismatch: any
positive retained endpoint refuses the cold extension. Six existing warm vectors
remain byteexact; the finite A>E control still freezes with the original owner.
