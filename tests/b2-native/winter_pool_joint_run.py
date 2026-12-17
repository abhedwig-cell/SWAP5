"""Bounded full-native warm-pool mechanisms, without Python physical solvers."""
import argparse
import hashlib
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
             'app/b2_native/seasonal_probe.f90'}
    overrides = {}
    for path in paths:
        key = path.relative_to(ROOT).as_posix()
        donor = a.dependency_root / key
        if key not in owned and donor.is_file():
            overrides[key] = donor.read_bytes()
        elif key in owned:
            overrides[key] = path.read_bytes()
    rows = {}
    for fixture in ('joint-pool-warm', 'joint-pool-flow', 'joint-pool-partial', 'joint-pool-cold'):
        for mode in ('reference-surface-step', 'joint-surface'):
            args = ['900', fixture, 'cached-origin', 'reference-surface',
                    'previous-heat', 'relaxed-hydraulic', 'reference-capacity',
                    'source-exchange', 'source-surface', mode]
            result = runner.run(a.output.resolve(), a.opt, 900, native_args=args,
                                source_overrides=overrides)
            assert result['returncode'] == 0, (fixture, mode)
            marker = 'INDEPENDENT_JOINT_COLD_POOL' if fixture.endswith('cold') else 'INDEPENDENT_JOINT_POOL'
            assert marker in result['stdout'], (fixture, mode)
            rows[fixture + '/' + mode] = result
    assert all(x['source_sha256'] == next(iter(rows.values()))['source_sha256']
               for x in rows.values())
    receipt = {'qualification': 'EXPERIMENTAL_NOT_QUALIFIED',
               'status': 'PASS_FULL_NATIVE_POOL_MECHANISMS',
               'scope': 'Four-node native laboratory inputs; no original52-node chronology or foreignC1 import.',
               'dependency_root': str(a.dependency_root.resolve()),
               'runner_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'controls': rows}
    target = a.output / ('pool_joint_' + str(time.time_ns()) + '.json')
    target.write_text(json.dumps(receipt, indent=2))
    print(target)


if __name__ == '__main__':
    main()
