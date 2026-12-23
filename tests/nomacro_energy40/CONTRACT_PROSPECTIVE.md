# E40 prospective original-water/radiative-phase/full-energy contract

Fixed before any E40 compilation or model execution. Root remains ACTIVE.

New explicitly selected application model, not an original B1 numerical correction or historical Snow equivalence. Preserve old B1/default SRC/app/codec bodies. Reuse unchanged E08/E13/E31/E33/E39 objects with actual compiler/source/flags and interfaces.

Three manufactured days: 2002-05-10 through 2002-05-13 exclusive end. Retained Hupsel material/hydraulics, bare SWCROP0, SWMACRO0 SWTILL0 SWFROST0 SWSOLU0, SWETR1 SWCFBS0 SWMETDETAIL0 SWSNOW1 SWCALT2. Top heat1 bottom heat2 hydraulic bottom6. Never select SWTILL1/SWBOTB9.

Initial Snow5cm =50kg/m2 pure ice at -5C, explicit ice Cp2100J/kg/K, caloric domain[-50,50]C, daily liquid retention0.1. Air0C, no rain, actual external ETref0 on all three days. No hidden suppression of nonzero demand. Daily atmospheric phase-stage independent heat0 and vapor demand0. Preserve actual daily liquid drainage and original-water top donor enthalpy exactly once.

Shortwave raw daily weather14000kJ/m2 on all three days, explicitly bound by file SHA and calendar, converted to14000000J/m2/day. Original SWETR1/bare loader can mark internal Rad unavailable; do not use or relabel that sentinel. Extra daily longwave down25920000J/m2/day, albedo0.8, emissivity0.98, declared sigma5.67e-8, air contact432000J/m2/K/day. These are manufactured optical/atmospheric controls, no historical calibration or measurements. Air temperature from actual original Tav. Each original water interval integrates actual dt: daily S and LW times dt, duration86400dt, hair432000dt. Soil/phase contact0.01J/cm2/K/day times dt. Atmospheric exterior is (1-a)S+eLW-e sigma duration(Tphase+273.15)^4+hair(Tair-Tphase). Report every signed component separately; compute fresh from actual final phase temperature. Phase/soil contact cancels exactly once.

Bottom temperature table May10=5,11=10,12=5,13=10 C, actual original AFGEN endpoint hold. Fixed per-cell soil residual gate1e-9J/cm2, phase/mass gates1e-5J/m2 and1e-12kg/m2. Full day and origin soil+phase balance1e-9J/cm2 using true atmospheric exterior, incoming/outgoing water and prescribed lower heat. No posthoc balancing heat or relaxed gates.

Require positive phase receiver on every radiative interval, refuse empty/unsupported receiver before publication. No empty/bare receiver, nonzero sublimation, soil freezing, crop storage or universal original private workspace claim. No automatic broad campaign or old model period repetition.

New scalar solve stores prospective contact result locally and publishes pending cache only on produced success. Qualification must independently inspect all actual E08 cells, phase parents and caloric graph, original water joins, all atmospheric terms, daily and cumulative native origin ledgers; complete cold continuations and late post-soil compound refusal with accepted bytes preserved and clean retry exact. Additional bounded same-process pending refusal should preserve the last accepted interval/cache; do not infer universal rollback from worker retry.
