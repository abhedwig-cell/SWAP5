"""Bounded real production probes; compile graph is not admission authority."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
STUB = 'tests/fsi/fsi04_real_headcalc_stubs.f90'
DRIVERS = {
    'legacy_optional': 'integration/architecture-modularity01/legacy_optional_probe.f90',
    'hydraulic': 'integration/architecture-modularity01/hydraulic_probe.f90',
    'macro': 'tests/fpm/test_ppa_wu05a8_fmr_macropore_trial.f90',
    'restart': 'tests/fpm/test_fpm08d7_restart_lifecycle.f90',
    'composition': 'tests/fpm/test_fpm08d7_transactional_runtime.f90',
    'surface_composition': 'integration/architecture-modularity01/surface_composition_probe.f90',
    'macro_switch': 'integration/architecture-modularity01/macro_switch_probe.f90',
    'macro_switch_supported': 'integration/architecture-modularity01/macro_switch_supported.f90',
    'private_poison': 'integration/architecture-modularity01/private_poison_probe.f90',
}
MODULE = re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)', re.I | re.M)
USE = re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)', re.I | re.M)
INTRINSIC = {'iso_fortran_env', 'iso_c_binding', 'ieee_arithmetic', 'ieee_exceptions', 'ieee_features', 'omp_lib'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--opt', choices=['O0', 'O2'], required=True)
    p.add_argument('--drivers', nargs='+', choices=list(DRIVERS), default=['hydraulic'])
    p.add_argument('--contract-source', type=Path)
    p.add_argument('--contract-ref')
    args = p.parse_args()
    out = args.output.resolve()
    assert ROOT != out and ROOT not in out.parents
    out.mkdir(parents=True, exist_ok=True)
    fc = shutil.which('gfortran')
    if not fc:
        raise RuntimeError('gfortran unavailable')
    flags = ['-' + args.opt, '-std=f2008', '-ffree-line-length-none', '-ffp-contract=off',
             '-fcheck=all', '-fbacktrace', '-ffpe-trap=invalid,zero,overflow', '-fopenmp',
             '-J' + str(out), '-I' + str(out)]
    report = {'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'compiler': fc, 'compiler_sha256': sha(fc),
              'compiler_version': subprocess.check_output([fc, '--version'], text=True),
              'flags': flags, 'optimization': args.opt, 'events': [], 'drivers': [],
              'fixture_scope': 'Explicit legacy module/link bridge, real production HeadCalc and typed providers. Not full immutable original donor SAVE observability.',
              'status': 'RUNNING'}
    contract_path = 'src/solver/mod_soil_water_solver_contract.f90'
    if args.contract_source or args.contract_ref:
        assert args.contract_source and args.contract_ref
        retained = subprocess.check_output(['git', 'show', args.contract_ref + ':' + contract_path], cwd=ROOT)
        assert args.contract_source.read_bytes() == retained
        report['contract_control'] = {'retained_ref': args.contract_ref, 'path': contract_path,
            'materialized_path': str(args.contract_source), 'git_blob': subprocess.check_output(
                ['git', 'rev-parse', args.contract_ref + ':' + contract_path], cwd=ROOT, text=True).strip(),
            'sha256': sha(args.contract_source), 'role': 'Actual old-contract causal control, not a relabelled original execution'}
    def compiled_path(path):
        return args.contract_source if args.contract_source and path == ROOT / contract_path else path
    def persist():
        (out / 'REPORT.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    def command(argv, label, timeout=60):
        start = time.monotonic()
        try:
            q = subprocess.run(list(map(str, argv)), cwd=out, capture_output=True, timeout=timeout,
                               env={**os.environ, 'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
            event = {'argv': list(map(str, argv)), 'returncode': q.returncode,
                     'stdout': q.stdout.decode(errors='replace'), 'stderr': q.stderr.decode(errors='replace'),
                     'seconds': time.monotonic() - start, 'censored': False}
        except subprocess.TimeoutExpired as e:
            event = {'argv': list(map(str, argv)), 'returncode': None,
                     'stdout': (e.stdout or b'').decode(errors='replace'), 'stderr': (e.stderr or b'').decode(errors='replace'),
                     'seconds': time.monotonic() - start, 'censored': True}
        event['label'] = label
        report['events'].append(event)
        persist()
        return event
    providers = {}
    # Existing D7 owner runners explicitly use this constant-name compatibility
    # module. It aliases the current owner; it supplies no physical algorithm.
    for path in sorted((ROOT / 'src').rglob('*.f90')) + [ROOT / STUB, ROOT / 'tests/fmr/mod_fmr04_fixed_top_provider.f90',
            ROOT / 'tests/fpm/mod_fpm08d7_optional_state_compat.f90']:
        for name in MODULE.findall(path.read_bytes().decode('utf-8', errors='replace')):
            key = name.lower()
            if key in providers and providers[key] != path:
                raise RuntimeError('Duplicate provider ' + key)
            providers[key] = path
    ordered, seen, active = [], set(), set()
    def visit(path):
        if path in seen:
            return
        if path in active:
            raise RuntimeError('Module cycle: ' + str(path))
        text = path.read_bytes().decode('utf-8', errors='replace')
        if re.search(r'^\s*(?:#|include\b|submodule\b)', text, re.I | re.M):
            raise RuntimeError('Undeclared include/preprocessor/submodule input: ' + str(path))
        active.add(path)
        for name in sorted(set(n.lower() for n in USE.findall(text)) - INTRINSIC):
            if name not in providers:
                raise RuntimeError('Missing module ' + name + ' for ' + str(path))
            if providers[name] != path:
                visit(providers[name])
        active.remove(path)
        seen.add(path)
        ordered.append(path)
    for driver in args.drivers:
        visit(ROOT / DRIVERS[driver])
    visit(ROOT / 'src/legacy/b1_10_port/headcalc.f90')
    objects = []
    driver_paths = {ROOT / DRIVERS[d] for d in args.drivers}
    shared = [path for path in ordered if path not in driver_paths]
    report['source_sha256'] = {p.relative_to(ROOT).as_posix(): sha(compiled_path(p)) for p in ordered}
    report['shared_source_count'] = len(shared)
    persist()
    for i, path in enumerate(shared):
        obj = out / (str(i).zfill(3) + '-' + path.stem + '.o')
        limit = 180 if path.name in ('mod_fmr_serialized_reference_backend.f90', 'mod_fmr_production_application_bootstrap.f90') else 30
        event = command([fc, *flags, '-c', compiled_path(path), '-o', obj], 'compile:' + path.name, limit)
        if event['returncode'] != 0:
            report['status'] = 'BUILD_FAILED'; persist()
            raise RuntimeError('Compile failed: ' + str(path) + '\n' + event['stderr'][-2400:])
        objects.append(obj)
    report['object_sha256'] = {p.name: sha(p) for p in objects}
    for driver in args.drivers:
        exe = out / (driver + ('.exe' if os.name == 'nt' else ''))
        rsp = out / (driver + '.rsp')
        rsp.write_text('\n'.join('"' + str(s).replace('\\', '/') + '"' for s in [*flags, ROOT / DRIVERS[driver], *objects, '-o', exe]), encoding='utf-8')
        event = command([fc, '@' + str(rsp)], 'link:' + driver, 60)
        if event['returncode'] != 0:
            report['status'] = 'LINK_FAILED'; persist()
            raise RuntimeError(event['stderr'][-2400:])
        modes = ['valid', 'invalid-duration', 'invalid-head'] if driver == 'hydraulic' else ['']
        for mode in modes:
            event = command([exe, *([mode] if mode else [])], 'native:' + driver + ':' + mode, 20)
            report['drivers'].append({'driver': driver, 'mode': mode, 'executable_sha256': sha(exe),
                                      'returncode': event['returncode'], 'censored': event['censored'],
                                      'stdout': event['stdout'], 'stderr': event['stderr'], 'seconds': event['seconds']})
            print(driver, mode, event['returncode'], event['stdout'][:240], flush=True)
    if any(sha(compiled_path(ROOT / path)) != digest for path, digest in report['source_sha256'].items()):
        raise RuntimeError('Source changed during experiment')
    report['status'] = 'ALL_PASS' if all(d['returncode'] == 0 for d in report['drivers']) else 'ACTUAL_FAILURES_RETAINED'
    persist()
    print(report['status'], 'shared_sources', len(shared), flush=True)


if __name__ == '__main__':
    main()
