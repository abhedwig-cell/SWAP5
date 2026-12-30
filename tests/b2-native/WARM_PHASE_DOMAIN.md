# Declared warm phase-temperature envelope

Implemented additive interface: shared request gains
`phase_temperature_bounds_c(2)=[-50,50]` Celsius. Finite declared bounds must
satisfy -50<=lower<0<upper<=58. Only prescribed ground/canopy phase-temperature
guards consume them. Their original defaults retain the exact old comparisons.
Explicit V5 seasonal composition binds these bounds from its existing pool phase
parameters only when extended_surface_phase_domain is enabled (false by default); V4 retains the old domain. Soil phase bounds remain an independent explicit input and must be
set coherently by the new case generator. Existing case files are never edited.

This changes a declared domain envelope, not flux laws, heat capacities, material
stocks or numerical admission tolerances. The old50C route remains a reference.
All actual saturation calls still enforce their native published domains. In
particular Murphy–Koop2005 Eq10 is valid for123<T<332K, a strict upper58.85C;
this bounded research extension stops at58C. No saturation extrapolation,
temperature/flux clipping, unrecorded reference repair or checkpoint guard bypass
is allowed. Declared packet bounds plus the explicit V5 mode enter the physical identity/CRC.

Primary source: [Murphy and Koop2005, Eq10/p1552](https://patarnott.com/atms360/pdf_atms360/class2017/VaporPressureIce_SupercooledH20_Murphy.pdf).
The actual same-image August negative is retained in SYMPHONICA
`docs/swap-wofost/b2-native-evidence/actual-kalm-bare-20260814-hot-domain`.
Its 160-outer residual at EXACT50C is not itself a certified root above50C.

Required focused checks: native50.1/57.9C positive; default50C refusal;58.1,
NaN and phase-sign inconsistency refusals; unchanged native default cases at
O0/O2. An actual-state-derived isolated component fixture must be labelled as
such; the fresh original chronological run with its new input identity remains
the final actual acceptance gate. No fullcampaign or physical-validation claim.

Focused native O0/O2 tests pass with identical printed words for prescribed bare-ground50.1/57.9C, default50C refusal,58.1/NaN/phase-sign refusals and the unchanged strict MK10 hot guard. Seven existing caloric default cases were additionally built from the same frozen closure with ONLY old5e430 versus current shared-surface source differing: stdout WORD_EXACT at BOTH O0 and O2. Commands/source hashes/native receipts are retained in `warm_domain_proof.json`. This component fixture does not establish a closed full52-node ground-energy root or chronological Kalm acceptance.
