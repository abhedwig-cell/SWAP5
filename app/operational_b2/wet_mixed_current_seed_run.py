"""Frozen component proof; no field run or original-kernel invocation."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess

import wet_mixed_current_seed_patch as patch


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


CAPTURE = '''
 subroutine capture(v,g,c)
  type(b2_surface_result_t),intent(in)::v
  type(b2_phase_pool_result_t),intent(in)::g
  type(b2_phase_canopy_result_t),intent(in)::c
  write(91)v%produced,v%status
  if(.not.v%produced)return
  write(91)v%temperature,v%node_q,v%residual,v%component_rn_w_m2,v%component_h_w_m2,v%vapor_surface_w_m2
  write(91)v%soil_mm,v%interception_mm,v%dew_mm,v%transpiration_mm,v%potential_transpiration_mm, &
   v%reference_vapor_mm,v%condensate_air_mm,v%g,v%root_liquid_w_m2,v%vapor_air_w_m2
  write(91)v%root_sink_cm_day
  write(91)g%candidate%water%liquid,g%candidate%water%ice,g%candidate%water%temperature,g%candidate%snow_ice, &
   g%runoff,g%infiltration,g%pond_liquid,g%swe,g%resistance_m2_k_w
  write(91)g%caloric%m0,g%caloric%m1,g%caloric%source_in,g%caloric%source_out,g%caloric%source_t,g%caloric%heat
  write(91)c%phase%candidate%water%liquid,c%phase%candidate%water%ice,c%phase%candidate%water%temperature, &
   c%phase%candidate%snow_ice,c%liquid_throughfall,c%ice_throughfall,c%snow_ice_throughfall
  write(91)c%phase%caloric%m0,c%phase%caloric%m1,c%phase%caloric%source_in,c%phase%caloric%source_out, &
   c%phase%caloric%source_t,c%phase%caloric%heat
 end subroutine
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    app = Path(__file__).resolve().parent
    root = a.output.resolve()
    root.mkdir(exist_ok=True)
    build = json.loads((a.base / 'BUILD_OPERATIONAL.json').read_text())
    names = {p.name: p for folder in ['b2_sources', 'operational_sources'] for p in (a.base / folder).glob('*.f90')}
    excluded = {'native_dispatch.f90', 'native_daily_dispatch.f90', 'mod_operational_b2_boundary.f90', 'mod_operational_b2_snow.f90'}
    order = []
    for cmd in build['commands']:
        if '-c' in cmd:
            name = Path(cmd[cmd.index('-c') + 1]).name
            if name in names and name not in excluded:
                order.append(name)
    compiler = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    env = os.environ.copy()
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    report = {'scope': 'NATIVE_COMPONENT_NOT_FIELD_GO', 'base_source_ref': build['source_ref'],
              'base_receipt_sha256': sha(a.base / 'BUILD_OPERATIONAL.json'), 'compiler_sha256': sha(compiler),
              'inputs': {p.name: sha(p) for p in [Path(__file__), Path(patch.__file__), app / 'wet_mixed_current_seed_driver.f90']},
              'variants': {}, 'limitation': 'Actual finite Wet stock and current coordinates; manufactured fixed transfer/heat forcing, not an exact full-field request receipt.'}
    for opt in ['O0', 'O2']:
        report['variants'][opt] = {}
        for enabled in [False, True]:
            label = 'candidate' if enabled else 'reference'
            d = root / (opt + '-' + label)
            d.mkdir(exist_ok=True)
            src = d / 'source'
            src.mkdir(exist_ok=True)
            for name in order:
                shutil.copyfile(names[name], src / name)
            shared = src / 'mod_b2_shared_surface_energy.f90'
            if enabled:
                if " subroutine retry_current_wet_mixed_chart(" in shared.read_text():
                    patch.upgrade_shared(shared)
                else:
                    patch.patch_shared(shared)
            if enabled:
                # Visibility and observation assertions only, never physics.
                text = shared.read_text()
                at = text.index('contains\n', text.index('module mod_b2_shared_surface_energy\n'))
                text = text[:at] + ' public::retry_current_wet_mixed_chart,retry_current_wet_dry_graph\n integer,public,save::test_mixed_children=0,test_dry_children=0\n' + text[at:]
                marker = '  ! ONLY numerical coordinate1 changes.'
                text = text.replace(marker, '  if(request%operational_current_wet_mixed_retry)error stop "child loopguard true"\n  test_mixed_children=test_mixed_children+1\n' + marker, 1)
                marker='  call trial_b2_shared_surface(request,candidate,initial_guess=seed, &'
                assert text.count(marker)==1
                text=text.replace(marker,'  test_dry_children=test_dry_children+1\n'+marker,1)
                shared.write_text(text)
            text = (app / 'tests/ground_one_newton_driver.f90').read_text()
            text = text.replace(" p%phase%available=.true.", " open(91,file='physical.dat',access='stream',form='unformatted',status='replace')\n p%phase%available=.true.", 1)
            lines = []
            for line in text.splitlines():
                lines.append(line)
                if 'call trial_operational_ground_one_newton(' in line:
                    lines.append(' call capture(y,ground,canopy)')
            text = '\n'.join(lines) + '\n'
            text = text.replace('end program', ' close(91)\ncontains\n' + CAPTURE + '\nend program', 1)
            driver = src / 'normal.f90'
            driver.write_text(text)
            flags = ['-' + opt, '-std=f2008', '-ffree-line-length-none', '-ffp-contract=off', '-fcheck=all', '-ffpe-trap=invalid,zero,overflow']
            command = [str(compiler), *flags, '-c', *[str(src / n) for n in order]]
            cp = subprocess.run(command, cwd=d, capture_output=True, timeout=300, env=env)
            (d / 'compile.stderr').write_bytes(cp.stderr)
            cp.check_returncode()
            objects=[str(d/(Path(n).stem+'.o')) for n in order]
            cp=subprocess.run([str(compiler),*flags,str(driver),*objects,'-o',str(d/'normal.exe')],cwd=d,capture_output=True,timeout=60,env=env)
            (d/'link.stderr').write_bytes(cp.stderr);cp.check_returncode()
            cp = subprocess.run([str(d / 'normal.exe')], cwd=d, capture_output=True, timeout=90, env=env)
            (d / 'normal.stdout').write_bytes(cp.stdout)
            (d / 'normal.stderr').write_bytes(cp.stderr)
            cp.check_returncode()
            report['variants'][opt][label] = {'full_source_count': len(order), 'source_sha256': {n: sha(src / n) for n in order}, 'physical_sha256': sha(d / 'physical.dat')}
            if enabled:
                driver = src / 'wet_mixed_current_seed_driver.f90'
                text = (app / driver.name).read_text()
                text = text.replace(" print *, 'PASS CURRENT-node", " if(test_mixed_children/=1)error stop 'retry count not exactly one'\n if(test_dry_children/=2)error stop 'dry child count not exactly two'\n print *, 'PASS CURRENT-node", 1)
                driver.write_text(text)
                command = [str(compiler), *flags, str(driver), *objects, '-o', str(d / 'actual.exe')]
                cp = subprocess.run(command, cwd=d, capture_output=True, timeout=300, env=env)
                (d / 'actual-compile.stderr').write_bytes(cp.stderr)
                cp.check_returncode()
                cp = subprocess.run([str(d / 'actual.exe')], cwd=d, capture_output=True, timeout=90, env=env)
                (d / 'actual.stdout').write_bytes(cp.stdout)
                (d / 'actual.stderr').write_bytes(cp.stderr)
                cp.check_returncode()
                report['variants'][opt][label]['actual_stdout_sha256'] = sha(d / 'actual.stdout')
        assert report['variants'][opt]['reference']['physical_sha256'] == report['variants'][opt]['candidate']['physical_sha256']
    assert report['inputs'] == {p.name: sha(p) for p in [Path(__file__), Path(patch.__file__), app / 'wet_mixed_current_seed_driver.f90']}
    report['status'] = 'PASS'
    (root / 'RECEIPT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'receipt': str(root / 'RECEIPT.json')}))


if __name__ == '__main__':
    main()
