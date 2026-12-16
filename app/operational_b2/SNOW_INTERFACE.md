# Experimental original SWAP snow projection

`mod_operational_b2_snow` is a mass-only adapter, not a phase or melt model.
It uses the actual original `MOD_snow` globals and actual PW31/E13 result
types. Local PW31 owns temperature, fusion, sublimation and the candidate
energy ledger. Original `Snow(2)` must be skipped when this B2 owner is active;
its temperature-index melt law cannot run in parallel. OFF remains original.

The original source calls `Snow(2)` once at day start, before the water loop,
and immediately mutates `ssnow/slw`. `integral(3)` subsequently accumulates
`gsnow/snrai/melt/subl * dt` only. It does not update the snow stock. The new
adapter publishes stock and accepted rates together, once per accepted native
interval. It neither invokes integral nor advances weather/crop cursors.

Initialize once with `initialize_operational_snow(T,policy,status)`. Empty
stocks require `EMPTY_INITIAL_STOCK`. Nonempty original stocks require
`EXPLICIT_LEGACY_ALL_ICE_SNOW_ORIGIN` and an explicitly supplied temperature;
the original model has no snow enthalpy from which temperature can be inferred.
This policy declares all original nonliquid stock to be snow-origin ice.
It does not establish a qualified initial energy stock. Phase inconsistency
(liquid below zero or ice above zero) refuses.

`observe_operational_snow(snapshot,status)` is read-only. `snapshot%pool`
contains the canonical phase stock, temperature and snow-origin tracer.
`commit_operational_snow(snapshot,phase_result,flux,seconds,status,gross_snow_mm)` requires
a produced/admissible native phase result bound to the same old stock and
candidate, a balanced explicit interval mass ledger, and an unchanged native
stock/revision. NaN, wrong origin, wrong mass, external mutation and repeated
commit refuse before writes. Canonical refrozen rain remains non-snow ice.

The typed flux bundle uses mm water equivalent; vapor is signed (+out,
negative deposition). Sources are snow, rain and explicit material input;
sinks are drainage to soil, signed vapor and explicit material output. Native
`gsnow` receives the explicitly supplied **whole exterior** snowfall, while
the flux bundle's snow source is the **net pack** input after interception.
These are different control volumes: internal canopy throughfall must never
be counted as new exterior precipitation, nor may intercepted snowfall be
dropped from whole-system precipitation. The dispatcher supplies whole exterior
liquid rain separately. `subl` receives signed pack vapor in cm/day. B2
publishes whole exterior rain in `graidt` and total internal drainage in `nraidt`.
Therefore `snrai=0` and `melt=0`: original CSV otherwise adds pack rain again
to `RAIN`, and original HeadCalc adds melt again to the native top input.
The dispatcher must apply this projection during each trial, before HeadCalc.
Actual pack rain, fusion and drainage remain in the separate phase receipt;
legacy `cmelt` is not a B2 fusion diagnostic. `ssnow/slw` receive
total/liquid cm. Source/sink transfers from intercepted material require the
caller to account for those same transfers in its native total water ledger.
No hidden material source is supplied by this adapter.

This pool excludes native pond. If the caller's ground phase volume also
contains pond water, it must explicitly partition/export that water before
using this snow projection, and retain a common energy/material receipt.
Blindly copying the whole ground pool into both `ssnow` and `pond` is invalid.
The original scalar `ssnow` is only a total water projection, while the saved
canonical phase pool retains ice origin. No new soil freezing law or whole
SWAP caloric qualification is claimed.

`commit_operational_snow_material(snapshot,phase_result,flux,status)` is the
zero-time structural-transfer seam. It applies the same origin, revision,
phase and mass checks, additionally requiring zero exterior rain/snow,
vapor, exterior material export and caloric heat. All internally released
canopy material, including snow-origin ice, belongs in `flux%material_in`.
Internal liquid transfer to native Pond belongs in `flux%drain_to_soil`.
Only canonical stock, `ssnow/slw` and revision change; rates, integrals and
clock remain untouched. The caller must prevalidate and commit the matching
canopy loss and Pond gain as one material transaction. It must observe a fresh
snapshot after the last interval commit, rather than reuse that interval's S0.
No-release events should bypass this commit and retain the exact old stock.
O0/O2 tests verify material-source/snow-origin projection, rate preservation,
heat/exterior-source refusal and repeated-event refusal.

Affected invariants: 3 (explicit state/flux data), 7 (snapshot/commit),
13 (mass conservation), 21 (native stock/integral reuse), 23 (opt-in physical
owner), 26 (refusal diagnostics). Integration and field qualification remain
pending the actual local atmospheric/phase coupling.

`tests/snow_bridge_test.py` links the actual original 215 non-main objects
plus actual PW31/E13/phase-pool objects, and compiles only the new bridge and
driver at O0/O2. It tests real phase trials, rejected mass/NaN, single accepted
commit, complete fusion/drainage and non-snow refreeze. Synthetic interface
tests do not establish full 1035-day B2 performance or regional coverage.
