# Current mixed-wet dry2/CLEAR to SAT composition

`wet_dry_saturated_retry_patch.patch_shared(owned_shared_copy)` runs after the
f884 mixed-wet/dry helper and the one-sided-FD generator. It changes no request
layout or public API. The existing mixed-wet feature is false by default; its
ordinary no-retry route stays unchanged.

The new private child is reached only after the current mixed-wet helper's
dry2/CLEAR solve has returned a native converged FULL supersaturation refusal
(DOMAIN/reason8). It requires positive iteration metadata, finite residuals
below the original `1e-5 W/m2` norm bound, dry2/CLEAR branches, native wet FULL
ledger admission, and exact current-chart decoding to the failed physical
temperatures. Invalid or missing metadata retains the original refusal.

The SAT child copies the current request and the failed child's raw coordinates.
It retains wet, dry, and ground coordinates 1:3. Only coordinate4 is converted
from CLEAR node temperature to the existing native condensate enthalpy chart.
Coordinate5 is seeded with native saturated humidity; SAT evaluate itself owns
its overwrite. Air condensate is a derived flux, not a prescribed guess. All
regime and current mixed retries are disabled in this one child, and it uses
FULL native evaluation. Only a produced result may replace the failed object.
The original FULL, sign, positive air-condensate, phase, root and outer gross
certificates remain required. A failed child publishes no physical result and
leaves the original dry1 refusal available to its ordinary caller/fallback.

The motivating Kalm8b field evidence is an initial-solve failure at
5597999.9999997905 seconds: converged mixed wet dry1/CLEAR fails dry sign7;
its dry2/CLEAR child fails supersaturation8. This component uses the real Kalm
canopy stock with manufactured fixed transfer, heat coupling and forcing.
Its positive native SAT root proves the bounded numerical graph composition;
it does not prove that the real Kalm chronology crosses its field barrier.

No RSL root selection, parameter, phase floor, physical tolerance, native-water
kernel, or maximum corrector count is changed. No field job is part of this
component proof.
