#!/usr/bin/env bash
# Keep the original thermal and stock evidence on its admitted source tree.
# The live numerical oracles run against the actual candidate in both jobs.
set -euo pipefail
case "${1:-}" in
  eb|thermal) mode=$1 ;;
  *) echo 'Expected eb or thermal' >&2; exit 2 ;;
esac
out=$(mktemp -d "${RUNNER_TEMP:?}/energy-owner.XXXXXXXX")
python3 -B integration/architecture-modularity01/verify_scope.py --output "$out/current-source.json"
owner=db3d102e2afc5be3fb4fab35c5f97cb6048f78ca
git worktree add --no-checkout --detach "$out/historical" "$owner"
(
  cd "$out/historical"
  git sparse-checkout set --no-cone \
    '/tests/dataqual15/*.py' '/integration/dataqual15/STOCK_PROJECTION_CANDIDATE_RESULT_20261102.json' \
    '/integration/dataqual15/STOCK_PROJECTION_PRODUCTION*' '/integration/dataqual15/STOCK_RUNTIME_PRODUCTION*' \
    '/integration/dataqual15/SPRINT04_ENERGY_COMPONENT_INPUTS.tar.xz' \
    '/integration/dataqual15/THERMAL_ACCEPTED_RECEIPTS*' '/integration/dataqual15/NONLINEAR_NATIVE_EVIDENCE*'
  git checkout --quiet --detach "$owner"
  python3 -B tests/dataqual15/verify_stock_runtime_production.py
  if [[ "$mode" == thermal ]]; then
    python3 -B tests/dataqual15/verify_nonlinear_native_evidence.py
  fi
)
python3 -B tests/dataqual15/qualify_stock_projection_production.py --output "$out/current-projection"
# The thermal workflow already runs all three EB tests in qualify_thermal_receipts.py.
if [[ "$mode" == eb ]]; then
  python3 -B tests/dataqual15/qualify_stock_runtime.py --output "$out/current-eb"
fi
