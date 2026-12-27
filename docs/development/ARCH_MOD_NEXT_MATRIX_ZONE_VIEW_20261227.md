# Independent matrix saturated/perched zone view (candidate)

**Recovery checkpoint, not admission.** Parent `d1662146c30913a5d80854abdca4a162e45a5677`, tree `6a0762f692f121e79aa3f2359552acaf2916c8aa`; separate branch from qualified candidate, no change to canonical or #2136.

## Boundary and invariants

Move the two saturated/perched view types and the two public calculation procedures (including their internal helpers) from `mod_macropore_standard_rate_adapter.f90` into `mod_macropore_matrix_zone_view.f90`. The 21 declaration lines and 247 procedure-body lines are exactly preserved. The view owner imports only the existing `soil_water_physical_state_t` contract and `iso_fortran_env`; the water-state contract itself imports only intrinsic modules. It no longer needs the macropore rate bundle, geometry, storage, rapid drainage or sorptivity modules for independent use. The old rate adapter retains its public re-exports and uses the actual view owner. Its two native consumers (inner macropore provider and single-column runtime) import the view type directly. No calculation, threshold, physical state, solver implementation, trial or restart contract is changed.

GNU Fortran 14.2.0 standalone O0/O2 witnessed 51 assertions, 9 exact saturated view rows and 6 exact perched view rows (67 lines incl marker). Expected independent geometry covers empty/unallocated state, zero thickness, sentinel999, profile bottom and exact cell face, whole-profile and below-profile ordinary saturation, no separate perched level, inconsistent bottom saturation, isolated perched table, ordinary groundwater below perch, surface partial/pond and thin unsaturated gap with/without surface connection. Analytical gradients and independent centered finite differences agree within the fixed test oracle; raw printed bit patterns exact O0/O2, stdout SHA256 `9cde13c71c965e7f6914ba63dce90554b9371b62efa994db4e39c7b00e5a55c8`. No new threshold policy or field claim.

## Pending native corroboration

The existing source-bound A7 actual real Richards macro/salt lifecycle and A8 macro route/same-worker macro off/on/off/warm-cold restart evidence are the selected controls. Reuse verified exact unaffected objects, rebuild actual dependent modules, rerun these original native controls at both optimizer levels. Compare compatibility import against independent owner. Previous source-identical A7/A8 baseline evidence is retained; no broad old weather/seasonal/solute repetition, historical DATAQUAL12/15 admission remains separate and unchanged. No hosted CI or release.
