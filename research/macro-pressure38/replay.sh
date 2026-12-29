#!/usr/bin/env bash
set -euo pipefail
repo=$(realpath "$1")
out=$(realpath -m "$2")
study=$(cd "$(dirname "$0")" && pwd)
test "$(git -C "$repo" rev-parse HEAD)" = cd00a529353ceeb01e0e265d79c9fd1a33f41920
mkdir "$out"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$study/make_case.py" "$repo/integration/macro-project08/example" "$out/cases"
for k in 2 4; do
 python "$study/refine.py" "$out/cases/grid10" "$out/cases/grid10r$k" "$k"
done
cd "$repo"
run() { python -B tools/solute/run_water.py --macro-v5-project "$@"; }
for opt in O0 O2; do
 for name in grid10 grid5 grid10r2 grid10r4; do
  b="$out/$name$opt"
  reuse=()
  if [[ "$name" != grid10 ]]; then reuse=(--reuse-record "$out/grid10$opt/native-build/BUILD.json"); fi
  run --build-only --input "$out/cases/$name/project.json" --output "$b" --kernel-opt "$opt" "${reuse[@]}"
  if [[ "$name" == grid10 ]]; then
   if run --build-bundle "$b" --output "${b}hot"; then echo 'Expected coarse refusal absent'; exit 1; fi
   cut=4
   if run --build-bundle "$b" --output "${b}cold" --restart "${b}hot/accepted-interval-$cut.zip"; then exit 1; fi
   python "$study/diagnose.py" "$repo" "$b" "$out/runtime10$opt" runtime-observe "${b}hot"
  else
   case "$name" in grid5) cut=2;; grid10r2) cut=8;; grid10r4) cut=16;; esac
   run --build-bundle "$b" --output "${b}hot"
   run --build-bundle "$b" --output "${b}cold" --restart "${b}hot/accepted-interval-$cut.zip"
  fi
  python "$study/diagnose.py" "$repo" "$b" "$out/cons$name$opt" conservative "${b}hot"
 done
 b="$out/control$opt"
 run --build-only --input integration/macro-project08/example/project.json --output "$b" --kernel-opt "$opt" --reuse-record "$out/grid10$opt/native-build/BUILD.json"
 run --build-bundle "$b" --output "${b}hot"
 mkdir "$out/cap$opt"
 (cd "$out/cap$opt"; gfortran -"$opt" -std=f2008 -ffree-line-length-none -ffp-contract=off -fcheck=all -ffpe-trap=invalid,zero,overflow \
 "$repo/src/process/macropore/mod_macropore_hydraulic_wall_exchange.f90" \
 "$repo/src/process/macropore/mod_ppa_wu05a6_top_inflow_limiter.f90" "$study/cap_probe.f90" -o probe
 ./probe > "$out/cap$opt.txt")
done
cd "$out"
python "$study/verify_cap.py" capO0.txt capO2.txt
python "$study/verify38.py" "$repo" "$out" "$out/results.json"
