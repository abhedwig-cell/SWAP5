"""Frozen full-native absence handback control; no Python physical solver."""
import argparse
import json
import time
from pathlib import Path
from pre_pool_recovery_run import ROOT, load


def main():
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--opt', choices=['O0', 'O2'], required=True)
    p.add_argument('--dependency-root', type=Path, required=True)
    a = p.parse_args()
    build = load('native_build', ROOT / 'app/b2_native/build.py')
    runner = load('seasonal_run', ROOT / 'tests/b2-native/seasonal_run.py')
    paths, _ = build.sources('app/b2_native/seasonal_probe.f90')
    owned = {'src/runtime/mod_b2_seasonal_coupled_interval.f90',
             'src/adapter/mod_b2_ground_surface_ownership.f90',
             'app/b2_native/seasonal_probe.f90'}
    overrides = {}
    for path in paths:
        key = path.relative_to(ROOT).as_posix()
        donor = a.dependency_root / key
        overrides[key] = donor.read_bytes() if key not in owned and donor.is_file() else path.read_bytes()
    result = runner.run(a.output.resolve(), a.opt, 900,
                        native_args=['900', 'empty-ground-owner'],
                        source_overrides=overrides)
    assert result['returncode'] == 0
    assert 'EMPTY_GROUND_OWNER_REFERENCE' in result['stdout']
    assert 'EMPTY_GROUND_OWNER_RECOVERY' in result['stdout']
    target = a.output / ('empty_ground_' + str(time.time_ns()) + '.json')
    target.write_text(json.dumps({'qualification': 'EXPERIMENTAL_NOT_QUALIFIED',
        'status': 'PASS_FULL_NATIVE_EMPTY_OWNER_CONTROL',
        'scope': 'Four-node native laboratory inputs; actual March crossing required separately.',
        'control': result}, indent=2))
    print(target)


if __name__ == '__main__':
    main()
