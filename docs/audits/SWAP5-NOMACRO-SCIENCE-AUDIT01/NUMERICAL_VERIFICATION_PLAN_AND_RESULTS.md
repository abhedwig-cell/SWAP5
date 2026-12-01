# Numerical verification: executed results and limitations

Audit snapshot306589fea3353cde0fe61d04d018d3bf93cef759; fixed RC3 is separate.
All dates2026-12-01, Europe/Amsterdam. Protocols were committed before their
respective model experiments. This is auditor evidence, not development admission.

## Independent implementations and raw preservation

`independent_audit.py` uses60-digit Decimal to decode raw numeric records and
evaluate inventories. It imports no production verifier. `ria_execution.py`
compiles the complete real original/current RIA module using a new auditor
driver and separate Decimal derivative algebra. `richards_observer.py` adds
output only to an audit copy of real generated HeadCalc, proves its complete
literal inverse, and independently evaluates its discrete equations. The actual
production files and original build bundles remain untouched.

`RAW_AUDIT_OUTPUTS.zip` preserves every new raw source/input/log/model output,
including failed attempts; its complete per-member index binds all bytes.
Compiler products are reproducible and omitted from that scientific capsule;
their exact hashes, source, flags, original providers and commands are retained.
Existing scientific archives are retained at the pinned Git snapshot and are
referenced rather than replaced by regeneration claims.

## Daily water and chemical inventories

For inward-positive source slots0..6 and outward slots7..15, independently use
R_water=sum(S1)-sum(S0)-sum(q_in)+sum(q_out). The actual six stores include
matrix, pond, snow, interception and (inactive) macropore stores. For chemical
mass use R_solute=M1-M0-rain-irrigation-bottom+drain+decay+root. Original emission
contracts are donor_sources.py:52..76; source identity is in input_identities.
Neither reported balance error is used as the result of these calculations.
These are balances of observed ledger quantities, not independent measurements
of every physical donor or a proof of local PDE accuracy.

All18 archived RC3 project/optimization/platform cohorts (13,188 daily records)
pass the existing daily1e-10 cm and mg/cm2 limits in this independent arithmetic.
New clean builds outside Git also execute all three complete named periods:

| Fresh fixed RC3 | Days | Max water residual,cm | Signed water sum,cm | Max solute residual,mg/cm2 |
|---|---:|---:|---:|---:|
| grass | 1827 | 1.2864841e-13 | 2.0550975e-13 | 0 |
| hupsel | 1096 | 9.997655e-11 | -2.6692278e-10 | 2.1721403e-13 |
| saltfarm | 1461 | 2.957355e-12 | -2.9656618e-10 | 1.36223e-11 |

Signed residual is stock increase minus net inflow. Decimal values differ slightly
from binary-fsum reported residuals because the raw decimal serialization is
re-summed exactly. Hupsel is close to its daily guard. No new period-integrated
water tolerance is invented and no positive physical-accuracy conclusion follows
from small residuals. Fresh successive water-store origins have zero mismatch.
The15 complete refinement applications add6,000 primary days; two original-grid
startup refusals and two first derived-file formatting refusals remain negative
observations, not zero-error trajectories.

## Actual local Richards residual and rejected water trials

In each active matrix cell evaluate
F_i=dz_i*f_i*(theta1_i-theta0_i)/dt + sink_i-source_i+root_i
     -Kmean_i*hgrad_i+Kmean_(i+1)*hgrad_(i+1),
with the actual flux/head top and bottom substitutions. This uses actual selected
conductivities and gradients, not qv faces reconstructed by continuity. Original
HeadCalc vector_F is at B0 headcalc.f90:502..630; acceptance378..419 and rollback
425..440. Captured original F is a comparison witness, not the independent result.

