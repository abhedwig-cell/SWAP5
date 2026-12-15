"""Link a fresh real driver using source- and object-verified owned build inputs."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import time

R = Path(__file__).resolve().parents[2]


def H(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', type=Path, required=True)
    p.add_argument('--driver', default='integration/architecture-modularity01/macro_switch_probe.f90')
    p.add_argument('--name', default='macro_switch')
    p.add_argument('--context-update', action='store_true')
    p.add_argument('--args', nargs='*', default=[])
    p.add_argument('--update-directory', default='geometry-guard')
    a = p.parse_args()
    out = a.build.resolve()
    report = json.loads((out / 'REPORT.json').read_text())
    source = R / a.driver
    objects = [out / name for name in report['object_sha256']]
    assert all(H(p) == report['object_sha256'][p.name] for p in objects)
    assert H(report['compiler']) == report['compiler_sha256']
    changed = {p for p, digest in report['source_sha256'].items() if H(R / p) != digest}
    if a.context_update:
        update = json.loads((out / a.update_directory / 'RESULT.json').read_text())
        assert changed == set(update['source_changes'])
        for path, meta in update['source_changes'].items():
            assert H(R / path) == meta['sha256']
            replacement = Path(meta['object'])
            assert H(replacement) == meta['object_sha256']
            objects = [replacement if p.name.endswith('-' + Path(path).stem + '.o') else p for p in objects]
        assert (out / a.update_directory / 'mod_reference_richards_legacy_binding.mod').read_bytes() == (out / 'mod_reference_richards_legacy_binding.mod').read_bytes()
    else:
        assert not changed
    exe = out / (a.name + ('.exe' if os.name == 'nt' else ''))
    rsp = out / (a.name + '.rsp')
    # Existing strict source analysis supplies only genuinely additional
    # providers. Reused modules/objects remain bound to the original build.
    spec = importlib.util.spec_from_file_location('arch_deps', R / 'tests/support/augment_bartholomeus_backend_sources.py')
    deps = importlib.util.module_from_spec(spec); spec.loader.exec_module(deps)
    ordered, _ = deps.strict_closure(R, [a.driver], ['tests/fsi/fsi04_real_headcalc_stubs.f90',
        'tests/fmr/mod_fmr04_fixed_top_provider.f90', 'tests/fpm/mod_fpm08d7_optional_state_compat.f90', a.driver])
    known = set(report['source_sha256'])
    extra = [path for path in ordered if path != source and path.relative_to(R).as_posix() not in known]
    def command(argv, limit):
        start = time.monotonic()
        q = subprocess.run(argv, cwd=out, capture_output=True, timeout=limit,
                           env={**os.environ, 'OMP_NUM_THREADS': '1'})
        return {'argv': argv, 'returncode': q.returncode, 'seconds': time.monotonic() - start,
                'stdout': q.stdout.decode(errors='replace'), 'stderr': q.stderr.decode(errors='replace')}
    extra_events = []
    for i, path in enumerate(extra):
        obj = out / ('extra-' + a.name + '-' + str(i) + '.o')
        event = command([report['compiler'], *report['flags'], '-c', str(path), '-o', str(obj)], 30)
        extra_events.append({'path': path.relative_to(R).as_posix(), 'source_sha256': H(path), 'command': event})
        assert event['returncode'] == 0, event['stderr']
        objects.append(obj)
    rsp.write_text('\n'.join('"' + str(x).replace('\\', '/') + '"' for x in
                            [*report['flags'], source, *objects, '-o', exe]), encoding='utf-8')
    link = command([report['compiler'], '@' + str(rsp)], 60)
    run = command([str(exe), *a.args], 20) if link['returncode'] == 0 else None
    result = {'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip(),
              'driver': a.driver, 'driver_source_sha256': H(source), 'optimization': report['optimization'],
              'source_dependencies_rechecked': report['source_sha256'],
              'object_dependencies_rechecked': report['object_sha256'],
              'module_images_observed_at_link': {p.name: H(p) for p in out.glob('*.mod')},
              'compiler_sha256': H(report['compiler']), 'flags': report['flags'], 'link': link, 'run': run,
              'executable_sha256': H(exe) if exe.exists() else None,
              'compiled_modules_reused': len(objects) - len(extra), 'additional_compiles': extra_events,
              'context_update_used': a.context_update, 'new_model_run_not_inherited': True}
    (out / ('ADDITIONAL_' + a.name + '.json')).write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'link': link['returncode'], 'stderr': link['stderr'][-1200:],
                      'run': None if run is None else {**run, 'stdout': run['stdout'][-450:], 'stderr': run['stderr'][-900:]}}))


if __name__ == '__main__':
    main()
