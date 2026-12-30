# CURRENT observed vapor binding

This frozen-copy addition follows the warm-unponded provider. It does not change PW31, E13, native HeadCalc, surface stocks, constitutive parameters, or acceptance limits.

The optional immutable `observed_vapor_mm(:)` pair is exactly `[native REVA, native EPD]`. Only an actual-water context may receive it. Constructor/validator reject wrong shape, nonfinite values, negative REVA, missing actual lineage, and a stale pair (including signed-zero bit changes). Missing pair retains the original operator path.

The existing warm/no-old-or-incoming-ice exhausted-liquid helper first computes requested Es/Ep using its unchanged Boesten/native hydraulic demand. It records both requested amounts. If either differs from its explicit observed counterpart by more than existing `PE_MASS_LIMIT`, the candidate remains unavailable and the existing NEXT/HeadCalc corrector must replace the ports. Only independently matching ports are bound as the physical phase's Es/Ep. Actual qtop remains the sole soil-water source; REVA is never added to it. Native materialization, probe and FULL caloric evaluation run afresh on the actual amounts. No previous physical receipt is reused.

The existing cold exhausted-liquid branch additionally retains its exact-zero-condensed-endpoint predicate. Finite, mixed, incoming-ice and signed-condensation routes are unchanged. The optional pair is numerical-interface/ownership data, not a model parameter; all typed dependencies must rebuild. Request/context copies include the pair; proposal contexts explicitly omit it.

Required proof: exact Cat9c deficit 7.318364664277155e-19 mm; independent large Es/Ep/cancelling-error refusals; missing-pair default physical-word parity; invalid/stale pair refusals; fresh FULL/probe gross/heat agreement; nine pre-existing cold zero-end cases. Component proof is not field/population admission.
