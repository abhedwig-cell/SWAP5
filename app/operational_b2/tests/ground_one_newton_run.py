"""Frozen native wet+ground one-Newton component, no Richards/heat solve."""
import argparse, hashlib, importlib.util, json, os
from pathlib import Path
import shutil, subprocess, time
ROOT=Path(__file__).resolve().parents[3]
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def run(out,opt,reference=False):
 out.mkdir(parents=True,exist_ok=False);frozen=out/'source';frozen.mkdir()
 deps=load('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 app='app/operational_b2/'
 extra=[app+n for n in ['mod_operational_b2_wet_callback.f90','mod_operational_b2_ground_callback.f90',
  'mod_operational_b2_canopy_closure.f90','mod_operational_b2_ground_closure.f90','tests/ground_one_newton_driver.f90']]
 if reference:extra[-1]=app+'tests/canopy_closure_driver.f90'
 sources,_=deps.strict_closure(ROOT,[extra[0],extra[1],extra[-1]],extra_sources=extra)
 for src in sources:shutil.copyfile(src,frozen/src.name)
 for name in ['patch.py','phase_callback_patch.py','ground_callback_patch.py']:
  shutil.copyfile(ROOT/app/name,frozen/name)
 root=load('root_patch',frozen/'patch.py');wet=load('wet_patch',frozen/'phase_callback_patch.py');ground=load('ground_patch',frozen/'ground_callback_patch.py')
 shared=frozen/'mod_b2_shared_surface_energy.f90';canopy=frozen/'mod_operational_b2_canopy_closure.f90';g=frozen/'mod_operational_b2_ground_closure.f90'
 root.patch_shared(shared);wet.patch_shared(shared);wet.patch_canopy(canopy)
 ground.patch_shared(shared);ground.patch_canopy(canopy)
 if g.exists():ground.patch_ground(g)
 driver=frozen/Path(extra[-1]).name
 if reference:driver.write_text(driver.read_text().replace('do k=1,8','do k=1,5'),newline='\n')
 compiler='C:/msys64/ucrt64/bin/gfortran.exe';env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']=str(Path(compiler).parent)+os.pathsep+env['PATH']
 command=[compiler,'-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(frozen/s.name) for s in sources],'-o',str(out/'ground.exe')]
 report={'scope':'NATIVE_COMPONENT_ONLY_NOT_FULL_COLUMN','opt':opt,'reference':reference,'source_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in frozen.iterdir()},'command':command}
 def save(): (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
 save();start=time.monotonic();cp=subprocess.run(command,cwd=out,env=env,capture_output=True,text=True,timeout=240)
 report.update(compile_s=time.monotonic()-start,compile_returncode=cp.returncode,compile_stderr=cp.stderr);save()
 if cp.returncode:raise RuntimeError(cp.stderr)
 start=time.monotonic();cp=subprocess.run([str(out/'ground.exe')],cwd=out,env=env,capture_output=True,text=True,timeout=60)
 report.update(native_s=time.monotonic()-start,returncode=cp.returncode,stdout=cp.stdout,stderr=cp.stderr);save();print(cp.stdout,cp.stderr)
 if cp.returncode:raise RuntimeError('native refused')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--reference',action='store_true');a=p.parse_args();run(a.out.resolve(),a.opt,a.reference)
