"""Frozen native rejected-predictor control; no Python physical calculations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
    result = runner.run(a.output.resolve(), a.opt, 60,
                        native_args=['60', 'pre-supply-recovery'],
                        source_overrides=overrides)
    if result['returncode'] or 'INDEPENDENT_PRE_SUPPLY' not in result['stdout']:
        raise RuntimeError('Native recovery control did not pass')
    # Each source byte image and executable is retained by seasonal_run.
    receipt = {'qualification': 'EXPERIMENTAL_NOT_QUALIFIED',
               'dependency_root': str(a.dependency_root.resolve()),
               'dependency_override_count': len(overrides),
               'runner_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'source_image': result['source_image'],
               'exe_sha256': result['exe_sha256']}
    target = a.output / ('pre_pool_recovery_' + result['source_image'][:16] + '.json')
    target.write_text(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
