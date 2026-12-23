"""Same frozen dependency closure, source/default recovery preservation controls."""
import argparse
import json
import subprocess
import time
from pathlib import Path
from pre_pool_recovery_run import ROOT, load


def main():
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--opt', choices=['O0', 'O2'], required=True)
    p.add_argument('--dependency-root', type=Path, required=True)
    p.add_argument('--reference', type=Path, required=True)
    p.add_argument('--source-ref', default='4d4d37236f7')
    p.add_argument('--candidate-ref')
    p.add_argument('--compile-timeout', type=float, default=180)
    a = p.parse_args()
    build = load('native_build', ROOT / 'app/b2_native/build.py')
    runner = load('seasonal_run', ROOT / 'tests/b2-native/seasonal_run.py')
    paths, imports = build.sources('app/b2_native/seasonal_probe.f90')
    runtime = 'src/runtime/mod_b2_seasonal_coupled_interval.f90'
    probe = 'app/b2_native/seasonal_probe.f90'
    frozen_runtime = (subprocess.check_output(['git', 'show', a.candidate_ref + ':' + runtime], cwd=ROOT)
                      if a.candidate_ref else (ROOT / runtime).read_bytes())
    overrides = {}
    for path in paths:
        key = path.relative_to(ROOT).as_posix()
        donor = a.dependency_root / key
        if key != runtime and donor.is_file():
            overrides[key] = donor.read_bytes()
        elif key != runtime:
            overrides[key] = path.read_bytes()
    def git_bytes(key):
        return subprocess.check_output(['git', 'show', a.source_ref + ':' + key], cwd=ROOT)
    overrides[probe] = git_bytes(probe)
    reference = json.loads(a.reference.read_text())
    cases = reference.get('controls', reference.get('cases'))
    rows = {label: {} for label in cases}
    for mode in ('before', 'after'):
        selected = {**overrides, runtime: git_bytes(runtime) if mode == 'before' else frozen_runtime}
        for label, item in cases.items():
            args = item['argv'][1:]
            rows[label][mode] = runner.run(a.output.resolve(), a.opt, float(args[0]),
                                           native_args=args, source_overrides=selected,
                                           source_closure=(paths, imports), compile_timeout=a.compile_timeout)
    for label, pair in rows.items():
        before, after = pair['before'], pair['after']
        def words(value):
            return [x.rstrip() for x in value.splitlines()
                    if not x.strip().startswith('SURFACE_NUMERICAL_METRICS')]
        assert before['returncode'] == after['returncode'], label
        assert words(before['stdout']) == words(after['stdout']), label
    for mode in ('before', 'after'):
        first = next(iter(rows.values()))[mode]['source_sha256']
        assert all(pair[mode]['source_sha256'] == first for pair in rows.values())
    target = a.output / ('pre_pool_preservation_' + str(time.time_ns()) + '.json')
    target.write_text(json.dumps({'status': 'PASS_SCIENTIFIC_WORD_EXACT',
        'qualification': 'EXPERIMENTAL_NOT_QUALIFIED', 'opt': a.opt,
        'reference_source': a.source_ref, 'candidate_source': a.candidate_ref, 'cases': rows}, indent=2))
    print(target)


if __name__ == '__main__':
    main()
