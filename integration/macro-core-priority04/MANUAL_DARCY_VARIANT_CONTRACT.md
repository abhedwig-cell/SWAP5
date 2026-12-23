# Separately declared water-Darcy gradient variant

## Decision and authority

The original ABSORPTION conditional H<H_entry-1e-8 is explicit and commented
"Adapted for GEM: test for H_enpr". It is implemented behavior, not an accidental
typing/migration error. Its scientific rationale is not established by that
comment. It must remain available as the identified source-law control.

Report2780printed100, equations6.32/6.33, visually checked from the protected
manual, defines lateral Darcy flow from positive pressure-head difference and
matrix K(h). It explains that Darcy becomes dominant under wet conditions.
Equation6.34 takes max(sorption,Darcy). It supplies no discontinuous cutoff at
the retention-curve entry parameter. Current actual field states have stored
macropore water, positive head difference, finite positive K and theta<thetaS
on both sides of that cutoff. The later genuine own-initial K(h)prefix failure
therefore affects necessary core functionality, not a constructed history test.

For fixed actual contact, positive hmp and continuous constitutive fields, the
source cutoff has a finite jump whenever C*(hmp-H_entry)>Phi. A Jacobian change
cannot make that physical rate continuous. The observed Newton stagnation is
not itself a proof that no complete residual root exists anywhere.

The selected experimental water variant uses Darcy's positive gradient over
the same admitted stored-water/unsaturated-matrix contact cells. It removes
only this extra entry-head switch. It retains existing empirical SorpFac,
shape/geometry, max(sorption,Darcy), shared storage limiter and equal/opposite
matrix/macro transfer. No arbitrary transition width or new empirical
coefficient is introduced. This is a declared physical reformulation grounded
in the manual, not a claim that the original GEM author intended another code.

## Exact envelope

The source variant remains default. The manual-gradient variant is explicit
and incompatible with a nonzero entry-smoothing width. Its hydraulic K comes
from the qualified matrix-origin SWKIMPL0binding. The local Darcy derivative
includes the unchanged SorpFac moisture dependence; K and the storage projector
are held fixed for that derivative. This does not claim a complete Jacobian
of every active nonlocal stock constraint.

This changes neither the existing contact-cell mask nor the treatment of the
partially wet top macropore cell, independent perched containing cells or main
groundwater-containing cells. Those remain declared discretization choices
with separate evidence; this is not a claim of exact whole-wall integration
or universal saturation-topology continuity.

The model must still pass the fresh full coupled residual and independent
whole-water inventory before acceptance. Flux reduction, hidden stock repair,
graph occupation fractions, residual relaxation and iteration-budget increases
are excluded. A new failure remains a failure.

## Preselected qualification

1. Module verification against the explicit Darcy formula and finite-difference
   local slope at both sides of H_entry; original source cutoff as negative
   control, max selection and incompatible smoothing refusal. O0/O2exact.
2. Actual current own refusal origin at2.044with new509301identity. Old509201
   owner is imported under its own identity before explicit model transition.
   Same physical/history/revision/clock words must be retained on import.
3. Full coupled residual, common-transfer inventories, real refusal/rollback,
   smaller retry and own current-identity native restart as applicable.
4. Only after these controls, a new prefix from the original initial state.

No current-profile prefix is relabeled as this new physical variant, and no
success constitutes complete historical equivalence or canonical admission.
