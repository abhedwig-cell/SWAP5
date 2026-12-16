# CURRENT wet mixed-chart numerical retry

This opt-in frozen-copy generator does not alter canonical providers or physics.
`patch_shared(path)` adds default-false `operational_current_wet_mixed_retry`.
`patch_boundary(path)` sets that flag on the existing local CURRENT request clone.
A complete dependent rebuild is required after the request type changes.

The observed V4 Wet failure at 1404000 s has finite liquid canopy .2865088199772 mm.
Its first CLEAR pure-T search reaches Tw=-3.9722203929587411e-7 C and the final
line crosses to +1.1877692845286774e-7 C. Wet residual jumps +20.5636829202 to
-21.5658020839 W; ground residual changes only 2.99e-5 W and remains at negative
Tg. Existing mixed enumeration instead starts from ORIGINAL dry/node air1.76404 C,
q3.17594g/kg, ground+.17349 C, losing CURRENT dry.54044/node1.08454/Tg-.001638.
This motivates numerical continuation at CURRENT coordinates, not phase acceptance.

Only a failed20-line CLEAR physical-T wet search with represented canopy material
and an exact Tw sign crossing is eligible. Two SAME-current FULL point evaluations
must retain positive condensed canopy inventories, admissible native phase ledgers,
and opposite wet-energy residual signs. They are observations, never admitted.
The one child per eligible failed leaf copies the current immutable request/providers/physical bases,
selects wet mode2 and encodes native h(0,chi=.5)/cp for coordinate1 only. Coordinates
2:5 remain exactly CURRENT, including ground's selected chart. Existing FULL native
phase, sign, root, air, node-water and energy certificates remain mandatory.
No child success means the original failure/fallback route continues.

Both CURRENT wet and ground retry flags are disabled in child requests. Apply
root's ground-mixed generator first, this wet generator next (which resolves its
OPTIONAL_DISABLE_WET_RETRY markers), then exact-point metadata, then geometry memo.
Neither helper can recurse into the other. Default OFF ordinary paths stay literal.

Component qualification does not imply actual Wet trajectory or population GO.

The positive component uses the observed Wet finite stock and dry/node coordinates,
with explicitly manufactured fixed transfer and thermal forcing, including an
ordinary ground coordinate of +1 C rather than the historical negative ground
coordinate. It isolates the wet chart; it is not an exact replay of the field
request. A missing root CDF in the first scaffold was corrected before the final
component run. No physical input was inferred from private restart data.
