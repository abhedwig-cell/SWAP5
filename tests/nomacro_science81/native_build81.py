"""Seven current units using32 exact same-host native78 objects and original modules."""
import argparse,json,os,pathlib,shutil,subprocess,sys,time
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science81.build_coupled81 import R,NEW,scope
from tests.nomacro_science81.materialize_old_policy81 import main as materialize_policy,PIN as OLD_POLICY_PIN
from tests.nomacro_science71.git_bytes import RetainedArchive
from tests.nomacro_science79.native_cache79 import OriginalNative78Cache

def providers(opt,artifact=None):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(NEW[-1]);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==39
 models={p:H(v) for p,v in blobs(actor,paths).items()};selection=json.loads(git('show',actor+':tests/nomacro_science81/SELECT_NATIVE81.json'));assert selection['source_sha256']==models
 ar=OriginalNative78Cache(opt,artifact);old=json.loads(ar.read('BUILD.json'));oldpaths=list(old['source_sha256']);assert len(oldpaths)==40
 flags=old['flags'];assert flags==['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 rows={}
 for p in paths:
  if p in NEW:continue
  assert old['source_sha256'][p]==models[p]
  name='object'+str(oldpaths.index(p))+'.o'
  body=ar.read(name);rows[p]=dict(member=name,sha256=H(body),bytes=body)
 assert len(rows)==32;return actor,paths,models,ar,old,flags,rows

def main(output,opt,preflight):
 actor,paths,models,ar,old,flags,rows=providers(opt)
 compiler=pathlib.Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 if preflight:print(json.dumps(dict(status='EXACT81_NATIVE_32_UNCHANGED_OBJECTS_AND_SEVEN_CURRENT_UNIT_PLAN',actual_source=actor,new_compiles=7,reused_physical_objects=32,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING',actual_source=actor,native_actor=True,optimization=opt,source_sha256=models,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_native78_provider=ar.pin,original_modules={},events=[],reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,short_original_coarse_model_replays=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for p,row in rows.items():
  body=row.pop('bytes');obj=output/('object'+str(paths.index(p))+'.o');obj.write_bytes(body);objects.append(obj);report['reused_objects'][p]=dict(member=row['member'],sha256=H(body),retained_provider=ar.pin)
 for name in ar.manifest['files']:
  if name.endswith(('.mod','.smod')):
   body=ar.read(name);leaf=pathlib.PurePosixPath(name).name;(output/leaf).write_bytes(body);report['original_modules'][leaf]=dict(member=name,sha256=H(body),retained_provider=ar.pin)
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(command,label,cwd,timeout=300):
  flush();start=time.monotonic()
  try:q=subprocess.run(list(map(str,command)),cwd=cwd,env=env,capture_output=True,timeout=timeout);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=timeout)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,command)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event);report['committed_intervals']=len(list(output.glob('*/step*-accepted.bin')))
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 for j,p in enumerate(NEW):
  obj=output/('new'+str(j)+'.o');report['actual_compiles']+=1;run([compiler,*flags,'-J'+str(output),'-I'+str(output),'-c',R/p,'-o',obj],'compile'+str(j),output);objects.append(obj)
 exe=output/'coupled_surface81.exe';report['actual_links']=1;run([compiler,*flags,*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 cache=output/'old-policy-input-cache';cache.mkdir();materialize_policy(cache)
 old_policy=RetainedArchive(OLD_POLICY_PIN);cache_manifest=json.loads((cache/'MATERIALIZATION.json').read_bytes())
 report['actual_old_policy_control_processes']=0;report['old_policy_input_custody']=dict(pin=OLD_POLICY_PIN,cache_manifest_sha256=H((cache/'MATERIALIZATION.json').read_bytes()),rows=[])
 for scenario in ['frozen','mixed']:
  leaf=opt+'-'+scenario+'-before.bin';row=cache_manifest['files'][leaf];original=old_policy.read(row['original_member']);target=cache/leaf
  assert target.read_bytes()==original and H(original)==row['sha256']
  control=output/(scenario+'-old-policy-control');control.mkdir();report['actual_old_policy_control_processes']+=1
  label=scenario+'_old_policy_control';run([exe,scenario,'reject-old',target],label,control)
  assert (output/(label+'.stdout')).read_text().splitlines()[1].split()==['OLD_POLICY_FRAME_REFUSED_WITHOUT_MODEL','231','232','0']
  report['old_policy_input_custody']['rows'].append(dict(scenario=scenario,**row))
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold=output/(scenario+'-cold2');cold.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',hot/'step1-accepted.bin','2'],scenario+'_cold2',cold)
  for kind in ['before','accepted']:assert (cold/('step2-'+kind+'.bin')).read_bytes()==(hot/('step2-'+kind+'.bin')).read_bytes()
 assert report['actual_model_processes']==4 and report['committed_intervals']==8
 (output/'COMPILER_INPUT_CUSTODY81.json').write_text(json.dumps(dict(original78=dict(pin=ar.pin,exact_read_members=ar.read_rows)),indent=2)+'\n')
 report['status']='FULL_COUPLED_COLD_LIQUID_SURFACE81_EXECUTED_INDEPENDENT_READ_PENDING';flush();assert actor==scope()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals','short_original_coarse_model_replays']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
