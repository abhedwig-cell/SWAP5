#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BUILD="${RUNNER_TEMP:-${TMPDIR:-/tmp}}/swap5-pub-p2e04-census-${GITHUB_RUN_ID:-local}-$$"
mkdir -p "$BUILD/o0" "$BUILD/o2"
trap 'rm -rf "$BUILD"' EXIT
cd "$ROOT"
fail() { echo "PUB_P2E04_CENSUS_GATE_FAIL $*" >&2; exit 1; }
TEST=tests/publication/test_pub_p2e04_reference_failure_census.f90
MANIFEST=docs/publication/P2E04_REFERENCE_BALANCE_ADJUDICATION_PREREGISTRATION.json
[[ -f "$MANIFEST" ]] || fail 'missing preregistration'
grep -Fq '"domain": "exact 162 P2E03 material x Se x forcing x dt cases"' "$MANIFEST" || fail 'census domain not frozen'
grep -Fq '"rossfast_numerical_solver_execution_allowed": false' "$MANIFEST" || fail 'RossFast firewall missing'
FC="${FC:-gfortran}"
# Compare unrounded output under the same floating-point contraction policy.
COMMON=(-std=f2008 -ffp-contract=off -ffree-line-length-none -Wall -Wextra -fcheck=all -fbacktrace -fopenmp -ffpe-trap=invalid,zero,overflow)
MODULE_SRC=(
  tests/fsi/fsi04_real_headcalc_stubs.f90
  src/transaction/mod_transaction_reference.f90
  src/solver/mod_soil_water_accepted_step_direction_contract.f90
  src/transaction/mod_accepted_trajectory_directional_sensitivity.f90
  src/runtime/mod_a23bu_worker_execution_context.f90
  src/transaction/mod_accepted_trajectory_directional_publication.f90
  src/transaction/mod_fkt_temporal_indicator_history.f90
  src/runtime/mod_canonical_contracts.f90
  src/runtime/mod_canonical_interval_runtime.f90
  src/kernel/mod_kernel_transactions.f90
  src/runtime/mod_fmr_runtime_core.f90
  src/runtime/mod_fmr_checkpoint_orchestrator.f90
  src/solver/mod_soil_water_solver_contract.f90
  src/solver/mod_b110_root_sink_provider.f90
  src/solver/mod_process_hydraulic_view.f90
  src/process/mod_drainage_extended_exchange.f90
  src/process/mod_drainage_process.f90
  src/process/mod_drainage_tabulated_response.f90
  src/process/mod_drainage_hooghoudt_equivalent_depth.f90
  src/process/mod_drainage_hooghoudt_ipos1_response.f90
  src/process/mod_drainage_hooghoudt_ipos23_response.f90
  src/process/mod_drainage_ernst_ipos45_preparation.f90
  src/process/mod_drainage_ernst_ipos45_response.f90
  src/process/mod_drainage_empirical_interflow_response.f90
  src/process/mod_drainage_multilevel_aggregation.f90
  src/process/mod_drainage_dramet3_response.f90
  src/runtime/mod_fmr_drainage_response_binding.f90
  src/process/mod_soil_temperature_contract.f90
  src/process/mod_restricted_soil_temperature.f90
  src/solver/mod_reference_richards_workspace.f90
  src/solver/mod_reference_richards_state_binding.f90
  src/solver/mod_reference_linear_solver.f90
  src/solver/mod_b110_default_mvg_provider.f90
  src/solver/mod_b110_default_mvg_directional_provider.f90
  src/solver/mod_b110_direct_retention_core.f90
  src/solver/mod_b110_direct_retention_provider.f90
  src/solver/mod_b110_source_sink_provider.f90
  src/solver/mod_fixed_flux_top_boundary_provider.f90
  src/process/mod_restricted_surface_evaporation.f90
  src/solver/mod_b110_dynamic_top_boundary_provider.f90
  src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90
  src/adapter/mod_b110_dynamic_top_boundary_directional_adapter.f90
  src/solver/mod_reference_richards_temporal_indicator.f90
  src/legacy/b1_10_port/headcalc.f90
  src/adapter/mod_reference_richards_legacy_binding.f90
  src/runtime/mod_rossfast_d3r_execution_policy.f90
  src/runtime/mod_rossfast_d3r_model_binding.f90
)
# These flags normally exist only during the macro iteration policy.
# Observe the same native predicates in a private Reference test build.
python3 -B tests/publication/observe_reference_convergence15.py \
  src/legacy/b1_10_port/headcalc.f90 "$BUILD/headcalc_observed.f90"
for opt in 0 2; do
  OUT="$BUILD/o$opt"; objects=()
  for source in "${MODULE_SRC[@]}"; do
    obj="$OUT/$(basename "${source%.*}").o"; extra=()
    [[ "$source" == "src/solver/mod_soil_water_solver_contract.f90" ]] && extra=(-Wno-error=unused-dummy-argument)
    compile_source="$source"
    [[ "$source" != "src/legacy/b1_10_port/headcalc.f90" ]] || compile_source="$BUILD/headcalc_observed.f90"
    "$FC" "${COMMON[@]}" "${extra[@]}" -O"$opt" -J "$OUT" -I "$OUT" -c "$compile_source" -o "$obj"
    objects+=("$obj")
  done
  "$FC" "${COMMON[@]}" -O"$opt" -J "$OUT" -I "$OUT" -c "$TEST" -o "$OUT/test.o"
  "$FC" -fopenmp -O"$opt" "${objects[@]}" "$OUT/test.o" -o "$OUT/test"
  "$OUT/test" > "$OUT/output.txt"
  grep -Fq 'PUB_P2E04_CASE_COUNT=162' "$OUT/output.txt" || fail "O$opt case count"
  grep -Fq 'PUB_P2E04_ROSSFAST_SOLVER_EXECUTED=FALSE' "$OUT/output.txt" || fail "O$opt firewall marker"
  grep -Fq 'PUB_P2E04_FAILURE_CENSUS=PASS' "$OUT/output.txt" || fail "O$opt census marker"
  cat "$OUT/output.txt"
  echo "PUB_P2E04_CENSUS_O${opt}=PASS"
done
cmp -s "$BUILD/o0/output.txt" "$BUILD/o2/output.txt" || { diff -u "$BUILD/o0/output.txt" "$BUILD/o2/output.txt" >&2 || true; fail 'O0/O2 census drift'; }
echo "PUB_P2E04_CENSUS_O0_O2_SHA256=$(sha256sum "$BUILD/o0/output.txt" | awk '{print $1}')"
echo 'PUB_P2E04_REFERENCE_FAILURE_CENSUS_GATE=PASS'