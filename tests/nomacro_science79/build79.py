"""One new fixture;39 literal local78 physical objects, no repeated short r1."""
import argparse,json,os,pathlib,subprocess,sys,time
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=pathlib.Path(__file__).resolve().parents[2]
BASE='50c2693711e14488205f88f93e28627817008147'
NEW='tests/nomacro_science79/temporal_driver79.f90'
LOCAL78=dict(data='1014cd6fc3e05300c49b07b284ac9d17f988637c',path='integration/nomacro-science78/RAW/SCIENCE78_LOCAL_COLD_BARE_LIQUID_EVAPORATION_COMPLETE_ENERGY_AND_ROLLBACK_V1.zip',sha256='b484d972d630374c064df6cd781d8ec414f49cbb6e64dab0206d3817e8590440')
SELECTIONS=[('short',2),('short',4),('long',1),('long',2),('long',4)]

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science79/','integration/nomacro-science79/')) or p in ['.github/workflows/nomacro-science79.yml','.github/workflows/nomacro-science79-read.yml'] for p in delta),delta
 d=json.loads(git('show',actor+':tests/nomacro_science79/FIXTURE_DERIVATION_V1.json'));body=git('show',BASE+':'+d['original_path']).decode();assert H(body.encode())==d['original_sha256']
 for row in d['replacements']:
  assert body.count(row['old'])==row['count'];body=body.replace(row['old'],row['new'])
 assert body.encode()==git('show',actor+':'+NEW) and H(body.encode())==d['new_sha256']
 return actor

def main(output,opt,preflight):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(NEW);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==40
 models={p:H(v) for p,v in blobs(actor,paths).items()};selection=json.loads(git('show',actor+':tests/nomacro_science79/SELECT_LOCAL_V1.json'));assert selection['source_sha256']==models
 ar=RetainedArchive(LOCAL78);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'))
 compiler=pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 flags=old['flags'];assert flags==['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 assert old['actual_source']=='bb7354e80d322500108e7ed29900c5d4c9082536' and old['actual_compiles']==2
 oldpaths=list(old['source_sha256']);rows={}
 for p in paths:
  if p==NEW:continue
  assert old['source_sha256'][p]==models[p]
  name='new0.o' if p=='src/process/mod_frozen_bare_evaporation_energy78.f90' else 'object'+str(oldpaths.index(p))+'.o'
  body=ar.read(prefix+name);rows[p]=dict(member=prefix+name,sha256=H(body),bytes=body)
 assert len(rows)==39
 if preflight:print(json.dumps(dict(status='EXACT79_40_UNIT_CLOSURE_39_LITERAL_PHYSICAL_OBJECTS',actual_source=actor,new_compiles=1,reused_physical_objects=39,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING',actual_source=actor,native_actor=False,optimization=opt,source_sha256=models,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_local78_provider=LOCAL78,original_modules={},events=[],reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,short_original_coarse_model_replays=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for p,row in rows.items():
  body=row.pop('bytes');obj=output/('object'+str(paths.index(p))+'.o');obj.write_bytes(body);objects.append(obj);report['reused_objects'][p]=dict(member=row['member'],sha256=H(body),retained_provider=LOCAL78)
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   body=ar.read(name);leaf=pathlib.PurePosixPath(name).name;(output/leaf).write_bytes(body);report['original_modules'][leaf]=dict(member=name,sha256=H(body),retained_provider=LOCAL78)
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(command,label,cwd,timeout=180):
  flush();start=time.monotonic()
  try:q=subprocess.run(list(map(str,command)),cwd=cwd,env=env,capture_output=True,timeout=timeout);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=timeout)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,command)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  report['committed_intervals']=len(list(output.glob('*/step*-accepted.bin')))
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 obj=output/'fixture79.o';report['actual_compiles']=1;run([compiler,*flags,'-J'+str(output),'-I'+str(output),'-c',R/NEW,'-o',obj],'compile_fixture79',output);objects.append(obj)
 exe=output/'temporal79.exe';report['actual_links']=1;run([compiler,*flags,*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for exposure,r in SELECTIONS:
  for scenario in ['frozen','mixed']:
   stem=exposure+'-r'+str(r)+'-'+scenario;hot=output/(stem+'-hot');hot.mkdir();report['actual_model_processes']+=1;flush();run([exe,scenario,exposure,r,'hot'],stem+'_hot',hot)
   cold=output/(stem+'-cold2');cold.mkdir();report['actual_model_processes']+=1;flush();run([exe,scenario,exposure,r,'cold',hot/('step'+str(r)+'-accepted.bin')],stem+'_cold2',cold)
   for step in range(r+1,2*r+1):
    for kind in ['before','accepted']:assert (cold/f'step{step}-{kind}.bin').read_bytes()==(hot/f'step{step}-{kind}.bin').read_bytes()
 assert report['actual_model_processes']==20 and report['committed_intervals']==104
 report['status']='ACTUAL79_TEMPORAL_COLD_EVAPORATION_EXECUTED_INDEPENDENT_READ_PENDING';flush();assert actor==scope()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals','short_original_coarse_model_replays']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
