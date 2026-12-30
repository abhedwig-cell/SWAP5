# MOD40: preserve original Andelst history after the MOD39 wall repair

## Status / authority

Actual canonical cd00a529353ceeb01e0e265d79c9fd1a33f41920, unchanged.
Actual candidate PR #2156, source head 673ae50fd83ec4e0e4af5c0bea2a0c6a722a3f7a,
tree 3f3d4d9b6dad2a653b7d4d9b1467b061b405b373. This research branch changes
no production files, gates, public input envelope or tolerance. The original
registered 14 Andelst files match the exact permitted hashes. Public and
experimental composition are distinct, with distinct material identities.
The experimental operator uses exactly the MOD35 conditional derivative and
conservative redistribution driver patches, with a new MOD40 material
identity and the actual MOD39 candidate wall sources.

## Numerical evidence

Fresh GNU Fortran 14.2 O0/O2 291-source public builds, identical compiler
profile to MOD39. Public execution: 120 days O2, 10 days O0. Experimental
execution: 120 days O2, 10 days O0. These are bounded original historical
prefixes, not a 481-day completion. They start from original initial state.
The O2 public and research accepted intervals number 60,234 and 60,236
respectively. Both profiles' first ten daily native states are byte identical
within each route; independent cold O0 research replays from exact O2
predecessors on days 62, 63 and 104 also reproduce native bytes and logs.
Both existing public accepted-output and independent-output controls pass
under both optimization levels, as do the eight original public malformed
capsule refusals per profile (zero native calls), and actual day2->3
public restart. Public day103->104 restart reproduces the primary bytes.
The initial diagnostic capsule reconstruction was correctly refused due to
Python 3.12 compensated sum vs sequential host accumulation; repaired
research packaging reproduces the exact original cumulative arithmetic.
There is no production change to the guard or tolerance.

Public O2 max independent daily balance 5.957e-13 cm, cumulative 9.238e-12
cm; MOD40 5.888e-13 cm, cumulative 9.380e-12 cm. Maximum accepted child
component residual across both 5.213e-15 cm.
The experimental MOD40 vs published MOD35 maximum groundwater difference
is 7.106e-14 cm, maximum separate water-stock difference 2.843e-14 cm and
maximum component difference 4.303e-15 cm over the 120 days.
The public route vs old public recorded GWL differs at most 8.527e-14 cm.
This is preservation of the historical model trajectory, not validation
against measurements. Day104 MOD40 GWL -96.535129137742 cm matches MOD35
exactly; original 4.3.1 -158.93049416255005 cm. Original reference
time-step sensitivity was already characterized by MOD35, not resolved here.

Two independently archived original day300 seeds from MOD34 are replayed
through the privately patched driver on both O0/O2. Both reach day301, exact
native and stdout bytes across profiles; carried -25.953333252914597 cm,
registered -25.78345709745236 cm, respectively. Registered seed uses one
outer interval split with byte-exact rollback. Both independent water
balances below 3e-13 cm. These are not end-to-end day301 reproductions
from the new day120 trajectory. The isolated diagnostic uses the prior
public material ID for exact comparison, not for restart export.

## Recovery

Rebuild the candidate source head above with the registered original
Andelst input directory and GNU Fortran 14.2; use the standard public
launcher --macro-v5-water --build-only --kernel-opt O2. This source
checkout must retain the exact source hashes in build_O2.json.gz.
For the independently identified research route, copy this research
directory outside the source checkout (or keep it as read-only scripts
in the evidence checkout), then run from the exact candidate repository
root, using allocated external output directories:

    python /path/to/evidence/checkpoint40.py resume /path/to/bundleO2 /new/research-output /path/to/evidence/research_O2_checkpoint120.zip --day 481

The research capsule checks all 291 source hashes, host files, original
input hashes, compiler hash, distinct physical-operator ID, exact packet
and driver/patch hashes, native checksum and history bytes, every
daily ledger, inventory chain and cumulative residual. Retained prefix
is 120 days. A day9->10 recovery was tested with both compiler profiles:
O0 original checkpoint script, O2 strengthened script. A source
rebuild may be needed, but no earlier physical days need recomputation.

Public capsule public_O2_checkpoint120.zip is bound to the exact public
bundle/executable and host. It cannot be silently re-bound to a different
binary. Use the standard --restart flag only if the reproduced binding
matches. The same-build day103->104 replay passed. The day120 archive
contains the original accepted native and original cumulative history.

The two day104 capsules also permit targeted recovery. The O2 results
and separate checksum-bearing research capsule preserve only accepted
states; subsequent unverified exploratory execution is not claimed.

Prior MOD35 tables: commit ef81f45c1be15ee049bf5bf53888c2092899f583,
research/andelst-pond35/daily.csv and accepted.jsonl. MOD34 seed archive:
same commit research/andelst-pond34/MOD34_NATIVE.tar.xz, sha256
aa9787b1dcd124f463a7f60e369a3c7e0688df9a9c186e2c9cd93797c5300bab.
To repeat verify40.py, retrieve the two prior MOD35 files as
study/old-daily.csv and study/old-accepted.jsonl in the same external
execution workspace. All generated source/object identities and
existing release controls are in the compressed receipts. O0 raw
late-day state and log files are retained once because O2 bytes were
verified exactly equal.

## Remaining work

Complete remaining 361 historical days from the day120 recovery,
sample cross-profile days 232, 300/301, 365/366, 410, 438 and 481,
and reconcile the affected source admission authority. Existing F-CI
failed before native preservation due to its literal inventory guard
(see CI_BLOCKER.md). No canonical admission, field qualification, full
macro closure, solver tolerance changes, or equivalence claim.

Both sealed day120 capsules were actually restored on their original source
surface; the day121 native bytes match their uninterrupted predecessor run
exactly. The research recovery used a newly linked distinct executable.
See results.json day120_recovery and the two retained recovery logs.
