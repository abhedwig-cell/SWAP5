"""Focused actual E08 native composition; allocated external build directory required."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time


def run(output, opt):
    root = Path(__file__).resolve().parents[2]
    names = ['src/process/mod_linear_mixture_sensible_storage.f90',
             'src/solver/mod_reference_linear_solver.f90',
             'src/process/mod_soil_energy08.f90',
             'src/adapter/mod_b2_soil_heat_response.f90',
             'tests/b2-native/heat_caloric_driver.f90']
    sources = [root/n for n in names]
    output.mkdir(parents=True, exist_ok=True)
    exe = output/'heat_caloric.exe'
    command = ['gfortran', '-'+opt, '-std=f2008', '-ffree-line-length-none',
               '-fcheck=all', '-ffpe-trap=invalid,zero,overflow', *map(str,sources), '-o',str(exe)]
    start = time.perf_counter()
    subprocess.run(command, cwd=output, check=True, capture_output=True, text=True)
    compile_s = time.perf_counter()-start
    start = time.perf_counter()
    native = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
    words = native.stdout.split()
    assert words[0] == 'PASS' and int(words[1]) == 36
    result = dict(status='PASS', qualification='EXPERIMENTAL_NOT_QUALIFIED',
                  optimization=opt, checks=int(words[1]),
                  max_independent_energy_residual_j_cm2=float(words[2]),
                  max_affine_flux_discrepancy_w_m2=float(words[3]),
                  compile_link_seconds=compile_s, native_seconds=time.perf_counter()-start,
                  compile_command=command,
                  source_sha256={n:hashlib.sha256(s.read_bytes()).hexdigest() for n,s in zip(names,sources)})
    (output/'heat-caloric-result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--optimization', choices=['O0','O2'], required=True)
    a = p.parse_args()
    run(a.output.resolve(), a.optimization)
