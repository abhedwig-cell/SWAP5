#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
build="$(mktemp -d)"
trap 'rm -rf "$build"' EXIT
cd "$build"
# FC may include compiler-launcher flags; FFLAGS may override debug checks.
read -r -a compiler <<< "${FC:-gfortran}"
read -r -a flags <<< "${FFLAGS:--O0 -g -ffree-line-length-none -fcheck=all -ffpe-trap=invalid,zero,overflow}"
"${compiler[@]}" "${flags[@]}" \
  "$root/src/process/mod_rutter_interception_process.f90" \
  "$root/src/process/mod_rutter_event_integrator.f90" \
  "$root/src/runtime/mod_interception_source_window_runtime.f90" \
  "$root/src/runtime/mod_rutter_source_window_processor.f90" \
  "$root/tests/symphonica-b2/test_native_linear_storage.f90" -o test
./test
"${compiler[@]}" "${flags[@]}" \
  "$root/src/runtime/mod_interception_source_window_runtime.f90" \
  "$root/src/process/mod_rutter_interception_process.f90" \
  "$root/src/process/mod_rutter_event_integrator.f90" \
  "$root/src/runtime/mod_rutter_source_window_processor.f90" \
  "$root/src/solver/mod_soil_water_solver_contract.f90" \
  "$root/src/solver/mod_b110_default_mvg_provider.f90" \
  "$root/src/process/mod_restricted_surface_evaporation.f90" \
  "$root/src/solver/mod_b110_dynamic_top_boundary_provider.f90" \
  "$root/src/crop/mod_crop_root_uptake_input_contract.f90" \
  "$root/src/runtime/mod_fmr_rutter_output_application_binding.f90" \
  "$root/src/runtime/mod_fmr_rutter_source_window_application.f90" \
  "$root/src/solver/mod_process_hydraulic_view.f90" \
  "$root/src/process/mod_root_water_uptake_process.f90" \
  "$root/tests/symphonica-b2/test_native_linear_application.f90" -o application_test
./application_test
