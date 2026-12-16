"""Frozen native conditional-throughflow composition controls; no Python physics."""
import argparse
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
    p.add_argument('--dependency-root', type=Path)
    p.add_argument('--fallback-root', type=Path)
    p.add_argument('--source-root', type=Path)
    p.add_argument('--compile-timeout', type=float, default=360)
    a = p.parse_args()
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    runner = load('seasonal', ROOT / 'tests/b2-native/seasonal_run.py')
    if a.source_root:
        frozen = a.source_root.resolve()
        inventory = json.loads((frozen / 'source_inventory.json').read_text())
        paths = [ROOT / key for key in inventory['paths']]
        imports = inventory['imports']
        blobs = {str(path.relative_to(ROOT)): (frozen / path.relative_to(ROOT)).read_bytes() for path in paths}
    else:
        if not a.dependency_root or not a.fallback_root:
            p.error('supply --source-root or both dependency/fallback roots')
        build = load('build', ROOT / 'app/b2_native/build.py')
        paths, imports = build.sources('app/b2_native/seasonal_probe.f90')
        owned = {'src/runtime/mod_b2_seasonal_coupled_interval.f90',
                 'src/adapter/mod_b2_zero_end_phase_throughflow.f90',
                 'app/b2_native/seasonal_probe.f90'}
        blobs = {}
        for path in paths:
            key = path.relative_to(ROOT)
            source = path if key.as_posix() in owned else a.dependency_root / key
            if not source.is_file():
                source = a.fallback_root / key
            blobs[str(key)] = source.read_bytes()
        frozen = out / 'input_snapshot'
        frozen.mkdir(exist_ok=True)
        for key, data in blobs.items():
            target = frozen / key
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.read_bytes() != data:
                raise RuntimeError('refuse overwriting an immutable proof source')
            target.write_bytes(data)
        (frozen / 'source_inventory.json').write_text(json.dumps({
            'paths': [str(path.relative_to(ROOT)) for path in paths], 'imports': imports}, indent=2))
    cases = {}
    for mode in ['zero-end-phase-flow', 'zero-end-phase-flow-cold', 'zero-end-phase-flow-frozen',
                 'zero-end-phase-flow-release']:
        result = runner.run(out, a.opt, 60, native_args=['60', mode],
                            source_overrides=blobs, source_closure=(paths, imports),
                            compile_timeout=a.compile_timeout)
        cases[mode] = result
        if result['returncode'] != 0:
            raise RuntimeError(mode + ': preserve native rejection and inspect its receipt')
    if len({json.dumps(r['source_sha256'], sort_keys=True) for r in cases.values()}) != 1:
        raise RuntimeError('proof cases compiled different source images')
    (out / 'zero_end_coupled_receipt.json').write_text(json.dumps({
        'qualification': 'EXPERIMENTAL_NOT_QUALIFIED',
        'scope': 'Native four-node laboratory full Richards/soil heat/atmosphere/root/phase trials; not a field/C1 trajectory',
        'frozen_source_root': str(frozen), 'cases': cases}, indent=2))


if __name__ == '__main__':
    main()
