"""Selective paired native component proof; no field/native-kernel jobs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

import wet_dry_saturated_retry_patch as patch
from wet_mixed_current_seed_run import CAPTURE


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--opts', nargs='+', default=['O0', 'O2'])
    ap.add_argument('--reuse-dependencies', action='store_true')
    a = ap.parse_args()
    root = a.output.resolve()
    root.mkdir(exist_ok=True)
    app = Path(__file__).resolve().parent
    b = json.loads((a.base / 'BUILD_OPERATIONAL.json').read_text())
    names = {p.name: p for f in ['b2_sources', 'operational_sources'] for p in (a.base / f).glob('*.f90')}
    excluded = {'native_dispatch.f90', 'native_daily_dispatch.f90', 'mod_operational_b2_boundary.f90', 'mod_operational_b2_snow.f90'}
    order = [Path(c[c.index('-c') + 1]).name for c in b['commands'] if '-c' in c]
    order = [n for n in order if n in names and n not in excluded]
    compiler = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    env = os.environ.copy()
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    report = {'scope': 'COMPONENT_NOT_FIELD_GO', 'base_source_ref': b['source_ref'],
              'base_receipt_sha256': sha(a.base / 'BUILD_OPERATIONAL.json'), 'variants': {},
              'inputs': {p.name: sha(p) for p in [Path(__file__), Path(patch.__file__), app / 'wet_dry_saturated_retry_driver.f90']}}
    for opt in a.opts:
        d = root / opt
        d.mkdir(exist_ok=True)
        src = d / 'source'
        src.mkdir(exist_ok=True)
        for n in order:
            shutil.copyfile(names[n], src / n)
        flags = ['-' + opt, '-std=f2008', '-ffree-line-length-none', '-ffp-contract=off', '-fcheck=all', '-ffpe-trap=invalid,zero,overflow']
        def run(cmd, label, timeout=300):
            cp = subprocess.run(cmd, cwd=d, capture_output=True, timeout=timeout, env=env)
            (d / (label + '.stdout')).write_bytes(cp.stdout)
            (d / (label + '.stderr')).write_bytes(cp.stderr)
            cp.check_returncode()
        if not a.reuse_dependencies:
            run([str(compiler), *flags, '-c', *[str(src / n) for n in order]], 'dependencies')
        objects = [str(d / (Path(n).stem + '.o')) for n in order]
        text = (app / 'tests/ground_one_newton_driver.f90').read_text()
        text = text.replace(' p%phase%available=.true.', " open(91,file='physical.dat',access='stream',form='unformatted',status='replace')\n p%phase%available=.true.", 1)
        text = '\n'.join(line + ('\n call capture(y,ground,canopy)' if 'call trial_operational_ground_one_newton(' in line else '') for line in text.splitlines()) + '\n'
        text = text.replace('end program', ' close(91)\ncontains\n' + CAPTURE + '\nend program', 1)
        driver = src / 'normal.f90'
        driver.write_text(text)
        if not a.reuse_dependencies:
            run([str(compiler), *flags, str(driver), *objects, '-o', str(d / 'reference.exe')], 'reference-link')
        unchanged = {n: sha(d / (Path(n).stem + '.o')) for n in order if n != 'mod_b2_shared_surface_energy.f90'}
        run([str(d / 'reference.exe')], 'reference', 60)
        ref = sha(d / 'physical.dat')
        shared = src / 'mod_b2_shared_surface_energy.f90'
        before = shared.read_text()
        patch.patch_shared(shared)
        production_sha = sha(shared)
        t = shared.read_text()
        at = t.index('contains\n', t.index('module mod_b2_shared_surface_energy\n'))
        shared.write_text(t[:at] + ' public::retry_current_wet_dry_sat_graph\n' + t[at:])
        run([str(compiler), *flags, '-c', str(shared)], 'candidate-shared')
        run([str(compiler), *flags, str(driver), *objects, '-o', str(d / 'candidate.exe')], 'candidate-link')
        run([str(d / 'candidate.exe')], 'candidate', 60)
        assert ref == sha(d / 'physical.dat'), 'ordinary physical payload changed'
        actual = src / 'wet_dry_saturated_retry_driver.f90'
        shutil.copyfile(app / actual.name, actual)
        run([str(compiler), *flags, str(actual), *objects, '-o', str(d / 'actual.exe')], 'actual-link')
        run([str(d / 'actual.exe')], 'actual', 60)
        assert unchanged == {n: sha(d / (Path(n).stem + '.o')) for n in unchanged}
        report['variants'][opt] = {'physical_sha256': ref, 'physical_byteexact': True,
                                   'source_count': len(order), 'production_shared_sha256': production_sha,
                                   'actual_stdout_sha256': sha(d / 'actual.stdout'),
                                   'reused_dependency_objects': len(unchanged) if a.reuse_dependencies else 0,
                                   'dependency_object_sha256': unchanged}
    report['status'] = 'PASS'
    (root / 'RECEIPT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'receipt': str(root / 'RECEIPT.json')}))


if __name__ == '__main__':
    main()
