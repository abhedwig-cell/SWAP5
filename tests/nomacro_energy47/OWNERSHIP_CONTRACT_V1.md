# Prospective actual-water thermal ownership

Status: design fixed before this owner is implemented or executed. This extends
the prospective two-day warm bare application contract; it does not qualify it.

The E45 physical component and E15/E08 numerical bodies remain literal. One
typed application owner receives an explicit immutable material/geometry context,
the last accepted thermal state, the actual accepted water packet and independent
atmospheric forcing. Its clock is a generic `[t0,t1]` clock. Legacy day and file
handling remain in the outer adapter. It imports no HeadCalc/global water arrays.

The context is shared per material layout. Dynamic state owns only temperature,
water, clock, step count, quad-precision initial/cumulative energy and water,
actual cumulative vapor export and the complete last accepted E45/E15/E08 result.
No snow/ice/pond temperature or inactive inventory is introduced.

A trial takes prior state with `intent(in)` and returns a separate candidate.
It checks exact material/layout/context and prior water/temperature/clock joins,
calls the unchanged physical component, then independently rebuilds stock change
and true exterior heat at the returned skin, surface water and origin prefixes.
All energy gates remain1e-9J/cm2 and water1e-12kg/m2. It creates a candidate only
after every gate passes. No residual compensation, clipped demand, fabricated
donor or looser budget is allowed. A failed trial publishes no partial candidate.

The legacy adapter commits the candidate only after its complete interval checks;
prospective scratch is worker state, distinct from the last accepted/pending
physical owner. Native storage binds actual model/source/compiler/forcing/context
and serializes the complete accepted state and last result. Within-day pending
native writes are refused before opening the public file. A genuine range refusal
after earlier accepted work must preserve complete published owner/cache bytes;
valid retry without restoring that owner must equal the direct path.

The small owner API must be testable with retained numerical products before the
necessary original-water composition. The adapter observes original accepted
QTOP, REVA, donors and lower-boundary data, never solver-internal arrays. Existing
B1 private-workspace overwrite proof stays separate from a universal rollback
claim. Whole-SWAP/historical equivalence and phase transitions remain unqualified.

Affected invariants:1,2,3,4,5,7,8,9,13,21,22,23,25,26,27,29,30.
Expected effect: explicit state/context separation and transactional publication;
requires targeted owner, actual-water, native and source-preservation proof.
SWTILL=1 with SWBOTB=9 remains excluded, including negative tests.

Numerical-policy amendment: OPTICAL_STOPPING_POLICY_AMENDMENT_V1.json governs
the subsequently observed cumulative optical stopping error. E45 gains one
optional stricter numerical target; its absent-option route and E15/E08/B1
physical equations stay unchanged. Current source proof permits only the exact
recorded E45 interface patch. Actual-water E47 selects1e-10J/m2, while all original
energy/water/optical acceptance limits and physical controls remain fixed.
