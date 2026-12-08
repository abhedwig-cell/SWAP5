# Accepted component output and recovery

Export an ephemeral read-only copy of the incumbent accepted water-flux trace
through the serialized column result, only after successful macro commit. It
contains existing physical rates and stocks; introduce no persistent state,
new model evaluation or change to any solve/acceptance expression. Nonmacro
results retain an unallocated trace and do no additional copying. Failed trials
never publish this accepted result. This additive interface touches invariants
1,2,3,7,9,13,22,23,26,29. Qualification includes exact execution inversion for
the unchanged nonmacro branch and actual affected macro hot/cold/rollback.

The public host integrates actual trace rates with actual durations, separately
for matrix and macro storage, internal exchange, surface/bottom, lateral/root
and macro external outflow. Match trace chronology and endpoint physical stocks
to the authoritative owner. Check each trace child and the daily sums, using
the already qualified independent1e-10cm child and1e-9cm daily limits. Do not
derive an exchange flux as a storage remainder. Covering-layer transfers must
be represented as internal transfers too, not silently counted twice.

Use the existing column-area units. Matrix volume is theta*dz*matrix_area.
Matrix net amount is dt*(-top+bottom+sum(subsurface-root-drain+macro_exchange)).
Macro net amount is dt*(sum(entry-face)-sum(bottom-face)-sum(exchange-domain)
-sum(external-outflow)). Keep the two signed internal transfers independently
from their actual rate arrays and verify cancellation, including covered entry.
These are output checks, not replacement nonlinear/coupled residual gates.

Atomically publish RESULT.json and an automatic latest-accepted.zip after each
complete independently balanced day. The capsule uses the same full native,
input/build identity and original-initial cumulative history contract as explicit
checkpoints. Failed or censored days preserve the last accepted capsule and
diagnostic files, never publish their private partial state as a completed day.
Cold output reproduces its accepted prefix before appending, so period CSV and
JSONL are complete. Native/job budgets and source/calendar/physics stay fixed.

Validate new external output paths before materializing input or invoking native
work. Reject overlapping input/output, nonfinite output and altered imported
owners. A crash may leave an explicitly incomplete .pending publication; never
treat it as an accepted capsule. Recovery uses the previous atomic publication.
