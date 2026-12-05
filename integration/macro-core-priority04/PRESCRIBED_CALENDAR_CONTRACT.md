# Prescribed fixed-crop physical calendar

The production read-only plan composes the existing crop_calendar_t,
fixed_crop phenology and fixed crop forcing view. It adds no solver, file
reader, committed biological owner, hydraulic callback or native schema.
Only source IDEV1 and integral prescribed crop dates are admitted. Thermal
development, adaptive sowing and maturity-triggered harvest are outside this
profile. Supplied source chronology must already pass the existing calendar.

A query uses the integer calendar day. Within a crop, it reconstructs the
source recurrence DVS=min(DVS+2/LCC,2) by repeated source-module proposals,
then resolves canopy and static roots through their existing owners. It does
not replace source addition with multiplication and a new rounding rule.
Temperature sum is deliberately absent from the returned physical view.
No mutable date cursor is needed for a cold reconstruction or retry.

Original CROPEND remains an active water-forcing day. The following day is
bare unless another crop begins. The next crop reconstructs its own DVS0 and
uses its own parameters, including the original second crop LCC116. Returned
first_day/last_day flags describe the calendar; they have no commit authority.
Nonfinite dates, fractional prescribed crop dates and unsupported development
profiles refuse before publishing a view.

The selected input fixture now delegates physical forcing to this plan rather
than imposing an arbitrary two-day ceiling. Its legacy cursor remains only a
test-driver rewind guard. Its single-crop convenience construction uses the
selected cycle length; the original two-crop schedule is independently parsed
from the actual SWP into the existing calendar for the component qualification.
An explicit two-crop packet path is available in the fixture, not a new public
production file format or general historical-input admission.

The source component oracle advances the original crop routine at held first
weather, without soil/Newton steps, and records completed crop days65/66/232.
Comparisons at65/66 test physical DVS/LAI/CF/capacity/RD/root CDF. The prescribed
day232 is already after the first calendar harvest; it must return a bare
view, rather than consuming the unharvested component-day232 as actual forcing.
This does not qualify the original hydrological day65/66 or a full weather run.

Harvest settlement remains an explicit open integration point: original main
updates crop, checks harvest, books SICCAPLOSS in integral(4), writes outputs,
then resets crop. The read-only plan cannot itself book that daily stock/output
transaction. Existing capacity handling conserves loss in the next accepted
water step, but that alone does not establish exact day-end output timing.
No full-period/crop-transition/native-output claim follows from this component.

The changed initial112cell application uses the existing production bootstrap
and actual own day2 native continuation. Its endpoint must remain byte-exact
with the earlier accepted application and across O0/O2. Model routes remain
hard-capped20s. Two O2 large-caller compile20s censors are retained separately;
the large-caller compiler-only allowance is60s, like bootstrap/backend. Neither
compiler outcome counts as an accepted model result.
