# ON-only native RWU numerical refinement

`rwu_flow_precision_patch.patch_rwu(owned_frozen_RWU_micro_path)` applies after
the existing MFP endpoint and selected-xp refresh generators. It changes no live
canonical native file. Both native HeadCalc and the atmospheric root-query
projection call this same kernel. No caller-specific root law is introduced.

The original input-deck `Tol_2` remains unchanged. A rate-local effective value
copies it literally for OFF, and uses `min(Tol_2,1e-10)` only for the existing
fixed-launch B2 getter (`SWAP_OPERATIONAL_B2` exactly1, original cached char32
status/trim policy). The four active bracket, endpoint and Brent statements use
that value. RateSmall1e-9, MYTOLX, Ntrial, TolConv, alpha normalization, selected-xp
refresh, physical parameters and every water/energy admission gate are unchanged.
The new source is a numerical recipe and can change B2 uptake within the old
numerical uncertainty. It does not modify retained B0/B1 sources or binaries.

## Units and reason for the numerical target

Legacy `Tol_2` is overloaded. Endpoint/bracket `abs(fxp)` is a flow residual in
cm/day. Brent uses its TOL as a pressure-interval stop in cm. Refining both numeric
stops therefore does **not** by itself guarantee a flow-error bound. The actual
selected residual, sink vector and donor-weighted heat must be measured.

For scale, flow error1e-10 cm/day corresponds to at most4.17e-11 mm over the
unchanged genuine-hour maximum interval, below the existing1e-8 mm root-water
gate. Its latent-scaled effect is2.84e-8 W/m2 using the unchanged2450000 J/kg
residual scale, below1e-5 W/m2. These motivate a numerical target, not a new
physical tolerance or ET fit. A total-flow error bound alone does not bound
arbitrary changes in the distribution of sinks among donor temperatures.

## Captured Kalm cause and component

The exact source12ed Kalm FULL base/line witness straddles potential1e-6 cm/day.
Native uptake jumps from zero to approximately the potential although the
potential changes by only9.18e-14 cm/day. The native endpoint accepts a residual
approximately -1e-6 under its original absolute Tol_2; this is a numerical
precision defect, not an explicit physical cutoff. The actual RateSmall branch
is1e-9 and remains literal.

The authorized snapshot replay retained exact inputs and both accepted CSVs.
The component calls native SWAP initialization and crop preparation only; it
never enters the dynamic task2 loop. It supplies the captured H, DZ, Lrv,
ALPTOT, donor temperatures and two potentials to the original native RWU body.
The original ON body must reproduce **both complete captured sink vectors
word-for-word before refined ON is tested**. Controls, flags, parameters and
the accessed initialized MFP table region must also match initialization.

Paired O0/O2 tests pass that gate. Refined ON changes the observed uptake jump
to9.18484e-14 cm/day and the donor-weighted heat jump to6.61e-13 W/m2. Selected
xp equals the last native myFun argument. Measured final function residuals
are about5.2e-17 and2.8e-17 cm/day. The captured native third check remains false
for the near-zero-demand cases; its existing handling is unchanged. The original
caller checks1/2 remain true. No native check was relaxed.

One ordinary demand0.1 cm/day passes all original native checks, and the original
tiny1e-12 proportional route is unchanged. Complete OFF payloads are byteexact
against the unmodified body at both optimizations. Endpoint1 and Brent have
actual numerical witnesses; endpoint2 and iMicro2 are source-reviewed shared
kernel coverage only. No synthetic endpoint2 field claim is made.

## Snapshot bounds correction

The used output-only recipe mistakenly printed NL18 table columns although
the actual M/K tables are801x6 soil-layer arrays. The first strict harness
refused unequal diagnostic tails **before starting a native component**.
Columns7..18 are out-of-shape diagnostic garbage: retained raw, explicitly
excluded, never installed into a native state. The original used recipe is
preserved alongside its receipt. The maintained observer now prints actual
array columns; no second snapshot replay was run.

Only declared columns1..6 and rows1..431 are compared against native initial
tables. No claim is made that rows432..801 are initialized or captured. The
unchanged native get_MFLP_K returns zero below wiltpoint -20000, uses row1 in
the wetter-than--1.023293 branch, and otherwise has count=int(100log10(-H))
between1 and430, accessing count/count+1 only. Thus rows1..431 cover this
kernel's accessed table region; unused allocated rows are not fixture inputs.

## Remaining gate

The compact checks bind the actual snapshot, R2 evidence, used IO recipe,
captured fixture, paired sources and raw component receipts. This establishes
the scoped numerical repair. It does not establish a Kalm field crossing,
full six-control qualification, runtime improvement or population capacity.
One coherent full native build/control remains required.
