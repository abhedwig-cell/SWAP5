"""Bounded full native receipt-word/control comparison, no atmosphere run."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def main(out,opt,material_context=False,numerical_probe=False):
 out.mkdir(parents=True,exist_ok=False)
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
 extra=['app/operational_b2/mod_operational_b2_ground_callback.f90','app/operational_b2/tests/empty_ground_template_driver.f90']
 sources,_=deps.strict_closure(ROOT,[extra[0]],extra_sources=extra)
 sources.append(ROOT/extra[-1]) # explicit CPP authority is this runner
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'EMPTY_NATIVE_COMPONENT_NOT_FIELD_PERFORMANCE','opt':opt,'source_sha256':{s.relative_to(ROOT).as_posix():hashlib.sha256(s.read_bytes()).hexdigest() for s in sources},'runs':{}}
 for variant in ['native','template']:
  folder=out/variant;folder.mkdir();frozen=folder/'source';frozen.mkdir()
  for s in sources:shutil.copyfile(s,frozen/s.name)
  if material_context:
   def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
   for script in ['caloric_observer_patch.py','material_context_patch.py']:shutil.copyfile(ROOT/'app/operational_b2'/script,frozen/script)
   caloric=load('caloric',frozen/'caloric_observer_patch.py');context=load('material_context',frozen/'material_context_patch.py')
   caloric.patch_energy(frozen/'mod_phase_energy13.f90');caloric.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');caloric.patch_bounds(frozen/'mod_b2_phase_trial_bounds.f90')
   context.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');context.patch_bounds(frozen/'mod_b2_phase_trial_bounds.f90')
   context.patch_coordinate(frozen/'mod_b2_phase_coordinate.f90');context.patch_canopy(frozen/'mod_b2_phase_canopy.f90')
   context.patch_ground(frozen/'mod_operational_b2_ground_callback.f90')
   if numerical_probe:
    caloric.patch_condensate(frozen/'mod_b2_air_condensate_export.f90');context.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
    for script in ['probe_phase_patch.py','operational_probe_patch.py']:shutil.copyfile(ROOT/'app/operational_b2'/script,frozen/script)
    probe=load('probe',frozen/'probe_phase_patch.py');operational=load('operational',frozen/'operational_probe_patch.py')
    probe.patch_water(frozen/'mod_pure_water_phase31.f90');probe.patch_pool(frozen/'mod_b2_surface_phase_pool.f90')
    probe.patch_canopy(frozen/'mod_b2_phase_canopy.f90');probe.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
    operational.patch_ground(frozen/'mod_operational_b2_ground_callback.f90')
  if variant=='native':
   p=frozen/'mod_operational_b2_ground_callback.f90'
   p.write_text(p.read_text().replace('if(context%empty_template_ready.and.','if(.false..and.context%empty_template_ready.and.'),newline='\n')
  cmd=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-cpp',*(['-DPROBE_PHASE'] if numerical_probe else []),'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(frozen/s.name) for s in sources],'-o',str(folder/'test.exe')]
  start=time.monotonic();cp=subprocess.run(cmd,cwd=folder,env=env,capture_output=True,text=True,timeout=120)
  assert cp.returncode==0,cp.stderr
  cp=subprocess.run([str(folder/'test.exe')],cwd=folder,env=env,capture_output=True,text=True,timeout=60)
  assert cp.returncode==0,cp.stdout+cp.stderr
  mapped=(folder/'mapped.dat').read_bytes();native=(folder/'native.dat').read_bytes()
  assert mapped==native,'complete native receipt words differ'
  if numerical_probe:assert (folder/'full_candidate.dat').read_bytes()==(folder/'probe_candidate.dat').read_bytes(),'ground numerical candidate words differ'
  report['runs'][variant]={'stdout':cp.stdout,'receipt_words_sha256':hashlib.sha256(mapped).hexdigest(),'receipt_bytes':len(mapped),'build_and_run_wall_s':time.monotonic()-start}
 assert report['runs']['native']['receipt_words_sha256']==report['runs']['template']['receipt_words_sha256']
 report['all_32_native_receipts_word_exact']=True
 (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report['runs'],indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--material-context',action='store_true');p.add_argument('--numerical-probe',action='store_true');a=p.parse_args();main(a.out.resolve(),a.opt,a.material_context or a.numerical_probe,a.numerical_probe)
