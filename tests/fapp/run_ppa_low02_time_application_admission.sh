#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

BUILD="${RUNNER_TEMP:-${TMPDIR:-/tmp}}/swap5-ppa-low02-${GITHUB_RUN_ID:-local}-$$"
mkdir -p "$BUILD"
HISTORICAL=d42ed98b17c5f1b8e3b70e79d990436bb2081d47
OWNER=tests/fapp/run_ppa_low02_time_application_admission.sh
history="$BUILD/original"
cleanup() {
  if [[ -f "$history/.git" ]]; then git worktree remove "$history" || return 1; fi
  rm -rf "$BUILD"
}
trap cleanup EXIT
fail(){ echo "PPA_LOW02_GATE_FAIL $*" >&2; exit 1; }

# The pinned script still checks all original successor blobs on their own
# admitted tree. The modular tree has a separate exact source check. Run the
# unchanged numerical test on both trees before comparing the stable output.
git merge-base --is-ancestor "$HISTORICAL" HEAD || fail "missing LOW02 lineage"
git diff --exit-code "$HISTORICAL" HEAD -- \
  tests/fapp/test_ppa_low02_time_application_admission.f90 \
  tests/fvq/test_ppa_low02_time_independent.f90 \
  integration/audits/PPA_LOW02_TIME_PREREGISTRATION.json \
  integration/f-ci/F-CI62P_STATUS.json qualification/F-VQ75_STATUS.json \
  integration/audits/PPA_WU02_STATUS.json || fail "changed LOW02 oracle or authority"
python3 -B integration/architecture-modularity01/verify_scope.py --output "$BUILD/live.json"

git worktree add --quiet --detach --no-checkout "$history" "$HISTORICAL"
{
  printf '/%s\n' "$OWNER" integration/f-ci/F-CI62P_STATUS.json qualification/F-VQ75_STATUS.json \
    integration/audits/PPA_WU02_STATUS.json
  git show "$HISTORICAL:$OWNER" | grep -Eo '(src|tests)/[a-zA-Z0-9_/.]+[.]f90' | sed 's|^|/|'
} | git -C "$history" sparse-checkout set --no-cone --stdin
git -C "$history" checkout --quiet --detach "$HISTORICAL"
echo "PPA_LOW02_HISTORICAL_OWNER=$HISTORICAL"
bash "$history/$OWNER" | tee "$BUILD/historical.txt"
echo "PPA_LOW02_MODULAR_OWNER=$(git rev-parse HEAD)"

grep -Fq '"production_canonical_admitted": true' integration/f-ci/F-CI62P_STATUS.json || fail 'F-CI62 prescribed-qbot canonical authority missing'
grep -Fq '"decision": "QUALIFIED_FOR_CURRENT_CANONICAL_ADMISSION_REVIEW"' qualification/F-VQ75_STATUS.json || fail 'F-VQ75 independent qbot authority missing'
grep -Fq '"status": "CANONICAL_ADMITTED_CLOSED"' integration/audits/PPA_WU02_STATUS.json || fail 'PPA-WU02 application authority missing'

python3 - <<'PY'
from pathlib import Path
import re

backend = Path("src/runtime/mod_fmr_serialized_reference_backend.f90").read_text().lower()
test = Path("tests/fapp/test_ppa_low02_time_application_admission.f90").read_text().lower()

for token in [
    "sinave + self%sinamp * cos(freq * (legacy_t - self%sinmax))",
    "legacy_end_t1900",
    "afgen_pairs",
    "bottom_pressure_head_cm < b110_swbotb2_dry_head_cm",
    "effective_bottom_mode = -2",
    "effective_bottom_mode = 2",
    "calendar_year_start_t1900",
]:
    assert token in backend, token

for forbidden_call in ("open", "read"):
    assert re.search(rf"\b{forbidden_call}\s*\(", backend) is None, forbidden_call
for forbidden in ("readswap", "swap_main", "ttutil"):
    assert forbidden not in backend, forbidden

assert "legacy_swbotb2_control" in backend
assert "physical_control%pressure_head(physical_control%active_nodes)" in backend
assert "request%boundary%bottom_mode = effective_bottom_mode" in backend
assert "request%boundary%bottom_flux = effective_bottom_flux" in backend
assert "self%bottom_mode /= 2" in backend
assert "soil_water_selection%uses_reference()" in backend
assert "ppa-low02-time owner qualification pass" in test

print("PPA_LOW02_SOURCE_SEMANTICS_STATIC=PASS")
print("PPA_LOW02_PARSER_FREE_TYPED_CONTROL_STATIC=PASS")
print("PPA_LOW02_TRIAL_START_STATE_BINDING_STATIC=PASS")
print("PPA_LOW02_NO_SECOND_SELECTOR_STATE_STATIC=PASS")
print("PPA_LOW02_REFERENCE_ONLY_FAIL_CLOSED_STATIC=PASS")
PY

