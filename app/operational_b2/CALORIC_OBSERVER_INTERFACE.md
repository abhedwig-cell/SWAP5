# Frozen native material observer

`caloric_observer_patch.py` modifies only owned frozen copies of
`mod_phase_energy13`, `mod_b2_surface_phase_pool` and
`mod_b2_phase_trial_bounds`. Canonical modern sources and old interfaces stay
unchanged. The full original E13 evaluator creates an opaque observer only from
an admissible request. The handle retains immutable phase, cp, reference
enthalpy, reference temperature and domain. Every observation checks readiness,
index, known/finite temperature and domain. Old and prepared observations call
one private real128 formula with the original operation order.

Pool and heat-bound helpers use this handle only while their initialized
caloric request is untouched. They previously re-evaluated that same complete
zero ledger at every scalar enthalpy lookup. Variable inventory, material flow,
energy and phase-conversion ledgers still undergo the original final E13 and
PW31 checks. This observer is a material-property query, never trajectory
admission; a prepared handle cannot certify a later changed physical ledger.

O0/O2 tests compare complete native warm/cold/mixed wet receipts and positive
liquid/ice `1e-310` inventories, plus real128 enthalpy words. Within each build,
original and prepared streams must match exactly. Native compiler zero-sign
differences between O0/O2 are retained. The bounded callback benchmark is not an
operational full1035 speed claim; the field timing and conservation gates remain
required.
