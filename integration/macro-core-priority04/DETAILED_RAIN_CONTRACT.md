# Detailed rainfall input contract

Status: selected implementation/qualification; no hydraulic period claim.

Implement a bounded immutable file adapter for the original SWRAIN3 input. It
converts date plus fraction of day to the explicit original t1900 clock, retaining
exact source bytes and file ordering. The caller supplies simulation start/end;
the adapter never owns or changes physical water state.

Use the original MOD_meteo.f90 LoadRainData rule: each Amount in millimetres is
associated with the interval ending at its record time. For interior records,
rate in cm/day is Amount*.1 divided by the elapsed time since the preceding
record, including preceding records before simulation start. The first file
record after start instead divides by elapsed time since simulation start. Skip
that first record if it is exactly at start, matching the source. Preserve
interior zero-width-at-start entries as input events; interval sampling advances
past every endpoint at the cursor. Append the source's explicit zero-rate
closure at simulation_end+2; refuse source coverage beyond that closure.

Keep the original nonnegative amount range0..10000mm, time0..1day and minimum
chronological separation1e-8day. Reject malformed, missing, nonfinite, unordered,
duplicate or oversized input without publishing a partially valid owner. Bound
each file to1MiB, at most16files and200000records total. File/source access is
read-only. Exported event arrays are detached copies. Sampling returns only an
interval inside explicit coverage, cut at the first event or requested limit.
Integration uses the same piecewise constant event series, not daily averages.

Qualification selection, before execution:

- IO-only original source oracle dumps prepared rainfall endpoints/rates and
  start/end once, stopping before first Newton direction/accepted soil step.
- Actual original Andelst1998/1999rain files: every prepared endpoint and rate
  must be bit exact in O0/O2; source identity must equal original file bytes.
- Independently reconstruct dry, rainy and cross-midnight amounts using the
  oracle; samples must split at events and never duplicate an interval.
- Minimal invalid-file controls cover duplicate/out-of-order times, negative
  amount, invalid calendar date, extra/missing fields, nonfinite values and an
  uncovered requested interval. Check failed replacement leaves no ready owner.
- Each native route has a20s wall-clock limit; no model period is launched.

Reuse existing calendar-reader code as an unchanged dependency. Do not select or
modify hydraulic, canopy, root or drainage laws in this input-only qualification.

The first O0 comparison had exact endpoints but failed exact rates: native real
reading differs from TTUTIL's decimal-place accumulation by about one ulp for
values such as0.301. Retain the failed comparison. Reproduce the bounded RDDECD
place-value accumulation from TTUTIL.ZIP rdlex.for for these input numbers;
this is an input-compatibility rule, not a change to the rainfall equation.
Validate lexical form and the original exponent limit99 before arithmetic.