COMMON=(-std=f2008 -ffree-line-length-none -Wall -Wextra -fopenmp -fcheck=all -fbacktrace -ffpe-trap=invalid,zero,overflow)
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
  src/runtime/mod_fmr_accepted_commit_receipt.f90
  src/runtime/mod_fmr_owned_commit_receipt.f90
  src/runtime/mod_fmr_runtime_core.f90
  src/runtime/mod_fmr_bottom_thermal_carrier.f90
  src/process/mod_liquid_water_sensible_enthalpy.f90
  src/runtime/mod_fmr_bottom_external_thermal_binding.f90
  src/runtime/mod_fmr_bottom_external_thermal_provider.f90
  src/runtime/mod_fmr_bottom_sensible_energy.f90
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
  src/solver/mod_b110_smooth_freatic_projection.f90
  src/runtime/mod_fmr_drainage_qbot_directional_binding.f90
  src/process/mod_soil_temperature_contract.f90
  src/process/mod_restricted_soil_temperature.f90
  src/solver/mod_reference_richards_workspace.f90
  src/solver/mod_reference_richards_state_binding.f90
  src/solver/mod_reference_linear_solver.f90
  src/solver/mod_b110_default_mvg_provider.f90
  src/solver/mod_b110_default_mvg_directional_provider.f90
  src/solver/mod_b110_source_sink_provider.f90
  src/solver/mod_fixed_flux_top_boundary_provider.f90
  src/process/mod_restricted_surface_evaporation.f90
  src/solver/mod_b110_dynamic_top_boundary_provider.f90
  src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90
  src/adapter/mod_b110_dynamic_top_boundary_directional_adapter.f90
  src/solver/mod_b110_root_sink_provider.f90
  src/solver/mod_b110_direct_retention_core.f90
  src/solver/mod_b110_direct_retention_provider.f90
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
  src/runtime/mod_fmr_serialized_multiswap_runtime.f90
  src/runtime/mod_groundwater_coupling_contract.f90
  src/runtime/mod_modflow6_swap_prescribed_qbot_bottom_face.f90
  src/runtime/mod_groundwater_swap_forcing_adapter.f90
  src/runtime/mod_groundwater_swap_transaction_participant.f90
  src/runtime/mod_fmr_groundwater_head_forcing_adapter.f90
  src/runtime/mod_fmr_groundwater_swap_participant.f90
  src/runtime/mod_fmr_groundwater_participant_registry.f90
  src/runtime/mod_groundwater_interface_mass_ledger.f90
  src/runtime/mod_groundwater_tile_aggregation.f90
  src/runtime/mod_groundwater_multiswap_types.f90
  src/runtime/mod_modflow6_swap_predictor_response.f90
  src/runtime/mod_modflow6_multiswap_cell_response.f90
  src/runtime/mod_modflow6_linear_response_backend.f90
  src/runtime/mod_modflow6_api_binding.f90
  src/runtime/mod_groundwater_topology_composition.f90
  src/runtime/mod_groundwater_application_plan.f90
  src/runtime/mod_fmr_groundwater_application_context.f90
  src/adapter/mod_fmr_groundwater_application_c_api.f90
  src/runtime/mod_fmr_production_application_bootstrap.f90
)
# Additive C3A backend prerequisites; existing gate semantics stay fixed.
python3 tests/support/augment_bartholomeus_backend_sources.py "${MODULE_SRC[@]}" > "$BUILD/ordered.txt"
mapfile -t MODULE_SRC < "$BUILD/ordered.txt"

for opt in 0 2; do
  OUT="$BUILD/o$opt"
  mkdir -p "$OUT"
  objects=()
  for source in "${MODULE_SRC[@]}"; do
    obj="$OUT/$(basename "${source%.*}").o"
    gfortran "${COMMON[@]}" -O"$opt" -J "$OUT" -I "$OUT" -c "$source" -o "$obj" || fail "compile O$opt $source"
    objects+=("$obj")
  done
  gfortran "${COMMON[@]}" -O"$opt" -J "$OUT" -I "$OUT" -c tests/fapp/test_ppa_low02_time_application_admission.f90 -o "$OUT/test.o" || fail "compile test O$opt"
  gfortran -fopenmp -O"$opt" "${objects[@]}" "$OUT/test.o" -o "$OUT/test_ppa_low02" || fail "link O$opt"

  "$OUT/test_ppa_low02" > "$OUT/output.txt" 2>&1 || {
    cat "$OUT/output.txt" >&2
    fail "runtime O$opt"
  }
  grep '^PPA_LOW02_' "$OUT/output.txt" > "$OUT/stable.txt"
  grep -Fq 'PPA-LOW02-TIME OWNER QUALIFICATION PASS' "$OUT/output.txt" || fail "missing final marker O$opt"
  echo "PPA_LOW02_O${opt}=PASS"
done

diff -u "$BUILD/o0/stable.txt" "$BUILD/o2/stable.txt"
sed -n '/^PPA_LOW02_SOURCE_LAW_ORACLES=/,/^PPA-LOW02-TIME OWNER QUALIFICATION PASS/p'   "$BUILD/historical.txt" > "$BUILD/reference.txt"
grep -q '^PPA_LOW02_SOURCE_LAW_ORACLES=PASS' "$BUILD/reference.txt"
grep '^PPA_LOW02_' "$BUILD/reference.txt" > "$BUILD/reference-stable.txt"
diff -u "$BUILD/reference-stable.txt" "$BUILD/o0/stable.txt"
cat "$BUILD/o0/output.txt"
echo 'PPA_LOW02_HISTORICAL_AND_MODULAR_MARKER_IDENTITY=PASS'

git diff --check -- \
  src/runtime/mod_fmr_serialized_reference_backend.f90 \
  tests/fapp/test_ppa_low02_time_application_admission.f90 \
  tests/fapp/run_ppa_low02_time_application_admission.sh

echo 'PPA_LOW02_O0_O2_OUTPUT_IDENTITY=PASS'
echo 'PPA-LOW02-TIME OWNER GATE PASS'
