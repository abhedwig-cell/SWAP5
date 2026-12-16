# Shared-surface local transfer preparation

Interface checkpoint: additive numerical request option
`prepare_transfer_geometry=.false.`. True prepares one caller-local opaque
geometry context per Newton physical branch and one per reduced-curve solve,
after ordinary validation. It is passed through actual evaluate/FD/line-search
calls. Optional context absence preserves the original reference route.

The provider caches only immutable geometric constants and pairs identical
quadrature nodes within each stability evaluation. Current temperatures,
humidities, beta, inverseL, resistances, wet fractions, physical states and
integral results are always recomputed. Every call checks the exact full native
parameter key. Constructor failure falls back to the original unprepared native
evaluation; a stale supplied handle itself refuses. No global, cross-outer or
cross-interval history, CLI, runtime parameter or accepted-state change is added.

Private evaluation receives an optional opaque handle. Unallocated caller-local
allocatable handles are absent optional actual arguments under Fortran2008;
defaultfalse allocates and prepares nothing. Conditional wet energy already uses
the actual rb/rf returned by evaluation. Reduced physical branches keep separate
local handles because their request owns the same fixed transfer parameters.

Required before GO: frozen same-source O0/O2 component/caloric default versus
opt-in physical result words, reference/default preservation against the prior
committed shared source, failed/discarded/repeated trials, and constructor failure
falling through the original numerical route. Full model performance and coupled
production integration remain later scope; the standalone provider19% CPU result
does not establish them.

## Bounded proof completed

Source checkpoint7d9e8607907 precedes all selected tests. Frozen native fixtures
caloric_surface_driver (seven caloric cases), transfer_phase_driver (ice,
Boesten, canopy/phase plateau, cold prescribed coordinates, frozen-transfer
Jacobian and invalid-seed controls) and clear_surface_driver (genuine boundary
and reduced-clear cases) pass at BOTH O0/O2. Each actual selected trial is
repeated with a deep request copy and prepare_transfer_geometry=true, comparing
182 public result fields recursively, including floating-point words, native
material caloric/ledger arrays, roots, Boesten memory, transfer, flags and solver
receipts. Prior39799 shared source, currentdefaultfalse and currenttrue physical
stdout is exact; only the two actual CPU timing values in the existing clear
comparison row are excluded, retaining probe counts and physical differences.

Explicit invalid wind makes native preparation refuse. Currenttrue falls through
to the same original unprepared refusal with every result field equal. A later
valid request remains produced and word-equal after that discarded failed trial.
No native objects or caller states are committed by the opt-in. The existing
clear driver is deliberately selected because it exercises the reduced solve;
its paired O0 test takes about60s (bounded120s timeout). This is an essential
component proof, not a population or full chronological experiment.

Commands, frozen source hashes, generated assertion/driver source hashes, actual
binary SHA and raw native stdout are recorded in transfer_local_proof.json and
registered b2-transfer-local-O0/O2 outputs. No runtime/app/parser binding, new CLI,
full application build or measured full-model speedup is included in this stage.
