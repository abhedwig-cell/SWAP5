"""Frozen native provider default-parity and explicit CURRENT-port proof."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess
from pathlib import Path
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('--donor',required=True,type=Path);a=ap.parse_args()
 here=Path(__file__).parent;gen=here.parent/'actual_vapor_binding_patch.py'
 spec=importlib.util.spec_from_file_location('binding',gen);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 b=json.loads((a.donor/'BUILD_OPERATIONAL.json').read_text())
 names=['mod_phase_energy13.f90','mod_pure_water_phase31.f90','mod_b2_surface_phase_pool.f90',
  'mod_b2_canopy_interval.f90','mod_b2_phase_canopy.f90','mod_b2_canopy_capacity_release.f90',
  'mod_operational_b2_ground_pond.f90','mod_b2_phase_trial_bounds.f90','mod_b2_phase_coordinate.f90',
  'mod_b2_air_condensate_export.f90','mod_b2_zero_end_phase_throughflow.f90',
  'mod_restricted_surface_evaporation.f90','mod_operational_b2_ground_callback.f90']
 frozen={n:(a.donor/'gnu/source'/n).read_bytes() for n in names}
 assert all(hashlib.sha256(v).hexdigest()==b['compiled_source_sha256'][n] for n,v in frozen.items())
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'NATIVE_COMPONENT_ONLY_NOT_FIELD_GO','donor_build_sha256':sha(a.donor/'BUILD_OPERATIONAL.json'),
  'generator_sha256':sha(gen),'runs':[]}
 for opt in ['O0','O2']:
  for mode in ['reference','patched']:
   target=a.out.resolve()/opt/mode;target.mkdir(parents=True,exist_ok=False)
   src=target/'source';src.mkdir()
   for n,data in frozen.items():(src/n).write_bytes(data)
   if mode=='patched':m.patch_callback(src/'mod_operational_b2_ground_callback.f90')
   # Retain exact generator input and postimage, including Shared/wrapper hooks.
   if mode=='patched':
    for n,hook in [('mod_b2_shared_surface_energy.f90',m.patch_shared),('mod_operational_b2_ground_closure.f90',m.patch_wrapper),('mod_operational_b2_boundary.f90',m.patch_boundary)]:
     shutil.copyfile(a.donor/'gnu/source'/n,src/n);hook(src/n)
   flags=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
   cmd=flags+['-c',*[str(src/n) for n in names]]
   cp=subprocess.run(cmd,cwd=target,env=env,capture_output=True,timeout=240);(target/'compile.txt').write_bytes(cp.stdout+cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
   objects=[str(target/Path(n).with_suffix('.o').name) for n in names]
   drivers=[('legacy',here/'warm_unponded_interface_driver.f90')]
   if mode=='patched':
    drivers.append(('actual',here/'actual_vapor_binding_driver.f90'))
    cold=src/'observed_cold_driver.f90'
    text=(here/'warm_unponded_interface_driver.f90').read_text()
    text=text.replace('actual_water_ports=.true.)','actual_water_ports=.true., &\n   observed_vapor_mm=[actual%exfiltration,r%surface_liquid_vapor_mm])')
    text=text.replace("   if(j==0.and..not.again%available)error stop 'exact actual cold throughflow'", "   if(.not.again%available.or..not.again%actual_vapor_bound)error stop 'observed cold throughflow'\n   if(any(again%phase%caloric%m1/=0).or..not.again%phase%ledger%admissible)error stop 'observed cold retained stock'")
    cold.write_text(text);drivers.append(('observed_cold',cold))
   for label,driver in drivers:
    run=target/label;run.mkdir();exe=run/'check.exe'
    cp=subprocess.run(flags+objects+[str(driver),'-I',str(target),'-o',str(exe)],cwd=target,env=env,capture_output=True,timeout=60)
    if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
    cp=subprocess.run([str(exe)],cwd=run,env=env,capture_output=True,timeout=30)
    (run/'stdout.txt').write_bytes(cp.stdout);(run/'stderr.txt').write_bytes(cp.stderr)
    if cp.returncode:raise RuntimeError((str(run),cp.stderr.decode(errors='replace')))
    report['runs'].append({'optimization':opt,'mode':mode,'driver':label,'returncode':cp.returncode,'stdout_sha256':sha(run/'stdout.txt')})
  ref=a.out/opt/'reference/legacy/words.dat';got=a.out/opt/'patched/legacy/words.dat'
  assert ref.read_bytes()==got.read_bytes(),'missing-pair default physical words changed'
  report.setdefault('default_physical_words_exact',{})[opt]={'bytes':got.stat().st_size,'sha256':sha(got)}
 assert (a.out/'O0/patched/actual/actual_words.dat').read_bytes()==(a.out/'O2/patched/actual/actual_words.dat').read_bytes()
 report['actual_words_O0_O2_exact']=True
 (a.out/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
