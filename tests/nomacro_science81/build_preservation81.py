"""Relink three affected accepted routes with exact six current shared objects.

No old source owner is executed at a changed HEAD. Original successful compiler
products are read from their real retained archives, with unchanged host/flags.
"""
import argparse,json,os,subprocess,time
from pathlib import Path,PureWindowsPath
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.build_coupled81 import scope,NEW
from tests.nomacro_science81.build_interface81 import PIN as COLD78

ROOT=Path(__file__).resolve().parents[2]
ICE80=dict(data='18b96a6a23b723c45c6c5cd6c4f465d3647b9a34',path='integration/nomacro-science80/RAW/SCIENCE80_LOCAL_PURE_ICE_SNOW_SUBLIMATION_COMPLETE_ENERGY_AND_ROLLBACK_V1.zip',sha256='d10599481a2a35e0f78185da3bb7c91c0e082a71dc3f0f798491bfb5ca236d8c')

def main(output,opt,route,preflight=False):
 actor=scope()
 warm=route=='warm74'
 pin=json.loads(git('show',actor+':integration/nomacro-science75/INTERNAL_WARM_CUSTODY_V1.json')) if warm else COLD78 if route=='cold78' else ICE80
 ar=RetainedArchive(pin);prefix=('warm-observer-preservation-' if warm else 'local-')+opt+'/'
 old=json.loads(ar.read(prefix+'BUILD.json'));source={p:H(v) for p,v in blobs(actor,old['source_sha256']).items()}
 assert all(source[p]==sha for p,sha in old['source_sha256'].items() if p not in NEW[:6])
 assert set(NEW[:6])<=set(source)
 pointpin=json.loads(git('show',actor+':integration/nomacro-science81/POINT_WATER_CUSTODY_V1.json'));point=RetainedArchive(pointpin);pp='point-water-'+opt+'/'
 firstpin=json.loads(git('show',actor+':integration/nomacro-science81/FIRST_COUPLED_COMPILER_REFUSAL_CUSTODY_V1.json'));first=RetainedArchive(firstpin);fp='first-'+opt+'/'
 pb=json.loads(point.read(pp+'BUILD.json'));fb=json.loads(first.read(fp+'BUILD.json'))
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256']==pb['compiler_sha256']==fb['compiler_sha256']
 assert old['flags']==pb['flags']==fb['flags']
 runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']==pb['adjacent_GNU_runtime_files']==fb['adjacent_GNU_runtime_files']
 assert all(source[p]==pb['source_sha256'][p] for p in NEW[:4]) and all(source[p]==fb['source_sha256'][p] for p in NEW[4:6])
 assert [e['returncode'] for e in fb['events']]==[0,0,0,1] and fb['actual_model_processes']==0
 rows={}
 for j,p in enumerate(source):
  if p in NEW[:4]:provider=point;member=pp+'changed'+str(NEW.index(p))+'.o'
  elif p in NEW[4:6]:provider=first;member=fp+'new'+str(NEW.index(p)-3)+'.o'
  else:
   provider=ar
   if warm:member=prefix+'object'+str(list(old['reused_objects']).index(p))+'.o'
   else:
    compile_event=[e for e in old['events'] if '-c' in e['command'] and e['command'][e['command'].index('-c')+1].replace('\\','/').endswith('/'+p)]
    assert len(compile_event)<=1
    member=prefix+(PureWindowsPath(compile_event[0]['command'][-1]).name if compile_event else 'object'+str(j)+'.o')
  body=provider.read(member);rows[p]=(provider,member,body)
 if preflight:
  print(json.dumps(dict(status='AFFECTED_ROUTE_EXACT_COMPILER_PRODUCTS_PREFLIGHT_PASS',route=route,optimization=opt,actual_source=actor,objects=len(rows),compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 report=dict(status='LINKING',actual_source=actor,route=route,optimization=opt,source_sha256=source,compiler_sha256=H(fc.read_bytes()),flags=old['flags'],adjacent_GNU_runtime_files=runtime,retained_baseline=pin,baseline_prefix=prefix,original_actual_source=old['actual_source'],objects={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for j,(p,(provider,member,body)) in enumerate(rows.items()):
  target=output/('object'+str(j)+'.o');target.write_bytes(body);objects.append(target);report['objects'][p]=dict(pin=provider.pin,member=member,sha256=H(body))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  flush();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=180);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=180)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 exe=output/'preservation81.exe';report['actual_links']=1;run([fc,*old['flags'],*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 if warm:
  original=RetainedArchive(old['retained_warm_provider']);ob=json.loads(original.read(old['warm_prefix']+'BUILD.json'))
  for leaf in ['original.bits','material.bits']:(output/leaf).write_bytes(ar.read(prefix+leaf))
  hot=output/'hot';hot.mkdir();report['actual_model_processes']=1
  run([exe,'hot',output/'original.bits',output/'checkpoint.bin',*ob['context_identities'],hot,'none',output/'material.bits',ob['material_identity'],1,1],'warm_actual_interval',hot)
 else:
  for scenario in ['frozen','mixed']:
   hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'hot'],scenario+'_hot',hot)
   cold=output/(scenario+'-cold2');cold.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',hot/'step1-accepted.bin','2'],scenario+'_cold2',cold)
 assert scope()==actor
 report['status']='AFFECTED_ROUTE_EXECUTED_INDEPENDENT_READ_PENDING';flush()
 print(json.dumps({k:report[k] for k in ['status','route','optimization','actual_compiles','actual_links','actual_model_processes']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--route',choices=['cold78','ice80','warm74'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.route,a.preflight_only)
