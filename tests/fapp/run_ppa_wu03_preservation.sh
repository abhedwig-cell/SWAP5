#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
fail(){ echo "PPA_WU03_PRESERVATION_FAIL $*" >&2; exit 1; }

BASE="$(git merge-base HEAD origin/integration/f-ci-canonical)"
protected=(
  src/process/mod_reference_et_demand_process.f90
  src/runtime/mod_fmr_reference_et_demand_binding.f90
  src/solver/mod_b110_dynamic_top_boundary_provider.f90
  src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90
  src/process/mod_pmdirect_swetr0_process.f90
  src/runtime/mod_fmr_pmdirect_swinter0_dynamic_top_binding.f90
  src/runtime/mod_fmr_pmdirect_dynamic_top_boundary_binding.f90
  src/runtime/mod_fmr_pmdirect_ptra_root_input_binding.f90
  src/runtime/mod_fmr_pmdirect_surface_evaporation_binding.f90
  src/process/mod_rutter_interception_process.f90
  src/runtime/mod_fmr_rutter_output_application_binding.f90
  src/process/mod_tcs1_dcs2_sprinkling_irrigation_process.f90
  src/runtime/mod_fmr_hupsel_irrigation_application_binding.f90
  src/runtime/mod_canonical_contracts.f90
  src/runtime/mod_canonical_interval_runtime.f90
  src/adapter/mod_canonical_result_text_adapter.f90
  src/adapter/mod_b110_production_soil_water_task2.f90
)

for path in "${protected[@]}"; do
  if [[ "$path" == src/process/mod_reference_et_demand_process.f90 && "$(git rev-parse "HEAD:$path")" == 0a8fc91570c6297a54109740de3a26153dc44283 ]]; then
    python3 tests/mc-met01/verify_daily_demand_successor.py --owner-only || fail 'unqualified additive daily demand source'
    continue
  fi
  git diff --quiet "$BASE" -- "$path" || fail "protected authority drift: $path"
done
echo 'PPA_WU03_FAPP_M1_PROTECTED_PRODUCTION_BLOBS=PASS'

bash tests/fapp/run_ppa_wu01_production_application_bootstrap.sh
echo 'PPA_WU03_PPA_WU01_REGRESSION=PASS'

bash tests/f-app07/run_fapp07_tcs1_dcs2_process.sh
echo 'PPA_WU03_FAPP07_IRRIGATION_REGRESSION=PASS'

# The original M1-C3 and F-CI98 locks are executed at the WU03 admission
# in CI. On this tree use the registered F-SI35 source and its native matrix.
(
  BUILD="$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/swap5-wu03.XXXXXX")"
  trap 'rm -rf "$BUILD"' EXIT
  python3 -B integration/architecture-modularity01/fsi35_replay.py --output "$BUILD/fsi35"
  python3 -B integration/architecture-modularity01/verify_int12c_modular.py

  # The older MC-CROP01 entry pins two superseded providers. Bind all
  # F-KT21 sources and drivers to canonical before its literal native gate.
  authority=8a453b14502a3396fb547859575c59403d31118f
  git merge-base --is-ancestor "$authority" HEAD
  recipe=tests/fkt/run_fkt21_qualification.sh
  test "$(git rev-parse "HEAD:$recipe")" = 5d6393a29603c0bfc6e8dbddf9ea8ac52b071d60 || fail 'unreviewed F-KT21 runner'
  # Include every native input and production seam named by that runner.
  # The separate F-SI35 replay above owns the HeadCalc dependency.
  inputs=(
    src/adapter/mod_b110_dynamic_top_boundary_directional_adapter.f90
    src/adapter/mod_b110_production_soil_water_task2.f90
    src/adapter/mod_b1_10_accepted_trajectory_transaction_executor.f90
    src/adapter/mod_b1_10_recoverable_reference_model.f90
    src/adapter/mod_b1_10_reference_model.f90
    src/adapter/mod_reference_richards_accepted_step_directional_service.f90
    src/legacy/b1_10_port/soilwater.f90
    src/runtime/mod_a23bu_worker_execution_context.f90
    src/solver/mod_b110_default_mvg_directional_provider.f90
    src/solver/mod_soil_water_accepted_step_direction_contract.f90
    src/transaction/mod_accepted_trajectory_directional_publication.f90
    src/transaction/mod_accepted_trajectory_directional_sensitivity.f90
    src/transaction/mod_accepted_trajectory_transaction_binding.f90
    src/transaction/mod_transaction_reference.f90
    tests/fkt
  )
  for path in "${inputs[@]}"; do
    test "$(git rev-parse "HEAD:$path")" = "$(git rev-parse "$authority:$path")" || fail "F-KT21 authority drift: $path"
    git diff --quiet HEAD -- "$path" || fail "dirty F-KT21 input: $path"
  done
  test "$(grep -c '^COMMON=(' "$recipe")" = 1 || fail 'ambiguous F-KT21 gate'
  sed -n '/^COMMON=(/,$p' "$recipe" > "$BUILD/native.sh"
  source "$BUILD/native.sh"
)
python3 - <<'PY'
import json
from pathlib import Path
state=json.loads(Path('integration/m1/M1_FINAL_CLOSEOUT_20260918.json').read_text())
assert state['overall_verdict']=='M1_CLOSED_CURRENT_CANONICAL'
assert state['formal_exit'] is True
assert state['close_gate']=='PASS_CANONICALLY_ADMITTED'
assert state['production_mutation_in_closeout']=='NONE'
assert len(state['criteria'])==5
assert all(item['verdict'].startswith('PASS_') for item in state['criteria'])
print('PPA_WU03_M1_CLOSED_AUTHORITY=PASS')
PY
echo 'PPA_WU03_M1_CURRENT_SEMANTIC_REGRESSION=PASS'

echo 'PPA-WU03 PRESERVATION GATE PASS'
