"""Original/native versus prepared-observer full word proof and bounded cost."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(out,opt):
 out.mkdir(parents=True,exist_ok=False)
 deps=load('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 extra=['app/operational_b2/mod_operational_b2_wet_callback.f90','app/operational_b2/tests/caloric_observer_driver.f90']
 sources,_=deps.strict_closure(ROOT,[extra[0]],extra_sources=extra)
 # This runner is the explicit CPP authority: both variants compile the same
 # driver, with ONLY prepared-API control checks behind -DPREPARED.
 sources.append(ROOT/extra[-1])
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'NATIVE_PREPARED_MATERIAL_COMPONENT_NOT_FIELD_PERFORMANCE','opt':opt,'source_sha256':{s.relative_to(ROOT).as_posix():hashlib.sha256(s.read_bytes()).hexdigest() for s in sources},'runs':{}}
 for variant in ['original','prepared','context','probe']:
  folder=out/variant;folder.mkdir();frozen=folder/'source';frozen.mkdir()
  for s in sources:shutil.copyfile(s,frozen/s.name)
  shutil.copyfile(ROOT/'app/operational_b2/caloric_observer_patch.py',frozen/'caloric_observer_patch.py')
  flags=[]
  if variant!='original':
   patch=load('caloric_patch',frozen/'caloric_observer_patch.py')
   patch.patch_energy(frozen/'mod_phase_energy13.f90');patch.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');patch.patch_bounds(frozen/'mod_b2_phase_trial_bounds.f90')
   patch.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
   flags=['-DPREPARED']
   if variant in ['context','probe']:
    shutil.copyfile(ROOT/'app/operational_b2/material_context_patch.py',frozen/'material_context_patch.py')
    context=load('context_patch',frozen/'material_context_patch.py')
    context.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');context.patch_bounds(frozen/'mod_b2_phase_trial_bounds.f90')
    context.patch_coordinate(frozen/'mod_b2_phase_coordinate.f90');context.patch_canopy(frozen/'mod_b2_phase_canopy.f90')
    context.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
    context.patch_wet(frozen/'mod_operational_b2_wet_callback.f90')
    flags.append('-DMATERIAL_CONTEXT')
    if variant=='probe':
     shutil.copyfile(ROOT/'app/operational_b2/probe_phase_patch.py',frozen/'probe_phase_patch.py')
     probe=load('probe_patch',frozen/'probe_phase_patch.py')
     probe.patch_water(frozen/'mod_pure_water_phase31.f90');probe.patch_pool(frozen/'mod_b2_surface_phase_pool.f90')
     probe.patch_canopy(frozen/'mod_b2_phase_canopy.f90')
     probe.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
     shutil.copyfile(ROOT/'app/operational_b2/operational_probe_patch.py',frozen/'operational_probe_patch.py')
     operational=load('operational_probe',frozen/'operational_probe_patch.py')
     operational.patch_wet(frozen/'mod_operational_b2_wet_callback.f90')
     flags.append('-DPROBE_PHASE')
  cmd=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-cpp',*flags,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(frozen/s.name) for s in sources],'-o',str(folder/'test.exe')]
  start=time.monotonic();cp=subprocess.run(cmd,cwd=folder,env=env,capture_output=True,text=True,timeout=120)
  assert cp.returncode==0,cp.stderr
  cp=subprocess.run([str(folder/'test.exe')],cwd=folder,env=env,capture_output=True,text=True,timeout=60)
  assert cp.returncode==0,cp.stdout+cp.stderr
  words=(folder/'physical.dat').read_bytes()
  report['runs'][variant]={'stdout':cp.stdout,'physical_words_sha256':hashlib.sha256(words).hexdigest(),'bytes':len(words),'build_and_run_wall_s':time.monotonic()-start,'actual_source_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in frozen.iterdir()}}
  if variant=='probe':
   assert (folder/'full_candidate.dat').read_bytes()==(folder/'probe_candidate.dat').read_bytes(),'numerical candidate words differ'
   report['runs'][variant]['candidate_words_exact']=True
 assert len({x['physical_words_sha256'] for x in report['runs'].values()})==1,'native physical words differ'
 report['full_native_words_exact']=True
 (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:{f:v for f,v in x.items() if f!='actual_source_sha256'} for k,x in report['runs'].items()},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.out.resolve(),a.opt)
