"""Actual native phase control for two internal empty-endpoint drain channels.

Only the provider/driver are varied O0/O2; the retained connected native objects
remain O2. This does not claim whole-column O0 equivalence or field completion.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('out', type=Path)
    p.add_argument('--native-connected', type=Path, required=True)
    p.add_argument('--old-ref', default='07372e923c4')
    a = p.parse_args()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    native = a.native_connected.resolve()
    repo = Path(__file__).resolve().parents[3]
    provider = repo / 'app/operational_b2/mod_operational_b2_ground_callback.f90'
    driver = Path(__file__).with_name('ground_internal_drain_driver.f90')
    old = out / 'old_provider.f90'
    old.write_bytes(subprocess.check_output(['git', 'show', a.old_ref + ':' + provider.relative_to(repo).as_posix()], cwd=repo))
    objects = sorted(x for x in native.glob('*.o') if x.name.lower() not in
                     ('swap_main.o', 'mod_operational_b2_ground_callback.o'))
    assert len(objects) >= 215
    (out / 'objects.rsp').write_text('\n'.join('"' + x.as_posix() + '"' for x in objects))
    compiler = Path(r'C:\msys64\ucrt64\bin\gfortran.exe')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='1')
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    report = {'scope': 'NATIVE_COMPONENT_INTERNAL_DRAIN_NOT_FULL_FIELD', 'old_ref': a.old_ref,
              'old_provider_sha256': sha(old), 'new_provider_sha256': sha(provider),
              'driver_sha256': sha(driver), 'runner_sha256': sha(Path(__file__)),
              'compiler_sha256': sha(compiler),
              'linked_objects_sha256': {str(x): sha(x) for x in objects}, 'runs': []}
    for opt in ('O0', 'O2'):
        outputs = {}
        for variant, source in [('old', old), ('new', provider)]:
            folder = out / (opt + '-' + variant)
            folder.mkdir(exist_ok=True)
            for src, name in [(source, 'provider.o'), (driver, 'driver.o')]:
                cmd = [str(compiler), '-' + opt, '-fcheck=all', '-ffree-line-length-none',
                       '-I' + str(folder), '-I' + str(native), '-J' + str(folder), '-c', str(src), '-o', str(folder / name)]
                cp = subprocess.run(cmd, env=env, cwd=folder, capture_output=True, text=True)
                assert cp.returncode == 0, cp.stderr
            exe = folder / 'test.exe'
            cmd = [str(compiler), str(folder / 'provider.o'), str(folder / 'driver.o'),
                   '@' + str(out / 'objects.rsp'), '-o', str(exe)]
            cp = subprocess.run(cmd, env=env, cwd=folder, capture_output=True, text=True)
            assert cp.returncode == 0, cp.stderr
            cp = subprocess.run([str(exe), variant], env=env, cwd=folder, capture_output=True, text=True, timeout=30)
            (folder / 'stdout.txt').write_text(cp.stdout)
            (folder / 'stderr.txt').write_text(cp.stderr)
            assert cp.returncode == 0, cp.stderr
            rows = [line.split() for line in cp.stdout.splitlines() if line.split() and line.split()[0].isdigit()]
            assert len(rows) == 64
            outputs[variant] = rows
            report['runs'].append({'optimization': opt, 'variant': variant, 'returncode': cp.returncode,
                                   'executable_sha256': sha(exe), 'stdout_sha256': sha(folder / 'stdout.txt'),
                                   'native_rounding_drain_cases': sum(float(row[2]) > 0 for row in rows),
                                   'maximum_abs_native_mass_mm': max(abs(float(row[4])) for row in rows),
                                   'maximum_abs_native_energy_J_m2': max(abs(float(row[5])) for row in rows)})
        admitted = 0
        for before, after in zip(outputs['old'], outputs['new']):
            assert before[0] == after[0] and after[1] == 'T'
            # Native runoff, infiltration and both ledger values remain WORD exact.
            assert all(struct.pack('d', float(x)) == struct.pack('d', float(y)) for x, y in zip(before[2:], after[2:]))
            if before[1] == 'F':
                assert float(before[2]) > 0
                admitted += 1
        assert admitted > 0
        report['runs'][-1]['previously_refused_native_valid_cases'] = admitted
    (out / 'GROUND_INTERNAL_DRAIN_TEST.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'scope': report['scope'], 'runs': report['runs']}, indent=2))


if __name__ == '__main__':
    main()
