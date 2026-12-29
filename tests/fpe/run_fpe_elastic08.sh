#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BUILD="${RUNNER_TEMP:-${TMPDIR:-/tmp}}/swap5-elastic08-${GITHUB_RUN_ID:-local}-$$"
mkdir -p "$BUILD"
trap 'rm -rf "$BUILD"' EXIT
cd "$ROOT"

fail(){ echo "F_PE_ELASTIC08_FAIL $*" >&2; exit 1; }

COMMON=(-std=f2008 -ffree-line-length-none -Wall -Wextra -fcheck=all -fbacktrace -fopenmp -ffpe-trap=invalid,zero,overflow)
MODULE_SRC=(
  tests/fsi/fsi04_real_headcalc_stubs.f90
  src/solver/mod_soil_water_accepted_step_direction_contract.f90
  src/transaction/mod_accepted_trajectory_directional_sensitivity.f90
  src/transaction/mod_accepted_trajectory_directional_publication.f90
  src/runtime/mod_a23bu_worker_execution_context.f90
  src/transaction/mod_transaction_reference.f90
  src/transaction/mod_fkt_temporal_indicator_history.f90
  src/runtime/mod_canonical_contracts.f90
  src/runtime/mod_canonical_interval_runtime.f90
  src/kernel/mod_kernel_transactions.f90
  src/runtime/mod_fmr_runtime_core.f90
  src/runtime/mod_fmr_bottom_thermal_carrier.f90
  src/runtime/mod_fmr_top_sensible_boundary_carrier.f90
  src/runtime/mod_fmr_checkpoint_orchestrator.f90
  src/solver/mod_soil_water_solver_contract.f90
  src/solver/mod_process_hydraulic_view.f90
  src/process/mod_drainage_process.f90
  src/process/mod_drainage_tabulated_response.f90
  src/process/mod_drainage_hooghoudt_equivalent_depth.f90
  src/process/mod_drainage_hooghoudt_ipos1_response.f90
  src/process/mod_drainage_hooghoudt_ipos23_response.f90
  src/process/mod_drainage_ernst_ipos45_preparation.f90
  src/process/mod_drainage_ernst_ipos45_response.f90
  src/process/mod_drainage_empirical_interflow_response.f90
  src/process/mod_drainage_multilevel_aggregation.f90
  src/process/mod_drainage_extended_exchange.f90
  src/runtime/mod_fmr_drainage_response_binding.f90
  src/process/mod_soil_temperature_contract.f90
  src/process/mod_restricted_soil_temperature.f90
  src/solver/mod_reference_richards_workspace.f90
  src/solver/mod_reference_richards_state_binding.f90
  src/solver/mod_reference_linear_solver.f90
  src/solver/mod_b110_default_mvg_provider.f90
  src/solver/mod_b110_direct_retention_core.f90
  src/solver/mod_b110_default_mvg_directional_provider.f90
  src/solver/mod_b110_direct_retention_provider.f90
  src/solver/mod_b110_source_sink_provider.f90
  src/solver/mod_b110_root_sink_provider.f90
  src/solver/mod_b110_smooth_freatic_projection.f90
  src/runtime/mod_fmr_drainage_qbot_directional_binding.f90
  src/solver/mod_fixed_flux_top_boundary_provider.f90
  src/process/mod_restricted_surface_evaporation.f90
  src/solver/mod_b110_dynamic_top_boundary_provider.f90
  src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90
  src/adapter/mod_b110_dynamic_top_boundary_directional_adapter.f90
  src/solver/mod_reference_richards_temporal_indicator.f90
  src/legacy/b1_10_port/headcalc.f90
  src/adapter/mod_reference_richards_legacy_binding.f90
  src/adapter/mod_b110_serialized_context_binding.f90
  src/adapter/mod_reference_richards_accepted_step_directional_service.f90
  src/process/mod_snow_process.f90
  src/process/mod_restricted_fixed_weir_surface_water.f90
  src/runtime/mod_fmr_soil_water_application_host.f90
  src/runtime/mod_rossfast_d3r_execution_policy.f90
  src/runtime/mod_rossfast_d3r_model_binding.f90
  src/solver/mod_rossfast_d3r_table_kernel.f90
  src/solver/mod_rossfast_d3r_table_provider.f90
  src/solver/mod_rossfast_d3r_soil_water_solver.f90
  src/runtime/mod_fmr_rossfast_solver_selection_binding.f90
  src/runtime/mod_fmr_serialized_reference_backend.f90
)
# Additive C3A backend prerequisites; existing gate semantics stay fixed.
mapfile -t MODULE_SRC < <(python3 tests/support/augment_bartholomeus_backend_sources.py "${MODULE_SRC[@]}")

