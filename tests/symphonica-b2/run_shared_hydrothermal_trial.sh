#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
build="$(mktemp -d)"
trap 'rm -rf "$build"' EXIT
cd "$build"
read -r -a compiler <<< "${FC:-gfortran}"
read -r -a flags <<< "${FFLAGS:--O0 -g -ffree-line-length-none -fcheck=all -ffpe-trap=invalid,zero,overflow}"
"${compiler[@]}" "${flags[@]}" \
  "$root/tests/fsi/fsi04_real_headcalc_stubs.f90" \
  "$root/src/solver/mod_soil_water_solver_contract.f90" \
  "$root/src/solver/mod_b110_default_mvg_provider.f90" \
  "$root/src/process/mod_restricted_surface_evaporation.f90" \
  "$root/src/solver/mod_b110_dynamic_top_boundary_provider.f90" \
  "$root/src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90" \
  "$root/src/solver/mod_b110_source_sink_provider.f90" \
  "$root/src/solver/mod_b110_root_sink_provider.f90" \
  "$root/src/solver/mod_reference_richards_workspace.f90" \
  "$root/src/solver/mod_reference_linear_solver.f90" \
  "$root/src/solver/mod_reference_richards_state_binding.f90" \
  "$root/src/solver/mod_b110_default_mvg_directional_provider.f90" \
  "$root/src/solver/mod_b110_direct_retention_core.f90" \
  "$root/src/solver/mod_b110_direct_retention_provider.f90" \
  "$root/src/solver/mod_fixed_flux_top_boundary_provider.f90" \
  "$root/src/solver/mod_reference_richards_temporal_indicator.f90" \
  "$root/src/solver/mod_soil_water_accepted_step_direction_contract.f90" \
  "$root/src/transaction/mod_accepted_trajectory_directional_sensitivity.f90" \
  "$root/src/runtime/mod_a23bu_worker_execution_context.f90" \
  "$root/src/adapter/mod_reference_richards_legacy_binding.f90" \
  "$root/src/process/mod_rutter_interception_process.f90" \
  "$root/src/runtime/mod_interception_source_window_runtime.f90" \
  "$root/src/process/mod_rutter_event_integrator.f90" \
  "$root/src/runtime/mod_rutter_source_window_processor.f90" \
  "$root/src/solver/mod_process_hydraulic_view.f90" \
  "$root/src/process/mod_root_water_uptake_process.f90" \
  "$root/src/solver/mod_surface_evaporation_capacity_contract.f90" \
  "$root/src/runtime/mod_fmr_b2_shared_surface_trial.f90" \
  "$root/src/runtime/mod_fmr_b2_water_trial_binding.f90" \
  "$root/src/solver/mod_b110_surface_evaporation_capacity_provider.f90" \
  "$root/src/solver/mod_b2_darcian_surface_capacity_provider.f90" \
  "$root/src/runtime/mod_fmr_b2_coupled_water_trial.f90" \
  "$root/src/transaction/mod_transaction_reference.f90" \
  "$root/src/process/mod_soil_temperature_contract.f90" \
  "$root/src/process/mod_restricted_soil_temperature.f90" \
  "$root/src/runtime/mod_fmr_b2_hydrothermal_trial.f90" \
  "$root/src/legacy/b1_10_port/headcalc.f90" \
  "$root/tests/symphonica-b2/test_shared_hydrothermal_trial.f90" -o richards_test
./richards_test
