# Active tillage with constant and analytical soil temperature — work unit 51

Status:32 Windows/Ubuntu O0/O2 full35-day compositions independently qualified; current source and canonical admission pending.

Parent admission is actual canonical commit
`7292fd16383dbcee11486167006eb3e21c723d92`, with its original receipt and raw
admission evidence retained in data commit
`216200b6e900e5a70afe9e8f66cc04635e1d3acb`.

The original SWAP 4.3.1 tillage routine excludes hysteresis, solute,
SWCROPSNM=1, macropores, measured conductivity and vertical discretization.
Those exclusions remain. Its reader accepts constant temperature (SWHEA=0)
and analytical temperature (SWHEA=1, SWCALT=1). This work extends the current
tillage reader to those original routes, retaining numerical heat SWCALT=2.
The saturated redistribution reference and strict water budget do not change.

Original constant temperature is 12 degrees C. The analytical law at signed
node depth z is TMEAN + TAMPLI * sin(pi/2 + 2*pi/365 * (daynr-TIMREF) +
z/DDAMP) * exp(z/DDAMP). Analytical inputs require all four original
parameters. The software fixtures transfer TAMPLI=10, TMEAN=15, TIMREF=90,
DDAMP=50 from the exact retained temperature25 input in commit
`b9eee0f17cf45791e5a772d3ac9a4a75bba00c42`; they have no field-calibration
claim. Original source identities, four accepted initialization runs and two
missing-parameter refusals are retained in
`b503bb8a72f5fb178d0d5d2650d39e3c741fbdc3`. They contain zero dynamic days.

First feedback selects one constant and one analytical O0 three-day trajectory,
each with an exact day-one to day-three cold recovery. Passing these prefixes
does not qualify temperature laws or later management events. Independent
temperature observations and native-state ownership must be checked before
the proposed 32 new 35-day contexts: four management seeds, two temperature
routes, Windows/Ubuntu and O0/O2. These changed compositions exercise rainfall
reconsolidation and later tillage events. No unchanged qualified full period is
selected. Preserve actual producer, BUILD, original outputs, failures and cold
bytes; never rewrite source/native identities or invoke frozen prior owners on
this changed HEAD.

Acceptance requires the original temperature law, density/hydraulic laws,
strict balance, exact own cold recovery and transactional isolation. Any derived
temperature cache needs reconstruction at the restored clock or explicit state
ownership. Numerical paired-bottom-9 remains an unqualified gap. Global
functional completeness remains PARTIAL_DENOMINATOR_UNKNOWN; scientific
equivalence remains NOT_QUALIFIED; named release readiness remains
QUALIFIED_TECHNICAL_ONLY_FIXED_RC3.

Windows qualification contains 560 primary days,132 exact own cold windows,
216 compiled native refusals,32 genuine startups,64 public endpoints and48
early refusals. The independent thermal observer checks the restored initial
field and every completed cold field. Original TimeControl uses a zero-based
initial day number; the initial observer failure is retained, and the same
streams were re-read after correcting that observer. No extra model day was
run for this correction. The original source reconstructs the selected derived
temperature field on initialization; no new native codec or physical equation
is introduced. Data `4da83146522c63bda501913177771d1bb2d39c09` retains every
actual Windows byte.

Ubuntu run47115090872 has both jobs successful on actual producer
`103c16199ec146d5e74c1947c8eec83770e5de63`. Its original ZIP/API/HTTP bytes
are retained in `c5fd3f88993baa5bb1ba61af29d70ce9a8726082`; independent readback
checks all source Git blobs, compiler/executables, laws, native checksums,
full cold fields, public rollback/replay/recovery and early refusals. Together
there are32 contexts,1120 primary days,264 exact cold windows,432 compiled
refusals,64 genuine startups,128 public endpoints and96 early refusals.

The first cross-platform report comparator rejected a diagnostic maximum:
Linux originally reported zero water-law error; Windows recomputation from
those same native bytes gives5.55e-17 to1.11e-16. Every other physical report
field and every temperature report field is exact. Both diagnostic values
remain recorded; every original per-node1e-10 water-law bound and every exact
native/transactional comparison remain enforced. The failed observer and full
difference audit are preserved; no model day was repeated. Original missing
TAMPLI failures report their fatal error in swap.err despite returncode0;
those are preserved input failures, with no positive initialization claim.

The first PR1844 F-CI run rejected exact equality of recomputed temperature
error maxima when reading Windows data on Linux. All immutable stream hashes,
counts, per-node1e-12 laws and exact cold/public fields remain enforced. Both
maxima are now retained, with a maximum observed difference3.552713678800501e-15.
Actual data-only reader source2eda4c473dfe3f7aa12c5802274c95b07cee6328 passes
on Windows and original Ubuntu run47125701691, with Git as the only permitted
subprocess. The first PR retains13 successful workflows and one failed owner
workflow; no model period or compiler was rerun for this correction. Original
APIs, all28 first-PR HTTP logs, actual failed source and both reader runs are
preserved in51ba597bfaecbe376c602cb89e7e19cfa037b7fa. New source gates and
canonical admission remain pending.

Canonical admission is now verified by TILLAGE51_MERGE_RECEIPT_V1.json at
immutable data6241dabb2ea1fa0bfb144ff6a8e0cd92920b11af. Earlier pending
notes are historical. The later explicit user decision excludes SWTILL=1 with
SWBOTB=9 from further migration work; its prior refusals retain their roles.
