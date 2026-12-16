# Rejected stale pre-pool demand: native supply recovery

Actual Catgrass catalunya_3514_2100, immutable135 image8c1, March9 20:39:36.5625:
native ground-pool status3 SUPPLY at outer3/dt7.03125s. Initial ground L/I=0;
current throughfall liquid1.241403484499968e-6mm, actual generic ice
1.5745580285924894e-11mm, lagged native water exfiltration2.2774471492163005e-8mm.
Their sum1.26419370157e-6mm is less than the stale ground-vapor demand
1.2768140764286929e-6mm by1.262037485e-8mm. The native refusal is correct.
Canopy is full.9694124179532675mm, wet temperature reaches its native0C phase
coordinate and actual ice overflow is nonzero. IEEE underflow/denormal flags
reported at program termination do not identify the cause of this supply error.

The existing recovery covered a POST-surface current-receipt bound failure.
This separate PRE-surface native available-pool refusal returned immediately,
before the surface could recompute demand for the new supply. Under the existing
numerical recover_ground_supply opt-in/default, reject the complete failed
iterate and reseed ONLY its stale numerical ground-vapor guess to0. Retain the
original physical bases, canopy coordinate, actual liquid/ice inputs and all
accepted sources/fluxes/stocks. The next full native iteration reconstructs
phase heat for that unchanged coordinate and computes actual fluxes afresh.
No accepted evaporation is clipped; no physical material or heat capacity is
floored; no ice is discarded or converted outside its PW31/E13 owner.

Record ground_pre_supply_retries and total ground_supply_retries. At most8
pre-pool reseeds are permitted per trial; the existing160 outer cap remains.
If native supply remains invalid, retain the native refusal. Existing raw-root,
water/material and independent whole-enthalpy publication gates are unchanged.
The same recovery=false reference must retain its original refusal. Source-
consistent O0/O2 native positive/negative/repeated/base-immutability controls
and a NEW-image original-seed chronology crossing the actual March clock are
required separately. No foreign-image C1 or CSV state repair is allowed.

Focused numerical initial_ground_vapor_mm is explicit, finite/nonnegative and
defaults0; it is not a physical store, CLI option or restart state. The bounded
full-native control seeds2mm against a1mm warm pond, requires the native SUPPLY
refusal with recovery=false, then compares recovery=true with the ordinary0
guess WORD EXACT for raw water, soil/surface temperatures and actual pond state.
This is a numerical predictor rejection control, not the actual Cat column.

Focused O0/O2 proof is persisted in pre_pool_recovery_proof.json. Both use the
same81 source byte images and produce identical scientific stdout. Recovered
and ordinary trials return identical native heads/theta, soil/surface T and
PW31 mass/T/caloric receipts; discarded repeats and malformed hints preserve
the original bases. Independent residuals are -1.45717e-16mm and
-8.00901e-9J/m2, with exactly one pre-pool retry. Eight ordinary controls at
each optimization level retain their original scientific words and status
against immutable4d source, excluding CPU-only metrics.

The separate actual Catgrass material packet retains1.57455802859e-11mm of
genuine incoming ice. Both variants correctly refuse stale demand (SUPPLY),
and also refuse its stale heat after demand reset (RANGE); only native heat
rematerialization at the unchanged phase coordinate yields a valid candidate.
Independent mass/enthalpy errors are1.27635e-22mm/-3.76586e-18J/m2. This is
not a52-node restart or a chronological crossing of the actual March refusal.
