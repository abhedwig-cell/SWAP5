# Original implicit tabular hydraulics and monthly CDE output

This block composes the actual SWAP 4.3.1 tabular hydraulics with the original
implicit conductivity update and existing monthly water/CDE output owners.
It does not establish complete historical coverage or whole-model scientific
equivalence. The fixed named RC3 applications retain their existing status.

The qualified experimental surface is the two accepted historical table
projects, `SWMACRO=0`, `SWSOPHY=1`, `SWKIMPL=1`, `SWKMEAN=2`, `SWBOTB=6`,
`SWDRA=1`, with water or CDE and the original monthly output. Exactly one
`SWKIMPL` byte changes in each original deck. Table values, meteorology,
parameters, the 2002–2004 calendar and numerical tolerances are unchanged.
Other reachable table means and boundary/process compositions still require
their own eligibility and evidence; this block does not admit them generally.

## Numerical inconsistency and correction

The original `hconduc` branch is constant in the saturated and dry endpoint
regions. Its tabular `dhconduc` nevertheless returns `1e8` at saturation and
uses an interior slope at the dry endpoint. The original saturated inconsistency
is reproduced with actual original O0/O2 objects. The explicit patch
`NOMACRO-IMPLICIT-TABULAR-DERIVATIVE-01` changes those constant-region derivatives
to zero. The original conductivity, water-retention and interior derivative
bodies remain literal. This uses the explicitly corrected original TSPACK
policy admitted in M18; it does not substitute another interpolation method.

The original reverse-log initialization is used in the component checks.
Forty-six points per optimization cover both tables, interior points, knots and
constant regions. O0/O2 output is exact; the maximum relative finite-difference
error is `9.11793327749761083e-10` against the preregistered `2e-6` component
criterion. This criterion does not replace the water/CDE mass-balance limits.
The preliminary component observer with the wrong lookup coordinate is retained
as a prototype, separately from the corrected original-initialization observer.

## Native state and transactions

Monthly CDE uses the existing calendar, private `sampro0`/`rounderr` state and
actual incremental daily CDE flux receipt. The selected composition has codec
`S5TIC001`. A read-only witness binds the domain, each node's table count and
only the defined transformed input columns. The initialized inputs are captured
before any native read. The cache is never deserialized, and no physical input
is restored from a checkpoint. Undefined table tails are excluded.

Both Windows readers accept their own checkpoint and refuse nineteen corruptions
before a model day, including duplicated foreign flags/counts/values, nonfinite
values and a bitwise signed-zero change. Both original Ubuntu readers pass the
same controls. Real Windows CDE accept/discard API checks additionally exercise
discard without advancing the day, exact replay, exact publication and recovery
of the following day, using the unchanged existing transaction controller.

## Actual evidence and limits

Windows and Ubuntu each provide four complete 1096-day contexts and sixteen
exact cold windows, including year boundaries and the final days. Each platform's
O0/O2 scientific rows are exact. Complete `macro.bin` and `result.end` bytes and
the actual original monthly output agree across each own cold restart.

The independent raw-ledger reader uses Decimal80 and checks the unchanged
`1e-10` daily water/CDE limits and every cumulative CDE prefix. Windows maxima
are `5.261574e-11` cm daily water, `3.1239e-13` mg/cm² daily CDE and
`3.37574810685165517e-12` mg/cm² across every CDE prefix. No cumulative water
limit or general model-equivalence claim is introduced.

`HISTORICAL_TABULAR_IMPLICIT_STATE19_WINDOWS_RAW_V1.json` binds original Windows
compiler products, inputs, full/cold runs, native attacks and refused early
attempts. The two `FIRST_UBUNTU_*_ORIGINAL_V1` records bind the exact official
artifacts, original provider bytes and actual Git/source/controller snapshots.
Run 46407732744 and both original successful job logs are retained separately.
The transaction archive preserves its actual observer and original binary
producer independently. No earlier BUILD, source identity or model day is rebound.

A complete literal physical-source inverse accounts for all nine changed or new
physical files relative to genuine admitted M18
`443be49a250a0c80f7a2b38220267d2ac4429cf7`. Actual current production source
emission also reproduces every earlier full-water generated donor file and its
compiler/SDK dependencies exactly, with no compiler or repeated long period.
Old failed, censored and refused attempts retain their original roles.

Canonical admission requires the actual candidate's public checks, original CI,
negative controls and the genuine merge receipt. The migration remains
`PARTIAL`, whole scientific equivalence `NOT_QUALIFIED`, and global counts
`UNKNOWN`; original tillage and the other unresolved historical surfaces remain
open.
