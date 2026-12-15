# Bounded original typed public route

This explicitly selected route uses the existing normal CLI. Its qualified
35-day water/tillage case is not a general crop, thermal or transport admission.
It requires an authentic prepared original provider and compatible original
input directory. Keep source, input, compiler and BUILD identities unchanged
through a restart. Unsupported profiles refuse before compilation.

Example in PowerShell, with `$provider`, `$case` and new `$bundle` paths supplied
for the authentic prepared provider, compatible input and build destination:

```powershell
$common = @('--model','HYBRID_NOMACRO_WATER',
  '--experimental-project',$case,'--original-output','--reference-work',$provider,
  '--experimental-time-step-policy','configured-dtmax-physical-growth-v2',
  '--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1',
  '--experimental-water-polish-policy','tillage-strict-water-1e-12-pond-jacobian48-v2',
  '--experimental-hydraulic-interface','typed-original-candidate-v1')
python -B tools/solute/run_water.py @common --output $bundle --build-only --donor-opt O2 --kernel-opt O2
python -B tools/solute/run_water.py @common --build-bundle $bundle --output $direct --days 35 --checkpoint-at 35 --timeout-seconds 20
python -B tools/solute/run_water.py @common --build-bundle $bundle --output $prefix --days 2 --checkpoint-at 2 --timeout-seconds 20
python -B tools/solute/run_water.py @common --build-bundle $bundle --output $cold --days 35 --checkpoint-at 35 --restart (Join-Path $prefix 'accepted-column-1-day-2.zip') --restart-day 2 --timeout-seconds 20
```

Use separate new output directories. O0 uses O0 for both build options. Optional
`--reuse-record` on a new build verifies an existing authentic typed25 native
build record against exact source, compiler, flags, provider and object identities;
it cannot be combined with `--build-bundle`. Omitting it compiles that closure.
Default public routes retain their previous selection.

Actual executions, including explicit CLI O0/O2 cold continuation, are retained
in NORMAL_PUBLIC_TYPED_O0/O2_RAW, NORMAL_PUBLIC_CLI_O2_RAW and
NORMAL_PUBLIC_EXPLICIT_O0_RAW. The original implementation contract and failure
records remain historical snapshots. See PUBLIC_INTERFACE_STATUS05.json for
admission state and INTERACTION_DEPENDENCIES.json for unmet end criteria.
