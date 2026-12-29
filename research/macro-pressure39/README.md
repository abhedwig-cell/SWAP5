# MOD39: numerical wall-potential repair candidate

Parent canonical cd00a529353ceeb01e0e265d79c9fd1a33f41920. MOD38 archived
independent fixtures and origin: 08c8eb90898a3a077f88a65aa4da788e0f9ee8ec,
branch codex/mod38-independent-macro-pressure. Source/test postimage locally
built at b212f7a534c1589404e2930f7682b28b904b6eb7; source hashes in receipts
identify the compiled files independently of commit metadata.

## Diagnosis and intervention

Exact same archived native origin at t=0.004 d, interval 5. The old
coupled residual is reconstructed independently in the passive observer
and its Jacobian compared to central FD at 1e-6 and 1e-8 cm. At the
first 0.001 d attempt the norm stalls at 1.5923723450939067e-12 cm/d
(node 9); the local 5^5 representable head stencil in the saturated
cells does not clear the 1e-12 gate (not a global impossibility proof).
O0/O2 observer output bytes agree. Old refusal restores the exact seed.

The wall potential calculation rounds away differences when forming
h+z before subtracting the macro level. The cell-local coordinate
formulation evaluates (Hmacro-z)-h, wall geometry and history contact
on the same origin. The rate/cap branch uses that same delta. No
numerical acceptance, solver or application policy changes.
The added 12 float-ULP manufactured full/partial wall cases across
three datum elevations have nonzero signed analytical rates; the old
kernel produces zero for all 12. Both O0/O2 pass all 87 component
cases (75 existing plus 12 new), with max quadrature error 1.11e-16
and FD error 1.01715e-11.

The first long attempt still stagnates at the same local residual
floor. Its final summed residual changes from -2.872e-12 to
-7.404e-13 cm/d; the unchanged adaptive algorithm accepts subdivisions.
Old interval 5 had 11 solver rejections and a terminal refusal.
Candidate: first three solve attempts reject, six subsequent solves
accept and the full interval commits. This demonstrates a beneficial
arithmetic intervention in this case, not a proof of universal
convergence or elimination of the precision floor. Both compiler
profiles produce identical private observer output, identical runtime
receipt and identical native final bytes against the exact old seed.

## Public postimage

Full clean 283-source builds, standard public application paths.
84 primary intervals completed (80 manufactured, 4 public control),
22 independent cold continuation intervals; history and resumed state
exact within each build. O0/O2 final native bytes identical at every
primary interval. Maximum independently computed balance 8.299e-15 cm;
maximum child component residual 4.363e-15 cm. No gate changed.

The corrected runs are NOT byte-identical to the old physics trajectory.
The longest same-endpoint head difference observed on these fixtures
is 7.9832e-4 cm (coarse grid10, interval 4). Control maximum stock
difference 1.8351e-8 cm, groundwater difference 1.4074e-4 cm.
These are reported, not automatically accepted as scientific equivalent.
Old public control hash reproduced through native executable with
identical prepared input. No historical 481-day Andelst run was completed
on this postimage. Canonical and existing admission receipts remain
unchanged. Next: affected preservation qualification and historical
Andelst trajectory, before considering canonical admission.

results.json contains independent receipt verification and baseline comparison;
public_receipts.json.gz contains source/object identities and accepted histories;
residual_*.txt.gz and runtime_*.txt are actual passive trace outputs.
wall_*.json.gz holds component cases and source hashes; wall_baseline.txt
is the old component run with the same cases. verify39.py, probe39.py
and observe39.inc are executable research diagnostics. Reuse the archived
MOD38 make_case.py, refine.py, diagnose.py and inputs. For observer,
use baseline or postimage public bundle and old interval-4 native seed;
specify observe or candidate mode respectively.
