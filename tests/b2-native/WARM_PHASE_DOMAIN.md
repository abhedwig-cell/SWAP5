# Declared warm phase-temperature envelope

Interface contract checkpoint before implementation: shared request gains
`phase_temperature_bounds_c(2)=[-50,50]` Celsius. Finite declared bounds must
satisfy -50<=lower<0<upper<=58. Only prescribed ground/canopy phase-temperature
guards consume them. Their original defaults retain the exact old comparisons.
Seasonal composition binds these bounds from its existing explicit pool phase
parameters; soil phase bounds remain an independent explicit input and must be
set coherently by the new case generator. Existing case files are never edited.

This changes a declared domain envelope, not flux laws, heat capacities, material
stocks or numerical admission tolerances. The old50C route remains a reference.
All actual saturation calls still enforce their native published domains. In
particular Murphy–Koop2005 Eq10 is valid for123<T<332K, a strict upper58.85C;
this bounded research extension stops at58C. No saturation extrapolation,
temperature/flux clipping, unrecorded reference repair or checkpoint guard bypass
is allowed. Declared packet bounds already enter the physical identity/CRC.

Primary source: [Murphy and Koop2005, Eq10/p1552](https://patarnott.com/atms360/pdf_atms360/class2017/VaporPressureIce_SupercooledH20_Murphy.pdf).
The actual same-image August negative is retained in SYMPHONICA
`docs/swap-wofost/b2-native-evidence/actual-kalm-bare-20260814-hot-domain`.
Its 160-outer residual at EXACT50C is not itself a certified root above50C.

Required focused checks: native50.1/57.9C positive; default50C refusal;58.1,
NaN and phase-sign inconsistency refusals; unchanged native default cases at
O0/O2. An actual-state-derived isolated component fixture must be labelled as
such; the fresh original chronological run with its new input identity remains
the final actual acceptance gate. No fullcampaign or physical-validation claim.
