"""One body-only binding update; exact module-interface reuse, fresh real runs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

R = Path(__file__).resolve().parents[2]
CHANGED = {'src/adapter/mod_reference_richards_legacy_binding.f90', 'src/legacy/b1_10_port/headcalc.f90'}


def H(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', type=Path, required=True)
    p.add_argument('--name', default='geometry-guard')
    p.add_argument('--changed-source', action='append')
    p.add_argument('--receipt-gates', action='store_true')
    a = p.parse_args()
    old = a.build.resolve()
    base = json.loads((old / 'REPORT.json').read_text())
    changed = set(a.changed_source) if a.changed_source else CHANGED
    assert {path for path, digest in base['source_sha256'].items() if H(R / path) != digest} == changed
    assert H(base['compiler']) == base['compiler_sha256']
    assert subprocess.check_output([base['compiler'], '--version'], text=True) == base['compiler_version']
    assert '-flto' not in base['flags']
    objects = [old / name for name in base['object_sha256']]
    assert all(H(p) == base['object_sha256'][p.name] for p in objects)
    out = old / a.name
    out.mkdir(exist_ok=False)
    flags = [x for x in base['flags'] if not x.startswith(('-J', '-I'))] + ['-I' + str(old), '-J' + str(out)]
    events = []
    def command(argv, limit):
        start = time.monotonic()
        q = subprocess.run(list(map(str, argv)), cwd=out, capture_output=True, timeout=limit,
                           env={**os.environ, 'OMP_NUM_THREADS': '1'})
        e = {'argv': list(map(str, argv)), 'returncode': q.returncode, 'seconds': time.monotonic() - start,
             'stdout': q.stdout.decode(errors='replace'), 'stderr': q.stderr.decode(errors='replace')}
        events.append(e)
        return e
    replacements = {}
    for path in sorted(changed):
        updated = out / (Path(path).stem + '.o')
        e = command([base['compiler'], *flags, '-c', R / path, '-o', updated], 30)
        assert e['returncode'] == 0, e['stderr']
        replacements[path] = updated
    new_mod = out / 'mod_reference_richards_legacy_binding.mod'
    old_mod = old / new_mod.name
    if new_mod.exists():
        assert new_mod.read_bytes() == old_mod.read_bytes(), 'Changed module interface: full dependent rebuild required'
    module_images = {}
    for module in out.glob('*.mod'):
        assert module.read_bytes() == (old / module.name).read_bytes(), ('Changed dependent interface', module.name)
        module_images[module.name] = H(module)
    linked_objects = []
    for obj in objects:
        found = [replacement for path, replacement in replacements.items() if obj.name.endswith('-' + Path(path).stem + '.o')]
        linked_objects.append(found[0] if found else obj)
    assert sum(p in replacements.values() for p in linked_objects) == len(changed)
    drivers = {
        'hydraulic': 'integration/architecture-modularity01/hydraulic_probe.f90',
        'private_poison': 'integration/architecture-modularity01/private_poison_probe.f90',
        'macro_switch': 'integration/architecture-modularity01/macro_switch_supported.f90',
        'macro': 'tests/fpm/test_ppa_wu05a8_fmr_macropore_trial.f90',
        'restart': 'tests/fpm/test_fpm08d7_restart_lifecycle.f90',
    }
    if a.receipt_gates:
        drivers.update(surface='integration/architecture-modularity01/surface_composition_probe.f90',
                       legacy_optional='integration/architecture-modularity01/legacy_optional_probe.f90',
                       physical_receipt='integration/architecture-modularity01/physical_receipt_probe.f90',
                       receipt_shortcut='integration/architecture-modularity01/receipt_shortcut_probe.f90')
    runs = []
    for name, path in drivers.items():
        exe = out / (name + '.exe' if os.name == 'nt' else name)
        rsp = out / (name + '.rsp')
        rsp.write_text('\n'.join('"' + str(x).replace('\\', '/') + '"' for x in
                                [*flags, R / path, *linked_objects, '-o', exe]), encoding='utf-8')
        e = command([base['compiler'], '@' + str(rsp)], 60)
        assert e['returncode'] == 0, e['stderr']
        modes = ['valid', 'invalid-duration', 'invalid-head'] if name == 'hydraulic' else ['']
        for mode in modes:
            run = command([exe, *([mode] if mode else [])], 20)
            runs.append({'driver': name, 'mode': mode, 'driver_path': path, 'driver_sha256': H(R / path),
                         'executable_sha256': H(exe), **run})
            print(name, mode, run['returncode'], run['stdout'][-180:], flush=True)
    report = {'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip(),
              'parent_build_report_sha256': H(old / 'REPORT.json'), 'optimization': base['optimization'],
              'compiler_sha256': H(base['compiler']), 'source_changes': {path: {'sha256': H(R / path), 'object': str(obj), 'object_sha256': H(obj)} for path, obj in replacements.items()},
              'module_interface_byte_exact': True, 'module_interface_sha256': H(new_mod) if new_mod.exists() else None,
              'all_produced_module_interfaces_byte_exact': module_images,
              'source_dependencies_rechecked': base['source_sha256'],
              'object_dependencies_rechecked': base['object_sha256'],
              'unchanged_module_compiles_avoided': len(objects) - len(changed),
              'avoided_wall_seconds': 'UNKNOWN; no speculative counterfactual timing claim',
              'events': events, 'runs': runs, 'result': 'ALL_PASS' if all(r['returncode'] == 0 for r in runs) else 'FAILED'}
    (out / 'RESULT.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(report['result'], flush=True)


if __name__ == '__main__':
    main()
