# Indexed WOFOST source clock, prospective qualification

Actual .001day WOFOST trajectory accepted304 days, reached first biological
maturity246 and first calendar harvest273, then refused day305. Last requested
interval304.64199999999420→304.64200000000000 is only5.8e-12day. Repeated caller
addition accumulated more than the unchanged64ULP boundary snap bound. The
physical runtime correctly refused this unresolvable clock fragment (5 solver
calls,7 solver rejections, no temporal rejections); entire day304 retained.
The observed3.8648s failure is not a native time-budget failure.

Repair the application clock for WOFOST only: anchor each immutable source
window at its accepted start and generate tick times as anchor+integer_tick*dt.
Keep .001day, source boundaries, existing64ULP snap, native20s, all kernel
tolerances/retry/minstep and day-origin rollback unchanged. No finer .0005day
experiment was executed: the detailed trace identified a clock scheduler defect
before the announced diagnostic started. Do not mislabel that unrun proposal.
TSUM retains its literal repeated-addition caller sequence, whose complete
original481day actors remain independently identified; the new grid branch is
selected only by explicit classic mode1.

Before new full runs: normal coherent builds, actual old-state day305 independent
ordinary refusal and corrected .001day direct/retry/cold diagnostic on O0/O2,
fresh two-day/current malformed-input gates. Require new WOFOST full trajectories
from day0 on both platforms/O0/O2, actual late rollback/cold, full independent
literal B1.11 donor and source/native/mass audit. No old WOFOST prefix inherited
as new-clock full physics. If a genuine hydraulic failure or20s censor remains,
retain it as NO-GO; no tolerance or budget waiver.
