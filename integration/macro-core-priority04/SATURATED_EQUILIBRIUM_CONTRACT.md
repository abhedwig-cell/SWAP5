# Continuous saturated Darcy head difference

The fixed residual refinement succeeds on original day94(183): O0/O2exact,
old local period error2.983e-11cm becomes-4.626e-14cm, <4seconds/route.
It is NOT a general solution yet: fresh original0start184fails all five
ordinary attempts under the same budgets. The extra strict target reveals
an original discontinuous residual that looser tolerances had accepted.

IO-only186/187 O0/O2 trace identifies matrix-saturated domain1,node73:
head~41.60000001cm, actual macro-matrix difference oscillates around-1e-8cm.
For |delta|<1e-8 source zeros exchange, but immediately outside it jumps to
~7.22e-10cm/day (resistance~.07216/day). Unchanged30iterations and4retries
cannot converge to1e-12 in the gap. This is not a double-precision head
resolution limit: iterate changes~5e-10 are many thousands of head ULPs.
Source SATFLOW and port explicitly set delh=0 for abs(delh)<1e-8; derivative
also suppresses this band. Actual inflow/outflow stock factors are1. No flux
reduction, minimum stock branch or sorption is responsible at this node.

Manual6.35 defines saturated Darcy proportional to the SIGNED head difference,
with infiltration for positive and exfiltration for negative difference. No
finite head-difference dead band is a physical parameter. Removing this
numerical zero band is therefore an explicit manual-law restoration, requiring
fresh physical identity509601, not an unchanged509501claim. Keep dry-contact
and negative-matrix-head physical gates, all resistances, wet fractions,
stock constraints, clocks, original variants, and budgets unchanged.

Minimal option continuous_head_difference defaultfalse on saturated requests.
When true retain signed delh down to zero. Match both main and perched local
tangents; near nonzero delh use the same selected physical branch without
the old1e-8 cutoff. At exact full-wet equilibrium choose the admissible
matrix-to-macro branch slope; in the uncapped full-contact verification both
one-sided slopes coincide. No Jacobian tailored to node73 or any day.

Predeclare scalar full-wet component heads around +/-1e-8and0, original
CdArcy identity from node73, and independent linear Darcy reference. Test
continuous signed rates, zero-equilibrium limit, left/right slopes; old-band
negative control remains zero inside and jumps outside. Then same original
initial context O0/O2 fixed strict numerical option under20seconds, and real
rollback/direct retry/native continuation. Keep the failed global and fresh
strict prefix as negative; no tolerance sweep or guard relaxation.
