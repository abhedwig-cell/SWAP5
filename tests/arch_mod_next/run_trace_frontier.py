"""Compile receipt-only consumers from src providers; no Reference backend or legacy stubs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[2]
MODULE=re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)\s*(?:!.*)?$',re.I|re.M)
USE=re.compile(r'^\s*use\b\s*(?:,\s*(intrinsic|non_intrinsic)\s*::\s*|::\s*)?([a-z]\w*)',re.I|re.M)
INTRINSIC={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','ieee_features','omp_lib'}
AGE_FIXTURES={
 'tests/nut-sol/test_surface_age_trace_bridge.f90':'651ac368be8c963bdcad3f824d68e99ac0a0579f0e8be3db04390fc1cea3949a',
 'tests/nut-sol/test_surface_age_route_trial.f90':'e705be6aa5d4b6846e1e00c4284c95a0a549b0da2f96ea885c9114d32cd1093c'}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def uses(s):return {name.lower()for sp,name in USE.findall(s)if sp.lower()!='intrinsic' and name.lower()not in INTRINSIC}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 fc=shutil.which(os.environ.get('FC','gfortran'));assert fc
 report={'source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'compiler':subprocess.check_output([fc,'--version'],text=True).splitlines()[0],'compiler_sha256':sha(fc),'sources':{},'runs':{},'age_fixtures':{}}
 inputs=[]
 for name in AGE_FIXTURES:
  src=ROOT/name; assert sha(src)==AGE_FIXTURES[name],name; text=src.read_text();line='use mod_fmr_serialized_reference_backend, only: fmr_water_flux_substep_trace_t';assert text.count(line)==1
  # Only the existing public receipt type import changes; all test assertions retained.
  dst=out/src.name;dst.write_text(text.replace(line,'use mod_fmr_water_flux_trace_contract, only: fmr_water_flux_substep_trace_t'))
  report['age_fixtures'][name]={'original_sha256':sha(src),'generated_sha256':sha(dst)};inputs.append(dst)
 inputs.append(ROOT/'tests/arch_mod_next/test_trace_frontier_receipts.f90')
 providers={}
 for src in sorted((ROOT/'src').rglob('*.f90')):
  for m in MODULE.findall(src.read_text()):
   if m.lower() in providers:raise ValueError('duplicate provider '+m)
   providers[m.lower()]=src
 ordered=[];seen=set();active=set()
 def visit(src):
  if src in seen:return
  if src in active:raise ValueError('cycle '+str(src))
  active.add(src);text=src.read_text()
  if re.search(r'^\s*(?:#|include\b|submodule\b)',text,re.I|re.M):raise ValueError('undeclared include/preprocessor '+str(src))
  for m in sorted(uses(text)):
   if m not in providers:raise ValueError('unresolved provider '+m+' in '+str(src))
   if providers[m]!=src:visit(providers[m])
  active.remove(src);seen.add(src);ordered.append(src)
 for driver in inputs:visit(driver)
 sources=[p for p in ordered if p not in inputs]
 assert all(q.name!='mod_fmr_serialized_reference_backend.f90' and '/legacy/'not in str(q)for q in sources)
 report['sources']={q.relative_to(ROOT).as_posix():sha(q)for q in sources};report['provider_count']=len(sources)
 report['driver_hashes']={p.name:sha(p)for p in inputs};report['status']='RUNNING'
 def persist():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
 persist()
 for opt in ['O0','O2']:
  build=out/opt;build.mkdir();flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow','-fopenmp','-J'+str(build),'-I'+str(build)]
  run={'flags':flags,'events':[],'drivers':{}};report['runs'][opt]=run
  def cmd(argv,label):
   q=subprocess.run(list(map(str,argv)),cwd=build,capture_output=True,env={**os.environ,'OMP_NUM_THREADS':'1'})
   run['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace')));persist()
   if q.returncode:raise RuntimeError(label+'\n'+q.stdout.decode(errors='replace')+q.stderr.decode(errors='replace'))
   return q
  objects=[]
  for i,q in enumerate(sources):
   obj=build/f'{i:03d}-{q.stem}.o';cmd([fc,*flags,'-c',q,'-o',obj],'compile:'+q.name);objects.append(obj)
  for driver in inputs:
   exe=build/driver.stem;cmd([fc,*flags,driver,*objects,'-o',exe],'link:'+driver.name);q=cmd([exe],'native:'+driver.name)
   (build/(driver.stem+'.stdout')).write_bytes(q.stdout);(build/(driver.stem+'.stderr')).write_bytes(q.stderr)
   run['drivers'][driver.name]={'stdout_sha256':sha(build/(driver.stem+'.stdout')),'stderr_sha256':sha(build/(driver.stem+'.stderr')),'status':q.returncode};persist();print(opt,driver.name,q.stdout.decode(),flush=True)
 for driver in inputs:
  for stream in ['stdout','stderr']:
   assert (out/'O0'/(driver.stem+'.'+stream)).read_bytes()==(out/'O2'/(driver.stem+'.'+stream)).read_bytes(),(driver,stream)
 report['status']='TRACE_FRONTIER_INDEPENDENT_NATIVE_PASS';persist();print('TRACE_FRONTIER_INDEPENDENT_NATIVE_PASS',report['provider_count'])
if __name__=='__main__':main()
