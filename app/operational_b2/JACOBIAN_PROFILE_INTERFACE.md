# Numerical Jacobian scheduling observations

The final `profile_callback_patch` optionally recognizes the chord, previous-J
and zero-work carry markers. It only increments process-local integer counters;
no Jacobian, branch, residual, state, tolerance or eligibility test changes.
Apply it last. The current running field executable is unaffected.

`OPERATIONAL_JACOBIAN_EVENTS` prints nine cumulative counts: eligible prior hint
accepted, rejected, invalid current regime key, raw-J reuse, pivot refresh,
merit refresh, produced hint publication, zero-work carry, and accepted numerical
base reuse. Missing hints filtered before the Newton loop are not rejected-key
events. Carry counts require the separate carry generator's success marker.

`OPERATIONAL_JACOBIAN_KEY_MISMATCH` prints cumulative unequal-index counts1–35
for rejected hints with a valid current numerical key. One rejection can count
several indices. Invalid current packets are counted separately.

| Indices | Meaning from the existing key owner |
|---|---|
|1–3|Dry branch, air branch, topology|
|4–8|Fixed-coordinate mask|
|9–12|Wet, ground, dry and air phase classes|
|13–15|Empty wet pool, bare ground, wet-fraction category|
|16–19|Signs of wet, dry, ground demand and air condensate|
|20–21|Positive canopy store and capacity hit|
|22–24|Positive potential/actual transpiration and actual below potential|
|25–29|Ground limitation, empty endpoint, liquid/ice throughfall, drain|
|30–33|Four physical temperature signs|
|34–35|Positive dew and canopy overflow|

The focused O0/O2 rerun exercises accepted/rejected hints, raw reuse, both
refresh paths, publication, base reuse and key-index mismatch. All captured
physical and summary bytes equal the immutable phase2 proof per optimisation.
The old fixture has no carry generator, so its zero-work count correctly stays0.
Exact hashes and raw evidence are in `JACOBIAN_PROFILE_PROOF.json`. This is not
a full-model speed result or population admission.
