#!/usr/bin/env bash
# Additive research-only build. Existing F-GC49D/closeout gates remain untouched.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"
OUTPUT="$(realpath -m "${SCALE_E1P_OUTPUT:?set a new output directory}")"
PHASE="${SCALE_E1P_PHASE:-pilot}"
PROFILE="${SCALE_E1P_IMS_PROFILE:-baseline}"
REPEAT_O0="${SCALE_E1P_REPEAT_O0:-0}"
[[ "$PROFILE" == baseline || "$PROFILE" == tight_rclose || "$PROFILE" == tight_rclose_no_relax || "$PROFILE" == tight_rclose_no_relax_cg ]] || { echo "invalid IMS profile"; exit 2; }
[[ "$REPEAT_O0" == 0 || "$REPEAT_O0" == 1 ]] || { echo "invalid replay selector"; exit 2; }
[[ "$PHASE" == pilot || "$PHASE" == full || "$PHASE" == stopping-diagnostic ]] || { echo "invalid phase"; exit 2; }
command -v gfortran >/dev/null || { echo "BLOCKED: gfortran unavailable"; exit 2; }
python3 -c 'import flopy, xmipy, numpy'
mkdir -p "$OUTPUT"
test ! -e "$OUTPUT/build-provenance.txt" || { echo "refusing to overwrite evidence"; exit 2; }
export OMP_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
mkdir -p "$BUILD/downloads" "$BUILD/modflow-bin"
# Use the exact release asset previously resolved by the pinned FloPy
# downloader. Direct public asset retrieval avoids anonymous API rate limits.
# Check the unchanged preregistered archive hash BEFORE extracting anything.
ARCHIVE="$BUILD/downloads/modflow6-6.8.0-linux.zip"
curl --fail --location --retry 3 --silent --show-error \
  "https://github.com/MODFLOW-ORG/modflow6/releases/download/6.8.0/mf6.8.0_linux.zip" \
  -o "$ARCHIVE"
echo "33edf988b672a9f282d6773304c079d0f180541f6fe0c6555265d9c71841256e  $ARCHIVE" | sha256sum -c -
python3 - "$ARCHIVE" "$BUILD/modflow-bin" <<'PYMF6'
from pathlib import Path
from zipfile import ZipFile
from shutil import copyfileobj
import sys
archive, destination=Path(sys.argv[1]), Path(sys.argv[2])
with ZipFile(archive) as source:
    for name in ("mf6", "libmf6.so"):
        members=[m for m in source.infolist() if not m.is_dir() and Path(m.filename).name==name]
        if len(members)!=1:
            raise RuntimeError(f"expected exactly one {name} in pinned release archive: {len(members)}")
        target=destination/name
        with source.open(members[0]) as src,target.open("wb") as dst:
            copyfileobj(src,dst)
        target.chmod(0o755)
PYMF6
{
  git rev-parse HEAD
  gfortran --version
  python3 --version
  python3 -m pip show flopy xmipy numpy
  sha256sum "$BUILD/modflow-bin/mf6" "$BUILD/modflow-bin/libmf6.so"
  echo "phase=$PHASE ims_profile=$PROFILE repeat_O0=$REPEAT_O0 OMP_NUM_THREADS=$OMP_NUM_THREADS"
} > "$OUTPUT/build-provenance.txt"
COMMON=(-std=f2008 -ffree-line-length-none -Wall -Wextra -fPIC -fopenmp)
fail=0
for GRID in 4 32; do
  [[ "$GRID" != 32 || "$PHASE" == full ]] || continue
  GRID_STUB="$BUILD/fsi04_scale_e1p_${GRID}.f90"
  python3 tests/fgc/scale_e1p/make_grid_stub.py "$GRID" "$GRID_STUB"
  sha256sum "$GRID_STUB" >> "$OUTPUT/build-provenance.txt"
MODULE_SRC=(
  "$GRID_STUB"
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
  src/solver/mod_b110_smooth_freatic_projection.f90
  src/runtime/mod_fmr_drainage_qbot_directional_binding.f90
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
  src/solver/mod_b110_root_sink_provider.f90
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
  src/adapter/mod_modflow6_fgc34_c_bridge.f90
  tests/fgc/scale_e1p/mod_scale_e1p_fixture.f90
)

# Preserve the canonical source order and current additive prerequisite helper.
mapfile -t MODULE_SRC < <(python3 tests/support/augment_bartholomeus_backend_sources.py --all "${MODULE_SRC[@]}")
for source in "${MODULE_SRC[@]}"; do sha256sum "$source"; done >> "$OUTPUT/build-provenance.txt"
for OPT in O0 O2; do
  objdir="$BUILD/grid-$GRID-$OPT"
  mkdir -p "$objdir"
  objects=()
  for source in "${MODULE_SRC[@]}"; do
    obj="$objdir/$(basename "${source%.*}").o"
    gfortran "${COMMON[@]}" "-$OPT" -J "$objdir" -I "$objdir" -c "$source" -o "$obj"
    objects+=("$obj")
  done
  gfortran -shared -fopenmp "-$OPT" "${objects[@]}" -o "$objdir/libscale_e1p.so"
  if [[ "$PHASE" == stopping-diagnostic ]]; then
    for profile in tight_rclose tight_rclose_no_relax; do
      python3 tests/fgc/scale_e1p/run_matrix.py --level D1 --fixture "$objdir/libscale_e1p.so" \
        --mf6 "$BUILD/modflow-bin/mf6" --libmf6 "$BUILD/modflow-bin/libmf6.so" \
        --diagnostic --ims-profile "$profile" --output "$OUTPUT/$profile/$OPT/D1" || fail=1
    done
    continue
  fi
  levels=(D1)
  if [[ "$PHASE" == full ]]; then
    if [[ "$GRID" == 4 ]]; then levels=(D1 D0); else levels=(D2); fi
  fi
  for level in "${levels[@]}"; do
    python3 tests/fgc/scale_e1p/run_matrix.py --level "$level" --fixture "$objdir/libscale_e1p.so" \
      --mf6 "$BUILD/modflow-bin/mf6" --libmf6 "$BUILD/modflow-bin/libmf6.so" \
      --ims-profile "$PROFILE" --output "$OUTPUT/$OPT/$level" || fail=1
    if [[ "$PHASE" == pilot && "$OPT" == O0 && "$REPEAT_O0" == 1 ]]; then
      python3 tests/fgc/scale_e1p/run_matrix.py --level "$level" --fixture "$objdir/libscale_e1p.so" \
        --mf6 "$BUILD/modflow-bin/mf6" --libmf6 "$BUILD/modflow-bin/libmf6.so" \
        --ims-profile "$PROFILE" --output "$OUTPUT/replay/O0/$level" || fail=1
    fi
  done
done
done
if [[ "$PHASE" == stopping-diagnostic ]]; then
  for profile in tight_rclose tight_rclose_no_relax; do
    python3 tests/fgc/scale_e1p/compare_evidence.py "$OUTPUT/$profile" --diagnostic || fail=1
  done
else
  if [[ "$REPEAT_O0" == 1 && "$PHASE" == pilot ]]; then
    python3 tests/fgc/scale_e1p/compare_evidence.py "$OUTPUT" --require-o0-replay || fail=1
  else
    python3 tests/fgc/scale_e1p/compare_evidence.py "$OUTPUT" || fail=1
  fi
fi
exit "$fail"
