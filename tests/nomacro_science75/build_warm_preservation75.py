"""Relink literal74 fixture with new opt-in observer; no source compilations."""
import argparse,json,os,pathlib,subprocess,time
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.build_provider import PIN as WARM_PIN,R
from tests.nomacro_science75.build_internal_probe75 import PIN as COLD_PIN
from tests.nomacro_science75.build_cold75 import scope,OBSERVER,NEW

def main(output,opt):
 actor=scope();warm=RetainedArchive(WARM_PIN);cold=RetainedArchive(COLD_PIN)
 prefix='local-'+opt+'/';cprefix='cold-'+opt+'-v'+('3' if opt=='O0' else '1')+'/'
 old=json.loads(warm.read(prefix+'BUILD.json'));cb=json.loads(cold.read(cprefix+'BUILD.json'))
 product=list(old['production_sources']);assert len(product)==43
 driver='tests/nomacro_science74/multistep_material_driver74.f90'
 models={p:H(v) for p,v in blobs(actor,product+[NEW[0],driver]).items()}
 assert all(models[p]==old['production_sources'][p] for p in product if p!=OBSERVER)
 assert models[driver]==old['driver_sha256'] and all(models[p]==cb['source_sha256'][p] for p in [NEW[0],OBSERVER])
 compiler=pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']==cb['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']==cb['adjacent_GNU_runtime_files']
 assert [f for f in old['flags'] if not f.startswith(('-J','-I'))]==[f for f in cb['flags'] if not f.startswith(('-J','-I'))]
 assert not output.exists();output.mkdir()
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]
 report=dict(status='LINKING',actual_source=actor,optimization=opt,source_sha256=models,retained_warm_provider=WARM_PIN,retained_new_observer_provider=COLD_PIN,warm_prefix=prefix,cold_prefix=cprefix,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,reused_objects={},events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 def obj(source,ar,name):
  b=ar.read(name);target=output/('object'+str(len(objects))+'.o');target.write_bytes(b);objects.append(target);report['reused_objects'][source]=dict(provider=ar.pin,member=name,sha256=H(b))
 for j,p in enumerate(product):
  if p!=OBSERVER:obj(p,warm,prefix+str(j)+'.o')
 obj(NEW[0],cold,cprefix+'new0.o');obj(OBSERVER,cold,cprefix+'new1.o');obj(driver,warm,prefix+'driver74.o')
 assert len(objects)==45
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,kind,cwd,limit):
  save();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(out);(output/(kind+'.stderr')).write_bytes(err)
  event.update(kind=kind,command=list(map(str,argv)),working_directory=str(cwd),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err),actual_source=actor);report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 exe=output/'warm75.exe';run([compiler,*flags,*objects,'-o',exe],'link',output,30);report['actual_links']=1;report['executable_sha256']=H(exe.read_bytes())
 inp=output/'original.bits';inp.write_bytes(warm.read(prefix+'original.bits'));mat=output/'material.bits';mat.write_bytes(warm.read(prefix+'material.bits'))
 hot=output/'hot';hot.mkdir();report['actual_model_processes']=1
 run([exe,'hot',inp,output/'checkpoint.bin',*old['context_identities'],hot,'none',mat,old['material_identity'],1,1],'warm_actual_interval',hot,120)
 for name in ['step1-before.bin','step1-accepted.bin']:
  assert (hot/name).read_bytes()==warm.read(prefix+'hot/'+name)
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(warm_exact_members=warm.read_rows,cold_exact_members=cold.read_rows),indent=2)+'\n')
 assert actor==scope();report['status']='ACTUAL_WARM_OBSERVER_INTERVAL_RETAINED_NATIVE_PRESERVED_INDEPENDENT_READ_PENDING';save()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
