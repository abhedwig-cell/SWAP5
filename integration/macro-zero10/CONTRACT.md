# MACRO-ZERO10 zero uptake on the source-bound crop/root route

Baseline5ca5a454483a906f0616bac389a0f50e91895a28. This is input/publication/restart
qualification, not a root-law, solver, water-budget or native-state change.
The existing mod_root_water_uptake_process permits no uptake when transpiration
is below its existing1e-10cm/daythreshold, or when rooted heads give zero Feddes
drought factor (h<=HLIM4). Source code keeps that ordering and those constants.
Active crop/root ownership and valid rooted CDF remain required for this profile;
zero demand/actual uptake do not mean the owner is absent.

Remove only the positive-only input/output witness requirements from the public
macro_crop09driver/runner. Keep nonnegative finite demand/sinks, actual accepted
root-owner traces, all original matrix/macro/pond/canopy and total balance gates,
30Newton/4backtrack/4retry/16commit, dtmin1e-5, temporal1cm and original macro
corrector settings. Do not prescribe sink vectors or clamp uptake into zero.

Add read-only accepted root-budget amounts: accounted potential, drought loss,
oxygen loss, actual uptake. With existing SWOXYGEN=0 the oxygen amount must be0.
They distinguish zero demand from positive demand fully reduced by drought.
A version2compound history stores the components and validates their sum against
actual uptake, along with existing source/build/native/clock/stock conservation.
Do not infer missing components in an old checkpoint or claim cryptographic
history authenticity. Native4 water continuation and its original ABI stay literal.

Select exactly three initial fixed-crop windows[0,.001],[.001,.002]: original
positive control; manufactured verification with only first-day ETref changed to0;
manufactured verification with source CRP HLIM3H=-10,HLIM3L=-20,HLIM4=-40cm while
soil/initial water/forcing stay original. The latter thresholds deliberately place
all initially rooted original heads belowHLIM4; no numerical parameter/timestep
search. Both manufactured projects/material declarations are labeled as such;
neither is original trajectory evidence, a new plant calibration or field case.
Compare the same exact input packets with the existing original constructor,
and check original positive native bytes against accepted raw evidence.

Qualify hot two intervals and own cold last interval in O0/O2,20seconds per
complete native route. Check source/packet/history refusal controls, including
negative uptake, invented uptake in a zero budget, and zero replacing positive
uptake without a matching reduction. Keep unsupported selectors/nonfinite/CRC
and all existing hard budgets. No broad/full-period or new-field campaign.

Persist exact code/inputs/actual original outputs and negative/censor roles,
read raw independently, then use actual current-source and canonical admission
checks. Preserve closed science owners literally under a scoped successor;
never project an older HEAD or fabricate a new-head PASS. Invariants1/2/3/7/9/13/
21/22/23/24/26 remain. Seasonal progression and second-field validation stay open.
