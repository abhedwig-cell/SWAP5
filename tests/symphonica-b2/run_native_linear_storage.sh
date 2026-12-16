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
