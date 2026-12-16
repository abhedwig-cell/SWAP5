"""Original full-temperature response and OFF-route preservation on a real case.

Reuses immutable baseline objects; replaces only temperature/tridag with generated
sources in a NEW destination. The component observer wraps the REAL original
SoilTemperature call, queries the same frozen water/T0 candidate, and compares
the full resulting temperature vector. No manufactured column or profile FD.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from thermal_patch import generate


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


WRAPPER = '''
subroutine observe_original_temperature(task) bind(C,name="__wrap___mod_soiltemperature_MOD_soiltemperature")
  use iso_c_binding,only:c_int
  use MOD_SoilTemperature
  use MOD_grid,only:numnod
  use MOD_swap_base,only:swcalt
  use variables,only:theta,thetm1,dt
  implicit none
  integer(c_int),intent(in)::task
  interface
    subroutine original_temperature(task) bind(C,name="__real___mod_soiltemperature_MOD_soiltemperature")
      import c_int
      integer(c_int),intent(in)::task
    end subroutine
  end interface
  type(original_temperature_response_t)::response
  real(8)::candidate(numnod),g,g_affine,interface_c,alpha,beta,error
  integer::status
  integer,save::calls=0
  real(8),save::max_error=0d0,max_flux_error=0d0
  if(task/=2.or.swcalt==1)then
    call original_temperature(task)
    return
  endif
  ! B0 authoritative numeric temperature boundary and zero-flux bottom.
  if(swtopbhea/=1.or.swbotbhea/=1)stop 81
  call prepare_original_temperature_response(dt,thetm1(1:numnod),theta(1:numnod), &
       tsoil(1:numnod),1,tsoil(numnod),1d0,0d0,response,status)
  if(status/=0)stop 82
  call original_temperature(task)
  ! tetop was produced by the actual original native snow/air boundary body.
  call trial_original_temperature_response(response,tetop,candidate,g,interface_c,status)
  if(status/=0)stop 83
  error=maxval(abs(candidate-tsoil(1:numnod)))
  max_error=max(max_error,error)
  if(error>1d-11)stop 84
  call query_original_temperature_response(response,tetop,g_affine,status,alpha,beta)
  if(status/=0)stop 85
  max_flux_error=max(max_flux_error,abs(g-g_affine))
  if(abs(g-g_affine)>1d-9)stop 86
  calls=calls+1
  if(calls==1.or.mod(calls,1000)==0)then
    open(987,file='thermal_response_observer.txt',status='replace')
    write(987,*)calls,max_error,max_flux_error
    close(987)
  endif
end subroutine
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('baseline', type=Path)
    parser.add_argument('case', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--optimization', choices=['O0', 'O2'], default='O2')
    args = parser.parse_args()
    assert not args.out.exists(), 'New owned output only'
    args.out.mkdir(parents=True)
    original = args.baseline / 'gnu'
    build = json.loads((args.baseline / 'BUILD_OPERATIONAL.json').read_text())
    assert build['status'] == 'BUILT' and sha(Path(build['executable'])) == build['executable_sha256']
    compiler = build['compiler']
    environment = os.environ.copy()
    environment['PATH'] = str(Path(compiler).parent) + os.pathsep + environment['PATH']
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    generated = args.out / 'generated'
    patch = generate(original / 'source', generated)
    receipt = {'scope': 'NATIVE_ORIGINAL_FULL_TEMPERATURE_AND_OFF_ROUTE', 'patch': patch,
        'optimization': args.optimization, 'baseline_executable_sha256': build['executable_sha256'],
        'commands': [], 'status': 'BUILDING'}
    def save():
        (args.out / 'THERMAL_TEST.json').write_text(json.dumps(receipt, indent=2) + '\n')
    def run(command, cwd=None):
        receipt['commands'].append([str(x) for x in command]); save()
        result = subprocess.run(command, cwd=cwd or args.out, env=environment,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        if result.returncode not in (0, 100):
            raise RuntimeError((command, result.returncode, result.stderr.decode(errors='replace')[-6000:]))
        return result
    try:
        for name in ['temperature', 'tridag']:
            run([compiler, '-' + args.optimization, '-ffree-line-length-none', '-I', str(original),
                '-J', str(generated), '-c', str(generated / (name + '.f90')), '-o', str(generated / (name + '.o'))])
        objects = []
        # Preserve EXACT original link order, replacing only the two objects.
        for command in reversed(build['commands']):
            if '-o' in command and command[-1].endswith('.exe'):
                objects = [str(generated / Path(x).name) if Path(x).stem in ['temperature', 'tridag'] else x
                    for x in command[1:command.index('-o')]]
                break
        assert len(objects) == 216
        off = args.out / 'swap_thermal_off.exe'
        run([compiler, *objects, '-o', str(off)])
        wrapper = generated / 'thermal_observer.f90'; wrapper.write_text(WRAPPER, newline='\n')
        run([compiler, '-' + args.optimization, '-ffree-line-length-none', '-I', str(generated),
             '-I', str(original), '-J', str(generated), '-c', str(wrapper), '-o', str(generated / 'observer.o')])
        observed = args.out / 'swap_thermal_observed.exe'
        run([compiler, *objects, str(generated / 'observer.o'),
             '-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature', '-o', str(observed)])
        manifest = json.loads((args.case / 'input_manifest.json').read_text())
        assert all(sha(args.case / name) == digest for name, digest in manifest['input_sha256'].items())
        receipt['runs'] = {}
        baseline_csv = (args.case / 'result_output.csv').read_bytes()
        for name, exe in [('off', off), ('observed', observed)]:
            case = args.out / name; case.mkdir()
            for filename in manifest['input_sha256']:
                shutil.copyfile(args.case / filename, case / filename)
            started = time.monotonic()
            result = run([str(exe)], case)
            (case / 'stdout.txt').write_bytes(result.stdout)
            (case / 'stderr.txt').write_bytes(result.stderr)
            output = (case / 'result_output.csv').read_bytes()
            assert output == baseline_csv, name + ' original full1035 CSV changed'
            assert all(sha(case / n) == d for n, d in manifest['input_sha256'].items())
            receipt['runs'][name] = {'seconds': time.monotonic() - started,
                'executable_sha256': sha(exe), 'full1035_csv_byteexact': True,
                'output_sha256': hashlib.sha256(output).hexdigest()}
            if name == 'observed':
                receipt['runs'][name]['native_observer'] = (case / 'thermal_response_observer.txt').read_text().strip()
        receipt['status'] = 'PASS'
    except Exception as exc:
        receipt.update(status='FAILED', error=repr(exc))
        raise
    finally:
        save()
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
