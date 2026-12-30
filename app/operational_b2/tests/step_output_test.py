"""Lossless native accepted-step I/O control on the current filesystem."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    a = parser.parse_args()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parents[1]
    files = [source / 'mod_operational_b2_step_output.f90', source / 'tests/step_output_driver.f90']
    compiler = Path(r'C:\msys64\ucrt64\bin\gfortran.exe')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    report = {'scope': 'NATIVE_IO_ONLY_NOT_MODEL_PHYSICS_OR_FIELD_THROUGHPUT',
              'compiler_sha256': sha(compiler), 'runner_sha256': sha(Path(__file__)),
              'source_sha256': {str(p): sha(p) for p in files}, 'runs': []}
    for opt in ('O0', 'O2'):
        build = out / opt
        build.mkdir(exist_ok=True)
        exe = build / 'test.exe'
        cp = subprocess.run([str(compiler), '-' + opt, '-fcheck=all', '-ffree-line-length-none',
                             '-J' + str(build), '-I' + str(build), *map(str, files), '-o', str(exe)],
                            cwd=build, env=env, capture_output=True, text=True)
        assert cp.returncode == 0, cp.stderr
        checksums = set()
        for mode in ('old', 'new', 'fatal'):
            case = build / mode
            case.mkdir(exist_ok=False)
            cp = subprocess.run([str(exe), mode], cwd=case, env=env, capture_output=True, text=True, timeout=30)
            expected = 1 if mode == 'fatal' else 0
            assert cp.returncode == expected, cp.stderr
            path = case / 'rows.csv'
            assert len(path.read_bytes().splitlines()) == 10001
            assert not (case / 'duplicate.csv').exists()
            checksum = sha(path)
            checksums.add(checksum)
            report['runs'].append({'optimization': opt, 'mode': mode, 'returncode': cp.returncode,
                                   'stdout': cp.stdout, 'executable_sha256': sha(exe),
                                   'rows': 10001, 'bytes': path.stat().st_size, 'output_sha256': checksum})
        assert len(checksums) == 1, 'accepted row bytes changed or buffered terminal rows lost'
    (out / 'STEP_OUTPUT_TEST.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'scope': report['scope'], 'runs': report['runs']}, indent=2))


if __name__ == '__main__':
    main()