Direct paired donor requests cover152 days; detailed snapshots cover days1..3
and150..152. These are internally successful solver trials, separately distinguished
from external day publication. The public refinement runs supply that latter
coverage. All observed printed data records are exactly unchanged by the observer.
These direct requests did not emit terminal native snapshots; their absence is
NOT_TESTED, not byte equality. Complete raw outputs and earlier failed harness
attempts are retained. The final actual results are:

| Configuration | Successful solver steps sampled | Local equations | Max dt*F,cm | Max independent F minus captured F,cm/d | Rejected water trials |
|---|---:|---:|---:|---:|---:|
| grass | 161 | 11443 | 2.8533588e-08 | 9.5029517e-16 | 2 |
| hupsel | 150 | 5100 | 2.527063e-14 | 2.2129997e-16 | 3 |
| saltfarm | 162 | 31590 | 2.4316585e-14 | 1.1663394e-15 | 0 |

All sampled original cell and total nonlinear limits pass. The Grass local
residual2.85e-8cm demonstrates why a1e-10cm whole-day balance is not a1e-10cm
local Richards bound. No criterion is weakened. Two Grass and three Hupsel real
rejections restore h,theta,pond,gwl exactly in captured original water state.
SaltFarm has no rejected water trial in this direct cohort: rollback NOT_TESTED
there. The prescribed-groundwater Grass active matrix can be truncated at NN;
its separately reconstructed saturated tail is not independently qualified by
these NN rows. Full histories, every boundary variant and all coupled hidden
state rollback are not covered. The reported local limits are solver algebra,
not an independent field-physics oracle or constitutive-error estimate.

## Restart and external acceptance

All18 archived actual terminal control/resume ZIP pairs have byte-identical
result.end and macro.bin. Compare same-day ZIPs, not candidate-full/original
files retained at a different cut day. The earlier unmatched-file comparisons
are explicitly retained and corrected as an audit-method issue. All18 daily
suffixes match in every field except the documented instance-local revision
counter. Fresh cold suffixes also match:1462/731/1352 records. Fresh runs did not
request both terminal native snapshots, so fresh native-terminal equality is
not claimed. Original accepted source/input/compiler bindings are never edited.

The independent transaction caller executes discard, replay, stale-token refusal,
interleaved independent instances, acceptance and subsequent discard for all three
fixed RC3 projects. Actual candidate native bytes and budgets replay exactly;
accepted disk origins remain unchanged. This tests the real external API; it
does not prove every subdaily process rollback or foreign-checkpoint portability.

## Prospective refinement and discontinuous regimes

PROSPECTIVE_PROTOCOL.md freezes the400day three-configuration design, DTMAX
0.04/0.02/0.01 and NCOMP1x/2x/4x at0.01d; physical options/forcing/layer thicknesses
remain fixed. Metrics cover every daily groundwater level, initial-stock-adjusted
storage, cumulative ET/drainage/bottom exchange and active solute stock/export.
All actual rain/irrigation jumps are retained in forcing_discontinuities.csv.
Crop/management events occur through the genuine crop files; their complete
event-state discretization is not certified merely by a daily jump inventory.

Predeclared screens require contraction ratio<=0.8 unless both differences are
<=1e-8cm, finest successive water-flux/storage differences<=0.1cm, GWL<=1cm, and
active solute relative differences<=1%. These are practical auditor resolution
screens, not calibrated field uncertainty or retrospective production limits.
No asymptotic convergence order is inferred from adaptive caps or these few grids.

| Configuration | Ladder | Outcome of all predeclared screens | Finest ET difference,cm | Finest GWL difference,cm |
|---|---|---|---:|---:|
| grass | time | FAIL_SOME_SCREENS | 0.030707243 | 2.33988e-07 |
| grass | space | FAIL_SOME_SCREENS | 0.48267634 | 8.1070843e-07 |
| hupsel | time | PASS_BOUNDED_SCREEN | 0.0041851505 | 0.11025701 |
| hupsel | space | FAIL_SOME_SCREENS | 0.044094514 | 0.61972919 |
| saltfarm | time | PASS_BOUNDED_SCREEN | 0.00022522314 | 0.052082151 |
| saltfarm | space | PASS_BOUNDED_SCREEN | 0.00063681302 | 0.045423683 |

