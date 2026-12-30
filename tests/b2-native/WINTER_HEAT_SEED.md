# Caller-local phase heat initial guesses

`numerical%seed_heat_outer` defaults false. The seasonal compositor optionally
retains only the last PRODUCED outer heat temperature array inside one immutable
caller interval. Its local allocatable array starts unallocated at every entry,
including retries; Fortran2008 passes that as an absent optional numerical hint.
Only a produced heat trial can populate it. No temperature0, SF0, origin key,
inventory, water/gas receipt or native material is changed. The native heat
owner validates the hint, tries the same Newton residual and falls back to
the original physicalT0 start on any rejected seeded numerical solve.

Output-only counters expose attempted/accepted hints and total native Newton
iterations. Warm analytic E08 ignores numerical initial guesses. The array
never becomes physical state, a restart payload or a cross-interval cache.

`seasonal_probe 60 frozen-column cached-origin previous-surface previous-heat`
constructs the initial liquid/ice split with native SF57/PG62 at-2 C, then calls
actual Full Richards plus native cold PW31 canopy/ground stores, shared dew/fog
and PG62 phase heat. It independently rebuilds complete soil liquid/ice/gas
and both pool water/enthalpy stocks against actual exterior receipts, and
repeats the discarded trial exactly. The same executable with final
`reference-heat` holds the surface algorithm fixed and changes only the heat
initial guess. Both optimization levels and actual chronological/restart gates
are required before selecting a campaign numerical policy; a small iteration
count reduction alone is not a regional speed guarantee.

Both O0/O2 paired controls pass in identical executable bytes, with11 outer
iterations and10 accepted heat hints. Native Newton work falls21 to13;
maximum temperature difference is4.45e-16 C and every phase-inventory word is
unchanged. Independent water error is9.63e-13 mm and enthalpy error0.000433 J/m2.
The tiny4cell fixture does not show a wall-time gain; it cannot resolve heat
CPU reliably. Actual52cell chronological cost must be measured separately.
