"""One new fixture compile per opt; literal retained physical objects and states."""
import argparse,json,os,pathlib,subprocess,time
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.build_cold75 import scope,R,NEW
PIN=dict(data='f1ddbb66e58bc59acb175aab21caea22cf42beee',path='integration/nomacro-science75/RAW/SCIENCE75_LOCAL_COLD_REFERENCE_PG62_WITH_ORIGINAL_FAILURES_V1.zip',sha256='490d219d645627b8fe2742d9e184f6763117e9ea8f00f02f872fce322e297b6e')

def main(output,opt):
 actor=scope();ar=RetainedArchive(PIN);prefix='cold-'+opt+'-v'+('3' if opt=='O0' else '1')+'/'
 old=json.loads(ar.read(prefix+'BUILD.json'));assert old['actual_source']=='06edb46822afe5ad895e70d553acd8a129b825d1'
 oldsources=old['source_sha256'];current=blobs(actor,oldsources);models={p:H(v) for p,v in current.items()}
 assert all(models[p]==h for p,h in oldsources.items() if p!=NEW[-1])
 d=json.loads(git('show',actor+':tests/nomacro_science75/INTERNAL_PROBE_DERIVATION_V1.json'));body=current[NEW[-1]].decode()
 for row in reversed(d['replacements']):
  assert body.count(row['new'])==1;body=body.replace(row['new'],row['old'],1)
 assert body.encode()==git('show',old['actual_source']+':'+NEW[-1])
 compiler=pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 assert not output.exists();output.mkdir()
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)]
 report=dict(status='BUILDING',actual_source=actor,optimization=opt,actual_original_physical_producer=old['actual_source'],source_sha256=models,retained_provider=PIN,provider_prefix=prefix,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,reused_objects={},events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 save();objects=[]
 for name in ar.manifest['files']:
  if name.startswith(prefix) and pathlib.PurePosixPath(name).name.endswith(('.mod','.smod')):(output/pathlib.PurePosixPath(name).name).write_bytes(ar.read(name))
 for p,row in old['reused_objects'].items():
  name=prefix+pathlib.PurePosixPath(row['member']).name;b=ar.read(name);assert H(b)==row['sha256'];obj=output/pathlib.PurePosixPath(name).name;obj.write_bytes(b);objects.append(obj);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 for j,p in enumerate(NEW[:3]):
  name=prefix+'new'+str(j)+'.o';b=ar.read(name);obj=output/('new'+str(j)+'.o');obj.write_bytes(b);objects.append(obj);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 assert len(objects)==30
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,kind,cwd,limit):
  save();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(out);(output/(kind+'.stderr')).write_bytes(err)
  event.update(kind=kind,command=list(map(str,argv)),working_directory=str(cwd),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err),actual_source=actor);report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 obj=output/'driver-probe.o';run([compiler,*flags,'-c',R/NEW[-1],'-o',obj],'compile_probe',output,60);report['actual_compiles']=1
 exe=output/'probe75.exe';run([compiler,*flags,*objects,obj,'-o',exe],'link',output,30);report['actual_links']=1;report['executable_sha256']=H(exe.read_bytes())
 for n in [1,2]:
  d=output/('N'+str(n)+'-probe');d.mkdir();before=ar.read(prefix+'N'+str(n)+'-hot/step2-before.bin');inp=output/('N'+str(n)+'-before.bin');inp.write_bytes(before)
  report['actual_model_processes']+=1;run([exe,n,'probe',inp,2],'N'+str(n)+'_probe',d,120)
  assert before==(d/'step2-before.bin').read_bytes()
  assert ar.read(prefix+'N'+str(n)+'-hot/step2-accepted.bin')==(d/'step2-accepted.bin').read_bytes()
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=PIN,exact_read_members=ar.read_rows),indent=2)+'\n')
 assert actor==scope();report['status']='TARGETED_INTERNAL_REFUSALS_EXECUTED_INDEPENDENT_READ_PENDING';save()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
