#!/usr/bin/env bash
set -euo pipefail
# Standalone compile: no Reference backend, production solver or external I/O.
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?output directory required}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
for opt in O0 O2; do
  build="$out/$opt"; mkdir -p "$build"
  "${FC:-gfortran}" -"$opt" -std=f2008 -ffree-line-length-none -ffp-contract=off -fcheck=all -fbacktrace \
    -J"$build" -I"$build" \
    "$repo/src/runtime/mod_fmr_legacy_swbotb2_bottom_boundary_provider.f90" \
    "$repo/tests/arch_mod_next/test_swbotb2_owner.f90" -o "$build/probe"
  "$build/probe" >"$build/stdout" 2>"$build/stderr"
done
cmp "$out/O0/stdout" "$out/O2/stdout"
cmp "$out/O0/stderr" "$out/O2/stderr"
cat "$out/O0/stdout"
