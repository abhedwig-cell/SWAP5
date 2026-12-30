"""Compile the actual opt-in native canopy interface; independent mass/semigroup checks.

Output must be an allocated task build directory. No repository-local products.
Only this new isolated process is selected: no production dispatch is modified.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import time


def run(output, optimization):
    root = Path(__file__).resolve().parents[2]
    output.mkdir(parents=True, exist_ok=True)
    sources = [root / 'src/process/mod_b2_canopy_interval.f90',
               root / 'tests/b2-native/canopy_driver.f90']
    exe = output / 'canopy.exe'
    command = ['gfortran', f'-{optimization}', '-std=f2008', '-Wall', '-Wextra',
               '-fcheck=all', '-ffpe-trap=invalid,zero,overflow',
               *map(str, sources), '-o', str(exe)]
    started = time.perf_counter()
    subprocess.run(command, cwd=output, check=True, capture_output=True, text=True)
    compile_s = time.perf_counter() - started

    def evaluate(cases):
        text = '\n'.join(' '.join(map(str, c)) for c in cases) + '\n'
        raw = subprocess.run([str(exe)], input=text, capture_output=True, text=True, check=True)
        rows = [list(map(float, s.split())) for s in raw.stdout.splitlines()]
        assert len(rows) == len(cases)
        return rows

    cases = [(s, r, d, 1.) for s, r, d in itertools.product(
        [0., .1, .9, 1.], [0., 1e-14, .2, 1., 5.],
        [-2., -.01, 0., 1e-14, .1, 1., 10., 1e6])]
    started = time.perf_counter()
    direct = evaluate(cases)
    maximum_mass = 0.
    for (s, r, d, cap), row in zip(cases, direct):
        status, f, end, ev, dew, over = row
        assert status == 0 and 0 <= f <= 1 and 0 <= end <= cap
        error = abs(s + r + dew - ev - over - end)
        maximum_mass = max(maximum_mass, error)
        assert error < 1e-9
        assert min(ev, dew, over) >= 0
        if d == 0:
            assert abs(end - min(cap, s + r)) < 1e-12
        if d > 0 and r == 0:
            assert abs(end - s * __import__('math').exp(-d / cap)) < 1e-12
        if d < 0:
            assert f == 1 and dew == -d
    # Exact constant-rate composition: not an independent copied formula.
    current = [c[0] for c in cases]
    totals = [[0., 0., 0.] for c in cases]
    for _ in range(16):
        split = [(s, c[1]/16, c[2]/16, c[3]) for s, c in zip(current, cases)]
        rows = evaluate(split)
        for i, row in enumerate(rows):
            assert row[0] == 0
            current[i] = row[2]
            for j in range(3):
                totals[i][j] += row[3+j]
    maximum_split = 0.
    for end, total, full in zip(current, totals, direct):
        errors = [abs(end-full[2])] + [abs(a-b) for a,b in zip(total,full[3:])]
        maximum_split = max(maximum_split, *errors)
        assert max(errors) < 1e-9
    bad = [(-.1, 0., 0., 1.), (1.1, 0., 0., 1.), (0., -1., 0., 1.),
           (0., 0., 0., 0.), (0., 0., 0., -1.)]
    assert all(r[0] == 1 and r[1:] == [0.]*5 for r in evaluate(bad))
    # A rejected invalid trial between two valid retries cannot alter the result.
    retry = evaluate([cases[53], bad[0], cases[53]])
    assert retry[0] == retry[2] == direct[53]
    result = dict(status='PASS', qualification='EXPERIMENTAL_NOT_QUALIFIED',
                  optimization=optimization, cases=len(cases), invalid=len(bad),
                  subdivisions=16, max_mass_residual_mm=maximum_mass,
                  max_semigroup_difference_mm=maximum_split,
                  compile_link_seconds=compile_s, native_validation_seconds=time.perf_counter()-started,
                  compile_command=command,
                  source_sha256={str(s.relative_to(root)): hashlib.sha256(s.read_bytes()).hexdigest()
                                 for s in sources})
    (output/'canopy-result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--optimization', choices=['O0','O2'], required=True)
    a = p.parse_args()
    run(a.output.resolve(), a.optimization)
