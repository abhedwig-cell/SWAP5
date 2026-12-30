# Accepted hour-tail timestep history

This is an opt-in numerical timestep recipe. It changes no timestep parameter,
physical equation, native hydraulic law, atmospheric residual or admission gate.
It can change the ON chronology through the proposed timestep, so field budgets
and actual full-case completion remain required. No runtime gain is inferred
from this component.

Compile `mod_operational_b2_hourtail_history.f90` before native TimeControl and
NativeDispatch. Apply `hourtail_history_patch.patch_dispatch(frozen_copy,
enabled=True)` and `patch_timecontrol(frozen_copy)` after the ordinary native
source generator. `enabled=False` is the generator default. The private module
has no dependency on Boundary, phase or solver modules. No public request/result
layout or native TimeControl signature changes. Only independent external
copies are accepted; Git targets and linked paths are refused.

Dispatch records the native proposal immediately before its unchanged genuine
hour cap. The first strict clip is retained for repeated exact same-start,
same-clipped-dt correctors. Any changed observation at that start blocks the
history. TimeControl(5) blocks the start before clearing `fldecdt`; even a later
DTMIN/re-cap that reproduces the original clip cannot rearm it. TimeControl(1)
resets all private history.

TimeControl(3) snapshots the actual accepted dt and native start-clock bits
before advancing time. After its entire original Numbit/DTMIN adaptation, and
before `get_dtevent`, the history is consumed once. Recovery requires exact
accepted dt/clip and start-clock matches, `swsolve==1`, and `numbit<MaxIt`.
Then `dt=min(dtmax,max(native_adapted_dt,old_native_proposal))`. Every original
following event/physical limit still executes, and Dispatch still applies its
original genuine-hour cap before the next physical trial. Hard shrink, other
accepted cuts, stale state, disabled mode and retries do not recover history.

The paired O0/O2 component compiles and links the actual generated TimeControl
and NativeDispatch against unchanged retained native objects. It executes native
TC3 and TC5, plus the literal generated Dispatch cap fragment. Tests cover OFF
state-byte parity, plateau recovery, normal growth, larger native adaptation,
hard shrink, actual other cuts, coincident TC5 re-clip, repeated same-S0 capture,
unarmed/armed changed observations, stale start, one-shot consumption, disabled
eligibility, post-recovery native day/event cap, and forcing-hour containment.
These are timestep-controller tests, not field or physical-kernel runs.

The motivating real Helsinki8b Day84 has 10592 accepted intervals, median
6.766241 seconds, with 10515/10591 adjacent intervals retaining exactly the same
dt. An hourly remainder of 5.75996004 seconds becomes the next hour's repeated
step; the next remainder is 0.0251059 seconds. This is recorded evidence of
hour-tail history feeding native plateaus, not a phase-event or rootlessness
claim. A real controlled Helsinki prefix and full native controls are separate
integration gates owned by the common-build controller.
