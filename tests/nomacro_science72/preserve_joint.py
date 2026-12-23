"""Current72 old71 absence-route preservation using literal Fortran fixtures.

No old closed owner is executed; actual72 scope and all object dependencies are
checked. Compare complete measured stdout including before/accepted native words
against immutable accepted71 component evidence, without normalization.
"""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from fortran_build import closure
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science72.current_scope import check
def main(output,opt):
 actor=check()['actual_head'];selection=json.loads((ROOT/'tests/nomacro_science72/SELECT_PRESERVATION_V1.json').read_bytes())
 pin=json.loads((ROOT/selection['compiler_custody_by_optimization'][opt]).read_bytes());archive=RetainedArchive(pin)
 prefix=selection['compiler_member_prefix_by_optimization'][opt];old=json.loads(archive.read(prefix+'BUILD.json'))
 retained=RetainedArchive(json.loads((ROOT/'integration/nomacro-science71/LOCAL_JOINT_CUSTODY.json').read_bytes()))
 oldprefix='science71-joint-surface-'+opt+('-v3' if opt=='O0' else '-v1')+'/compiled/'
 driver='tests/nomacro_science71/joint_driver71.f90';assert git('show',actor+':'+driver)==git('show','3c265388d65cae38da91706463fcf58b101875df:'+driver)
 units,_=closure(driver);paths=[p.relative_to(ROOT).as_posix() for p in units];assert len(paths)==39
 models={p:H(v) for p,v in blobs(actor,paths).items()};output.mkdir(exist_ok=False)
 fc=Path(shutil.which('gfortran')).resolve();assert H(fc.read_bytes())==old['compiler_sha256']
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)];assert '-'+opt in flags
 report=dict(status='BUILDING',actual_source=actor,optimization=opt,model_source_sha256=models,compiler_sha256=H(fc.read_bytes()),flags=flags,events=[],reused_objects={},retained_compiler_custody=pin,retained_component_custody=retained.pin,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(argv,label,stdin=None):
  save();start=time.monotonic()
  try:
   r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,input=stdin,timeout=60,env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
   stdout,stderr=r.stdout,r.stderr;code=r.returncode
  except subprocess.TimeoutExpired as e:stdout,stderr,code=e.stdout or b'',e.stderr or b'',None
  (output/(label+'.stdout')).write_bytes(stdout);(output/(label+'.stderr')).write_bytes(stderr)
  report['events'].append(dict(kind=label,command=list(map(str,argv)),returncode=code,seconds=time.monotonic()-start,stdout_sha256=H(stdout),stderr_sha256=H(stderr)))
  if code!=0:report['status']='FAILED_OR_CENSORED_'+label
  save();assert code==0 and not stderr,(label,code)
  return stdout
 for name in archive.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):(output/Path(name).name).write_bytes(archive.read(name))
 objects=[]
 for i,p in enumerate(paths):
  obj=output/(str(i)+'.o')
  if p==driver:run([fc,*flags,'-c',ROOT/p,'-o',obj],'compile'+str(i))
  else:
   assert models[p]==old['model_source_sha256'][p]
   name=prefix+str(list(old['model_source_sha256']).index(p))+'.o';body=archive.read(name);obj.write_bytes(body)
   report['reused_objects'][p]=dict(sha256=H(body),member=name)
  objects.append(obj)
 assert len(report['reused_objects'])==38
 exe=output/'preserve_joint72.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes())
 data=retained.read(oldprefix+'ACTUAL_WATER_INPUT.txt');(output/'ACTUAL_WATER_INPUT.txt').write_bytes(data)
 pairs={}
 for n in [2,4]:
  stdout=run([exe,n],'model_N'+str(n),data);expected=retained.read(oldprefix+'model_N'+str(n)+'.stdout')
  assert stdout==expected,('old71 absence component changed',n)
  pairs[str(n)]=dict(current_sha256=H(stdout),original_sha256=H(expected),all_original_measured_stdout_and_full_native_words_literal=True)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 report.update(status='CURRENT72_OLD71_ABSENCE_COMPONENT_FULL_BYTES_PRESERVED',actual_compiles=1,actual_links=1,actual_model_processes=2,actual_cases=12,exact_pairs=pairs,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_Windows71_failure_still_unresolved=True)
 save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','actual_cases']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