CSV="tests/fpe/data/fpe_elastic05_staringreeks_2018.csv"

for opt in 0 2; do
  OUT="$BUILD/o$opt"
  mkdir -p "$OUT"
  objects=()
  for source in "${MODULE_SRC[@]}"; do
    obj="$OUT/$(basename "${source%.*}").o"
    gfortran "${COMMON[@]}" -O"$opt" -J "$OUT" -I "$OUT" -c "$source" -o "$obj" || fail "compile O$opt $source"
    objects+=("$obj")
  done
  gfortran "${COMMON[@]}" -O"$opt" -J "$OUT" -I "$OUT"     -c tests/fpe/test_fpe_elastic08_prepare.f90 -o "$OUT/test.o" || fail "compile O$opt ELASTIC08"
  gfortran -fopenmp -O"$opt" "${objects[@]}" "$OUT/test.o" -o "$OUT/test" || fail "link O$opt ELASTIC08"
  python3 tests/fpe/run_fpe_elastic08_prepare.py "$OUT/test" "$CSV" | tee "$OUT/prepare-output.txt"

  gfortran "${COMMON[@]}" -O"$opt" -J "$OUT" -I "$OUT"     -c tests/fpe/test_fpe_elastic08_runtime.f90 -o "$OUT/runtime-test.o" || fail "compile O$opt ELASTIC08 runtime"
  gfortran -fopenmp -O"$opt" "${objects[@]}" "$OUT/runtime-test.o" -o "$OUT/runtime-test" || fail "link O$opt ELASTIC08 runtime"
  python3 tests/fpe/run_fpe_elastic08_runtime_matrix.py "$OUT/runtime-test" "$CSV" \
    | tee "$OUT/runtime-output.txt"
done

cmp -s "$BUILD/o0/prepare-output.txt" "$BUILD/o2/prepare-output.txt" || {
  diff -u "$BUILD/o0/prepare-output.txt" "$BUILD/o2/prepare-output.txt" >&2 || true
  fail "O0/O2 preparation output drift"
}
cmp -s "$BUILD/o0/runtime-output.txt" "$BUILD/o2/runtime-output.txt" || {
  diff -u "$BUILD/o0/runtime-output.txt" "$BUILD/o2/runtime-output.txt" >&2 || true
  fail "O0/O2 runtime output drift"
}

echo "F_PE_ELASTIC08_O0_O2=PASS"
echo "F_PE_ELASTIC08_PREPARATION_GATE=PASS"
echo "F_PE_ELASTIC08_RUNTIME_GATE=PASS"

ELASTIC_SCOPE="$BUILD/scope.json" python3 - <<'PY'
import subprocess
canonical="origin/integration/f-ci-canonical"
base=subprocess.check_output(["git","merge-base","HEAD",canonical],text=True).strip()
names=subprocess.check_output(["git","diff","--name-only",base+"..HEAD"],text=True).splitlines()
prod=[p for p in names if p.startswith("src/")]
allowed=["src/runtime/mod_fmr_serialized_reference_backend.f90"]
if prod == allowed:
    print("F_PE_ELASTIC08_SOURCE_SCOPE=PASS")
else:
    # Preserve the preregistered one-file change on its own commits. Check the
    # modular successor independently, including its entire source inventory.
    import os
    before="d71cdae32abac62bd76e78a1f8897fc9e879c1c6"
    bound="e7e78eb2d09f27015b5057721fefd7ea122ab314"
    subprocess.run(["git","merge-base","--is-ancestor",before,bound],check=True)
    subprocess.run(["git","merge-base","--is-ancestor",bound,"HEAD"],check=True)
    original=subprocess.check_output(["git","diff","--name-only",before,bound,"--","src"],text=True).splitlines()
    if original != allowed:
        raise SystemExit("F_PE_ELASTIC08_SOURCE_SCOPE_FAIL="+repr(original))
    subprocess.run(["git","diff","--exit-code",bound,"HEAD","--",
        "tests/fpe/data/fpe_elastic05_staringreeks_2018.csv",
        "tests/fpe/test_fpe_elastic08_prepare.f90",
        "tests/fpe/test_fpe_elastic08_runtime.f90",
        "tests/fpe/run_fpe_elastic08_prepare.py",
        "tests/fpe/run_fpe_elastic08_runtime_matrix.py",
        "tests/fsi/fsi04_real_headcalc_stubs.f90"],check=True)
    subprocess.run(["python3","-B","integration/architecture-modularity01/verify_scope.py",
                    "--output",os.environ["ELASTIC_SCOPE"]],check=True)
    print("F_PE_ELASTIC08_HISTORICAL_AND_MODULAR_SCOPE=PASS")
PY
