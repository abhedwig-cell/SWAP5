"""Captured public native wet packets and full default-word control, no fields."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,shutil,subprocess
import pure_branch_energy_retry_patch as patch

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--opt',choices=['O0','O2'],required=True);ap.add_argument('--reuse-compiled',action='store_true');a=ap.parse_args()
 if not a.reuse_compiled:assert not any(a.out.iterdir())
 app=Path(__file__).parent;base=a.base;b=json.loads((base/'BUILD_OPERATIONAL.json').read_text())
 assert b['source_ref']=='12ed852c31bb55aa1b9fe6295b6ebd60d668dd1a' and sha(b['executable'])==b['executable_sha256']
 names={p.name:p for f in ['b2_sources','operational_sources'] for p in (base/f).glob('*.f90')}
 excluded={'native_dispatch.f90','native_daily_dispatch.f90','mod_operational_b2_boundary.f90','mod_operational_b2_snow.f90'}
 order=[Path(c[c.index('-c')+1]).name for c in b['commands'] if '-c'in c]
 order=[n for n in order if n in names and n not in excluded]
 src=a.out/'source';src.mkdir(exist_ok=a.reuse_compiled)
 if not a.reuse_compiled:
  for name in order:shutil.copyfile(names[name],src/name)
  shutil.copyfile(app/'pure_branch_energy_retry_patch.py',src/'pure_branch_energy_retry_patch.py')
 else:assert sha(src/'pure_branch_energy_retry_patch.py')==sha(app/'pure_branch_energy_retry_patch.py')
 shutil.copyfile(app/'pure_branch_energy_retry_driver.f90',src/'pure_branch_energy_retry_driver.f90')
 spec=importlib.util.spec_from_file_location('frozen_pure',src/'pure_branch_energy_retry_patch.py');frozen=importlib.util.module_from_spec(spec);spec.loader.exec_module(frozen)
 flags=['C:/msys64/ucrt64/bin/gfortran.exe','-'+a.opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(a.out),'-I'+str(base/'gnu'),'-J'+str(a.out)]
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 def run(cmd,label):
  cp=subprocess.run(cmd,cwd=a.out,env=env,capture_output=True,timeout=300)
  for ext,data in [('stdout',cp.stdout),('stderr',cp.stderr)]:
   log=a.out/(label+'.'+ext)
   if log.exists():shutil.copyfile(log,a.out/(label+'.prior-'+sha(log)[:12]+'.'+ext))
   log.write_bytes(data)
  if cp.returncode:raise RuntimeError((label,cp.returncode,cp.stdout[-1700:],cp.stderr[-1700:]))
 if not a.reuse_compiled and a.opt=='O0':run(flags+['-c',*[str(src/n) for n in order]],'reference-dependencies')
 elif not a.reuse_compiled:
  for name in order:shutil.copyfile(base/'gnu'/(Path(name).stem+'.o'),a.out/(Path(name).stem+'.o'))
 objects=[a.out/(Path(n).stem+'.o') for n in order];rsp=a.out/'objects.rsp';rsp.write_text('\n'.join('"'+p.as_posix()+'"' for p in objects)+'\n')
 driver=src/'normal.f90';driver.write_bytes((app/'tests/ground_one_newton_driver.f90').read_bytes())
 h=(app/'tests/ground_one_newton_run.py').read_text();i=h.index(' # Record actual full physical outputs');block=h[i:h.index('\n if profile:',i)]
 ns={'driver':driver};exec(compile('if True:\n'+block,'native_capture','exec'),ns);driver.write_text(ns['s'],newline='\n')
 if not a.reuse_compiled:run(flags+[str(driver),'@'+str(rsp),'-o',str(a.out/'reference.exe')],'reference-link')
 run([str(a.out/'reference.exe')],'reference')
 ref=(a.out/'physical.dat').read_bytes();pool=src/'mod_b2_surface_phase_pool.f90';old_pool=names[pool.name].read_bytes()
 if not a.reuse_compiled:frozen.patch_pool(pool)
 else:
  expected=a.out/'expected-pool.f90';expected.write_bytes(old_pool);frozen.patch_pool(expected);assert sha(expected)==sha(pool)
 idx=order.index(pool.name);before={n:sha(a.out/(Path(n).stem+'.o')) for n in order[:idx]}
 if not a.reuse_compiled:run(flags+['-c',*[str(src/n) for n in order[idx:]]],'candidate-all-typed')
 run(flags+[str(driver),'@'+str(rsp),'-o',str(a.out/'default.exe')],'default-link');run([str(a.out/'default.exe')],'default')
 assert (a.out/'physical.dat').read_bytes()==ref,'default words changed'
 on=src/'normal-on.f90';on.write_text(driver.read_text().replace(' p%phase%available=.true.',' p%numerical_pure_branch_retry=.true.\n p%phase%available=.true.',1),newline='\n')
 run(flags+[str(on),'@'+str(rsp),'-o',str(a.out/'normal-on.exe')],'on-link');run([str(a.out/'normal-on.exe')],'on')
 assert (a.out/'physical.dat').read_bytes()==ref,'normal optin words changed'
 run(flags+[str(src/'pure_branch_energy_retry_driver.f90'),'@'+str(rsp),'-o',str(a.out/'captured.exe')],'captured-link');run([str(a.out/'captured.exe')],'captured')
 assert before=={n:sha(a.out/(Path(n).stem+'.o')) for n in before}
 report={'scope':'CAPTURED_BRAT_PUBLIC_WET_CALLBACK_NOT_FULL_FIELD','status':'PASS','optimization':a.opt,'base_source_ref':b['source_ref'],'base_build_sha256':sha(base/'BUILD_OPERATIONAL.json'),'source_count':len(order),'all_typed_recompiled':len(order)-idx,'original_pool_sha256':hashlib.sha256(old_pool).hexdigest(),'candidate_pool_sha256':sha(pool),'generator_sha256':sha(src/'pure_branch_energy_retry_patch.py'),'driver_sha256':sha(src/'pure_branch_energy_retry_driver.f90'),'runner_sha256':sha(__file__),'normal_default_and_optin_wordexact':True,'normal_word_bytes':len(ref),'normal_sha256':hashlib.sha256(ref).hexdigest(),'captured_stdout':(a.out/'captured.stdout').read_text(),'captured_stdout_sha256':sha(a.out/'captured.stdout'),'captured_exe_sha256':sha(a.out/'captured.exe'),'preceding_object_sha256':before,'actual_field_GO':False}
 (a.out/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS',a.opt,sha(a.out/'RECEIPT.json'),flush=True)
if __name__=='__main__':main()