Grass time GWL fails contraction at only2.34e-7cm, while its material water
metrics contract and satisfy the resolution screen. Treat that tiny diagnostic
separately. Grass space is materially unresolved: ET0.22066→0.48268cm and bottom
exchange0.21970→0.48256cm differences grow on refinement. Hupsel space has
noncontracting storage/ET/drainage despite differences below the practical water
screen; GWL difference is0.61973cm. These results preclude a general spatial
convergence claim, not a proof of divergence on arbitrarily fine grids or a
specific programming defect. Attribution to root/soil/event projection is open.

SaltFarm's original initial file contains195 cells and is legitimately refused
on390/780-cell grids. A separately preregistered piecewise-constant subdivision
of original H/TSOIL/CML yields the mapped ladder. Actual initial water/solute
differences remain below1e-10. Its first unwrapped output exceeded TTUTIL record
length and failed initialization; wrapped-v2 retains identical numeric tokens
and completes both400day periods. All mapped spatial screens pass, conditional
on that declared initial-field interpretation. No historical input is replaced.

## Independent RIA and historical reference checks

The new driver queries180 original/current constitutive contexts per optimization,
two actual soil layers, three temperatures and liquid/vapor selections. Each opt
has12 positive-head legacy vapor counterexamples. Current signed-pressure
correction removes vapor at saturated physical head, retaining actual head and
original liquid K. All nonpositive original function/retention/capacity rows
are preserved. Smooth-branch FD maximum relative discrepancy is1.091e-19;
separate60-digit liquid-product differentiation differs by at most7.94e-28.
Six air-entry-crossing stencils have relative discrepancy1 and are retained:
left/right derivatives at a kink differ; no classical central derivative PASS
is assigned there. One-sided outputs are in the raw component streams.

Independent original/RC3 printed comparisons reproduce the nonzero GWL, storage,
ET, drainage, growth and solute differences in original431_independent_comparison.
Printed agreement is neither unrounded state equality nor scientific truth.
The independently recomputed historical typed-Hupsel fine-DT counterfactual
still exceeds frozen water/oxygen/solute/potential-uptake bounds. That is a
different historical typed route, not a newly demonstrated RC3 hybrid defect.
Its primitive water and chemical inventories are recomputed from dz/theta and
dissolved/sorbed fields. Full physical energy, broad AGE dryout semantics and
all original-process reference oracles remain unqualified; see the reference matrix.

## Separate real original linear solver benchmark

MATRIX_SOLVER_PROTOCOL.md was persisted before execution. The literal original
TRIDAG is compiled under O0/O2; a separate60-digit dense partial-pivoting solve
uses the exact binary64 input values recovered from roundtrip decimal inputs.
Six layered systems per optimization use N34/113/195 and storage1/1e-10.
All12 solved cases have componentwise normalized backward error below1.51e-16.
The low-storage N113/N195 cases fail the predeclared1e-10 normalized forward
screen in both optimizations:5.16e-10 and4.21e-10. No bound is revised. Good
backward accuracy does not ensure the chosen forward bound in sensitive systems.
These are manufactured algebraic systems, not captured physical Jacobians; no
general physical failure is inferred. An invertible zero-first-pivot system and
an exactly singular system both return1000 in the isolated TRIDAG caller.
Original HeadCalc:217..224 has a separate alternative_solver fallback, which
this isolated benchmark does not exercise. Do not call the first isolated refusal
a demonstrated complete HeadCalc refusal. Exact fallback-domain behavior remains
NOT_TESTED. The initial link failure and earlier decimal-input oracle assessment
are retained; the final binary64-bound analysis is matrix-audit-v3/RESULT.json.
These later small matrix raw inputs/outputs are retained directly in Git beside
the main sealed model capsule, rather than rewriting that67MB immutable archive.
