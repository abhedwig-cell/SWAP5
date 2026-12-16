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
  use atmosphere_interface,only:tav
  use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
  implicit none
  integer(c_int),intent(in)::task
  interface
    subroutine original_temperature(task) bind(C,name="__real___mod_soiltemperature_MOD_soiltemperature")
      import c_int
      integer(c_int),intent(in)::task
    end subroutine
  end interface
  type(original_temperature_response_t)::response
  real(8)::candidate(numnod),g,g_affine,interface_c,alpha,beta,error,saved(numnod)
  logical,parameter::replace_native=.false.
  integer::status
  integer,save::calls=0
  real(8),save::max_error=0d0,max_flux_error=0d0
  if(task/=2.or.swcalt==1)then
    call original_temperature(task)
    return
  endif
  ! B0 authoritative numeric temperature boundary and zero-flux bottom.
  if(swtopbhea/=1.or.swbotbhea/=1)stop 81
  call prepare_current_original_temperature_response(dt,thetm1(1:numnod),theta(1:numnod), &
       tsoil(1:numnod),response,status)
  if(status/=0)stop 82
  if(replace_native)then
    if(calls==0)then
      saved=tsoil(1:numnod)
      call commit_original_temperature_response(response,ieee_value(0d0,ieee_quiet_nan),status)
      if(status==0.or.any(tsoil(1:numnod)/=saved))stop 87
    endif
    call commit_original_temperature_response(response,tav,status)
    if(status/=0)stop 88
    if(calls==0)then
      saved=tsoil(1:numnod)
      call commit_original_temperature_response(response,tav,status)
      if(status==0.or.any(tsoil(1:numnod)/=saved))stop 89
    endif
  else
    call original_temperature(task)
  endif
  ! tetop was produced by the actual original native snow/air boundary body.
  call trial_original_temperature_response(response,tav,candidate,g,interface_c,status)
  if(status/=0)stop 83
  error=maxval(abs(candidate-tsoil(1:numnod)))
  max_error=max(max_error,error)
  if(error>1d-11.or.interface_c/=tetop)stop 84
  call query_original_temperature_response(response,tav,g_affine,status,alpha,beta)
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
        variants = [('off', off)]
        for mode, replace in [('observed', False), ('committed', True)]:
            wrapper = generated / ('thermal_' + mode + '.f90')
            wrapper.write_text(WRAPPER.replace('replace_native=.false.',
                'replace_native=.true.' if replace else 'replace_native=.false.'), newline='\n')
            obj = generated / (mode + '.o')
            run([compiler, '-' + args.optimization, '-ffree-line-length-none', '-I', str(generated),
                 '-I', str(original), '-J', str(generated), '-c', str(wrapper), '-o', str(obj)])
            observed = args.out / ('swap_thermal_' + mode + '.exe')
            run([compiler, *objects, str(obj),
                 '-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature', '-o', str(observed)])
            variants.append((mode, observed))
        manifest = json.loads((args.case / 'input_manifest.json').read_text())
        assert all(sha(args.case / name) == digest for name, digest in manifest['input_sha256'].items())
        receipt['runs'] = {}
        baseline_csv = (args.case / 'result_output.csv').read_bytes()
        for name, exe in variants:
            case = args.out / name; case.mkdir()
            for filename in manifest['input_sha256']:
                shutil.copyfile(args.case / filename, case / filename)
            started = time.monotonic()
            result = run([str(exe)], case)
            (case / 'stdout.txt').write_bytes(result.stdout)
            (case / 'stderr.txt').write_bytes(result.stderr)
            output = (case / 'result_output.csv').read_bytes()
            def physical_csv(data):
                return b'\n'.join(line for line in data.splitlines() if not line.startswith(b'* Generated at:'))
            assert physical_csv(output) == physical_csv(baseline_csv), name + ' original full1035 CSV changed'
            assert all(sha(case / n) == d for n, d in manifest['input_sha256'].items())
            receipt['runs'][name] = {'seconds': time.monotonic() - started,
                'executable_sha256': sha(exe), 'full1035_csv_exact_except_generation_timestamp': True,
                'output_sha256': hashlib.sha256(output).hexdigest()}
            if name != 'off':
                receipt['runs'][name]['native_observer'] = (case / 'thermal_response_observer.txt').read_text().strip()
        receipt['status'] = 'PASS'
    except Exception as exc:
        receipt.update(status='FAILED', error=repr(exc))
        raise
    finally:
        save()
    print(json.dumps({k:v for k,v in receipt.items() if k != 'commands'}, indent=2))


if __name__ == '__main__':
    main()
