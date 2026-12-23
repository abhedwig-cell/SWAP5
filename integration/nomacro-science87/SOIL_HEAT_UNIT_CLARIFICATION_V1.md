# SCIENCE87 soil heat: normative unit clarification

The original prospective contract's phrase `original81 heat500W/m2` is an
incorrect unit label written in this batch. The original text stays retained
at its original source identity. The literal81 factory and prospectively hashed
Fortran inputs were used throughout: `f%soil_heat=heats(step)` with
`heats=[500,-200,300]`, without a duration multiplier. These are **step-integrated
J/m² per soil cell**, not W/m². The pilot used500J/m² in each of two cells.

This interpretation was already used by every original independent energy
reader. `mod_surface_gas_energy63` assigns `sf%heat=f%soil_heat`;
`mod_profile_gas_soil_energy62` assigns `q%heat=f%heat`; the existing
`mod_phase_energy13` contract explicitly defines step-integrated SI quantities
per m² and adds `heat` directly to the net energy. Logged `CALORIC_HEAT` is
exactly[500,-200,300]J/m² per cell for the three intervals.

Shortwave[1,2,.5]W/m² and downward longwave310W/m² are separately multiplied by
the actual duration in seconds before entering their integrated energy fields.
They must not be confused with the already integrated soil heat field.

The qualified actual-source domain uses soil heat[500,-200,300]J/m² per cell.
The mistakenly labelled500W/m² soil-power condition is NOT_SELECTED and
NOT_QUALIFIED. No model input, physical equation, compiler product, interval,
energy/mass limit or numerical result changes because of this clarification.
It is a documentation correction, not a B1 heat-model repair or an additional
scientific-equivalence claim. The actual original producer remains
7c66ccd7c478dd05b52efdec02e3c267051b7370 and the corrected read-only source
69cb8290d14f19854e458eb278897e7e2add7948. Their original bytes and failure roles
remain retained. No model period is repeated for this correction.
