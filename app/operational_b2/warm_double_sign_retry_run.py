"""Bounded native component; manufactured fixed-transfer/public-root request."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess
from pathlib import Path
import warm_double_sign_retry_patch as patch

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser()
 for n in ['base','allocated_O0','allocated_O2','proof']:ap.add_argument(n,type=Path)
 ap.add_argument('--opts',nargs='+',default=['O0','O2'])
 ap.add_argument('--resume',action='store_true')
 a=ap.parse_args();a.proof.mkdir(exist_ok=True)
 app=Path(__file__).resolve().parent;base=a.base.resolve();b=json.loads((base/'BUILD_OPERATIONAL.json').read_text())
 assert b['status']=='BUILT' and sha(b['executable'])==b['executable_sha256']
 names={p.name:p for f in ['b2_sources','operational_sources'] for p in (base/f).glob('*.f90')}
 excluded={'native_dispatch.f90','native_daily_dispatch.f90','mod_operational_b2_boundary.f90','mod_operational_b2_snow.f90'}
 order=[Path(c[c.index('-c')+1]).name for c in b['commands'] if '-c' in c]
 order=[n for n in order if n in names and n not in excluded]
 idx=order.index('mod_b2_shared_surface_energy.f90')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'MANUFACTURED_FIXED_TRANSFER_PUBLIC_ROOT_COMPONENT_NOT_ACTUAL_BRAT_OR_FIELD_GO',
  'base_source_ref':b['source_ref'],'base_receipt_sha256':sha(base/'BUILD_OPERATIONAL.json'),'runs':{},
  'source_sha256':{p.name:sha(p) for p in [Path(__file__),Path(patch.__file__),app/'warm_double_sign_retry_driver.f90']}}
 if (a.proof/'RECEIPT.json').exists():
  previous=json.loads((a.proof/'RECEIPT.json').read_text())
  assert previous['source_sha256']==report['source_sha256']
  report['runs']=previous['runs']
 # Reuse the established complete-physical-word capture, unchanged.
 h=(app/'tests/ground_one_newton_run.py').read_text()
 block=h[h.index(' # Record actual full physical outputs'):h.index('\n if profile:',h.index(' # Record actual full physical outputs'))]
 for opt in a.opts:
  out=getattr(a,'allocated_'+opt);resume=a.resume and (out/'candidate.exe').is_file()
  if not resume:assert not any(out.iterdir())
  src=out/'source';src.mkdir(exist_ok=resume)
  if not resume:
   for n in order:shutil.copyfile(names[n],src/n)
   shutil.copyfile(Path(patch.__file__),src/'warm_double_sign_retry_patch.py')
  else:assert sha(src/'warm_double_sign_retry_patch.py')==sha(Path(patch.__file__))
  shutil.copyfile(app/'warm_double_sign_retry_driver.f90',src/'warm_double_sign_retry_driver.f90')
  # Freeze generator bytes before any comparison.
  spec=importlib.util.spec_from_file_location('frozen_warm',src/'warm_double_sign_retry_patch.py')
  frozen=importlib.util.module_from_spec(spec);spec.loader.exec_module(frozen)
  flags=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off',
   '-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(out),'-I'+str(base/'gnu'),'-J'+str(out)]
  def run(cmd,label,timeout=240):
   cp=subprocess.run(cmd,cwd=out,env=env,capture_output=True,timeout=timeout)
   (out/(label+'.stdout')).write_bytes(cp.stdout);(out/(label+'.stderr')).write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError((label,cp.returncode,cp.stdout[-1700:],cp.stderr[-1700:]))
  if not resume and opt=='O0':
   run(flags+['-c',*[str(src/n) for n in order]],'reference-dependencies')
  elif not resume:
   for n in order:shutil.copyfile(base/'gnu'/(Path(n).stem+'.o'),out/(Path(n).stem+'.o'))
  objects=[out/(Path(n).stem+'.o') for n in order]
  driver=src/'normal.f90';driver.write_bytes((app/'tests/ground_one_newton_driver.f90').read_bytes())
  ns={'driver':driver};exec(compile('if True:\n'+block,'native_capture','exec'),ns);driver.write_text(ns['s'],newline='\n')
  rsp=out/'objects.rsp';rsp.write_text('\n'.join('"'+p.as_posix()+'"' for p in objects)+'\n')
  if not resume:run(flags+[str(driver),'@'+str(rsp),'-o',str(out/'reference.exe')],'reference-link')
  run([str(out/'reference.exe')],'reference',60);ref=(out/'physical.dat').read_bytes()
  unchanged={n:sha(out/(Path(n).stem+'.o')) for n in order[:idx]}
  shared=src/'mod_b2_shared_surface_energy.f90'
  if not resume:
   frozen.patch_shared(shared);production_sha=sha(shared)
   # Tests only: public visibility of the private numerical helper.
   text=shared.read_text();at=text.index('contains\n',text.index('module mod_b2_shared_surface_energy\n'))
   shared.write_text(text[:at]+' public::retry_warm_double_sign_graph\n'+text[at:],newline='\n')
   run(flags+['-c',*[str(src/n) for n in order[idx:]]],'candidate-full-typed-dependents')
   run(flags+[str(driver),'@'+str(rsp),'-o',str(out/'candidate.exe')],'candidate-link')
  else:
   production_sha=hashlib.sha256(shared.read_text().replace(' public::retry_warm_double_sign_graph\n','').encode()).hexdigest()
  run([str(out/'candidate.exe')],'candidate-normal',60);candidate=(out/'physical.dat').read_bytes()
  assert ref==candidate,'default physical native words changed'
  actual=src/'warm_double_sign_retry_driver.f90'
  run(flags+[str(actual),'@'+str(rsp),'-o',str(out/'dual.exe')],'dual-link')
  run([str(out/'dual.exe')],'dual',60)
  assert unchanged=={n:sha(out/(Path(n).stem+'.o')) for n in unchanged}
  boundary=out/'boundary-smoke.f90'
  if not boundary.exists():
   shutil.copyfile(base/'operational_sources/mod_operational_b2_boundary.f90',boundary);frozen.patch_boundary(boundary)
  assert 'if(present(proposal_context))current%operational_warm_double_sign_retry=proposal_context' in boundary.read_text()
  report['runs'][opt]={'normal_words_byteexact':True,'normal_bytes':len(ref),'normal_sha256':hashlib.sha256(ref).hexdigest(),
   'production_shared_sha256':production_sha,'source_count':len(order),'typed_dependents_recompiled':len(order)-idx,
   'unchanged_preceding_dependencies':unchanged,'dual_stdout_sha256':sha(out/'dual.stdout'),'dual_stdout':(out/'dual.stdout').read_text(),
   'boundary_postimage_sha256':sha(boundary),'helper_exe_sha256':sha(out/'dual.exe')}
  (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 report['status']='PASS' if set(report['runs'])=={'O0','O2'} else 'PASS_SELECTED_OPTS';report['actual_field_GO']=False
 (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({'status':'PASS','receipt':str(a.proof/'RECEIPT.json')}))
if __name__=='__main__':main()
