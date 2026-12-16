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
