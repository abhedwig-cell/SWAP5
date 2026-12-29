# Outer interval and transaction budgets

Status: selected application-driver policy qualified; production policy placement
and complete original application remain open. No new physical formulation.

The original first dry forcing window ends at canonical0.8664999999964493day.
Its source DTMAX is0.002day. An earlier coarse-window experiment omitted that
limit and accidentally selected the strict fixture criteria through its mode
name; retain it as preliminary numerical evidence, never original time-policy
qualification. The corrected driver starts with the actual0.0001414213562373095
request, then limits outer intervals to DTMAX and the source-window endpoint.
It does not reproduce the original iteration-count-dependent step scheduler.

The transaction policy bounds an individual accepted transaction's depth error.
The application additionally requires the entire outer interval's balance error
within1e-9cm. These scopes differ: the unallocated original-criteria execution
passes12outer intervals, then its435-interval window stops at stage13,
t0=0.022141421356237312day. O0/O2 produce the same1.696385061231414e-9cm outer
error even though the constituent transactions passed their individual gates.
The caller refuses before committing this candidate. This is not a qualified
full-window run, and does not by itself prove a defect in canonical's explicitly
per-transaction contract.

A mathematical allocation suffices without increasing a tolerance or retry:
an outer interval can commit at most16transactions, so assign1e-9/16cm to each.
The triangle inequality then bounds their aggregate error by1e-9cm. Merely
reducing the post-solve gate fails in the retained032control: the original rate
residual can still stop the nonlinear solve before meeting the depth budget.

For112cells and requested duration dt, use the existing fresh residual fields
with local rate criterion min(original,allocated_depth/(112*dt)) and total rate
criterion min(original,allocated_depth/dt). A child is no longer than dt, hence
the bound is conservative for its shorter duration. Keep the actual independent
matrix/macro inventories and the post-solve mass gate; this residual bound does
not replace either. No budget is enlarged. Original30iterations,4backtracks,
4retries,16committed substeps, dtmin and head/pond criteria remain in force.

The resulting selected dry window completes435outer intervals in O0/O2, with
maximum outer error7.983442398373612e-14cm and signed sum1.405605978290446e-13cm.
Native final bytes agree between optimizations and separate-process cold runs
from the initial native owner. The longest observed native route is2.7465seconds,
below20seconds. Evidence and unsuccessful predecessor recipes remain separate.

Scope limits matter: detailed rain, ET, Rutter, Boesten, actual substep roots and
Cauchy control execute, but ordinary drainage is still the explicit initial zero
sink. Original fixed crop/day evolution and later source windows are not driven
here. Integrate their existing owners and reconcile placement of this derived
numerical policy before claiming an original full day, historical period or
release envelope. All readiness and scientific-equivalence flags stay open.
