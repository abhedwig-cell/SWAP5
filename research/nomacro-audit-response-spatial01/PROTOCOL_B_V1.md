# B: six authentic one-day initialization and route probes

Preregistered before compilation/execution. No production files or input bytes
are changed. Source is the research commit containing this protocol, with
production files inherited from canonical 03ed8c1158115a7d949c5b9ab1abb551bd438af3.
The immutable audit is 60527ce30ef106ba37dda708d5c56769e49ed6e7.

Hypotheses: B1, a source/route change since the audit changes initialization or
the first accepted day; B2, the initial inventory differences are quadrature of
the same continuous hydrostatic field; B3, a different interpreted material or
boundary explains the differences. None is assumed true. Grass uses its actual
SWBBCFILE/swap.bbc SWBOTB=1, not the unused GWLI=-75 card. Hupsel uses SWBOTB=6
and GWLI=-75. Original SoilWater(task=1) samples h=gwl-z at cell centers.

Run the exact six preserved dtmax=.01 grid1/2/4 input directories through the
current experimental HYBRID_NOMACRO_WATER production CLI, configured-dtmax-daily-v1,
O2 generated donor/kernel, with the original immutable provider unchanged.
Build each input once and execute only day1. No synthetic initial inventory,
renormalization, new forcing, changed option or relaxed tolerance is allowed.

Distinguishing outcomes: compare actual initial HYBRID_HYDRAULIC head values,
groundwater, initial stores and complete day1 journal with the original audit.
Exact decoded-number equality is a reproducibility diagnostic, not a new
scientific admission rule. Independently reconstruct rational cell centers and
h=gwl-z; require maximum head discrepancy <=1e-10 cm (report actual residual).
Then independently calculate the documented analytical constitutive initial
water quadrature if its actual hydraulic branch can be bound; otherwise report
that oracle unavailable, rather than substituting another constitutive model.
Material/boundary observations must be source-bound. Daily water/chemical guards
remain 1e-10. This is not a400-day reproduction or scientific equivalence proof.

Cost limit: six compile jobs and six single-day model executions, serial,
300seconds per CLI compile invocation, existing60seconds model cap unchanged.
No retries automatically promote failures. Capture commands, source/input,
compiler, return codes, elapsed time, logs and outputs, including censored or
negative results. Model outputs go to the protected unique evidence directory;
registered reproducible builds are released after their scientific raw outputs
and recovery information have been retained. No production fix is selected.

NAMED_RELEASE_READINESS: QUALIFIED_TECHNICAL_ONLY_FIXED_RC3.
NOMACRO_FUNCTIONAL_COMPLETENESS: PARTIAL_NOT_QUALIFIED; denominator UNKNOWN.
NOMACRO_SCIENTIFIC_EQUIVALENCE: NOT_QUALIFIED.
