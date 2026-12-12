"""Frozen temporal fixture only: one compile/link, thirty exact physical objects."""
import argparse,json,os,pathlib,subprocess,time,shutil
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=pathlib.Path(__file__).resolve().parents[2]
BASE='0ccff7047ca3b18ddb2175db93c94b21e1fa036a'
PIN=dict(data='f1ddbb66e58bc59acb175aab21caea22cf42beee',path='integration/nomacro-science75/RAW/SCIENCE75_LOCAL_COLD_REFERENCE_PG62_WITH_ORIGINAL_FAILURES_V1.zip',sha256='490d219d645627b8fe2742d9e184f6763117e9ea8f00f02f872fce322e297b6e')
DRIVER='tests/nomacro_science76/temporal_driver76.f90'
LONG_DRIVER='tests/nomacro_science76/long_temporal_driver76.f90'
OLD_DRIVER='tests/nomacro_science75/cold_driver75.f90'
NEW75=['src/solver/mod_frozen_liquid_hydraulics75.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_frozen_water_energy75.f90']

def scope(long_duration=False):
 a=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,a],cwd=R,check=True)
 delta=git('diff','--name-only',BASE,a).decode().splitlines();assert delta and all(p.startswith(('tests/nomacro_science76/','integration/nomacro-science76/')) or p=='.github/workflows/nomacro-science76.yml' for p in delta),delta
 descriptor='LONG_FACTORY_DERIVATION_V1.json' if long_duration else 'FACTORY_DERIVATION_V1.json'
 d=json.loads(git('show',a+':tests/nomacro_science76/'+descriptor))
 original=git('show',BASE+':'+OLD_DRIVER).decode();current=git('show',a+':'+(LONG_DRIVER if long_duration else DRIVER)).decode()
 def block(body):
  begin=body.index(d['constructor_block_start']);end=body.index(d['constructor_block_end'],begin)+len(d['constructor_block_end']);return body[begin:end].encode()
 assert block(original)==block(current) and H(block(current))==d['literal_factory_sha256']
 return a

def main(output,opt,preflight,long_duration=False,native=False):
 actor=scope(long_duration);driver=LONG_DRIVER if long_duration else DRIVER
 if native:
  from tests.nomacro_science76.native_cache76 import OriginalNative75Cache
  ar=OriginalNative75Cache(opt);prefix=''
 else:ar=RetainedArchive(PIN);prefix='cold-'+opt+'-v'+('3' if opt=='O0' else '1')+'/'
 old=json.loads(ar.read(prefix+'BUILD.json'));assert old['actual_source']==('a2e747460efb6f1a3846cc0dcad0f927bf7bf242' if native else '06edb46822afe5ad895e70d553acd8a129b825d1')
 physics={p:h for p,h in old['source_sha256'].items() if p!=OLD_DRIVER};assert len(physics)==30
 source=blobs(actor,[*physics,driver]);models={p:H(v) for p,v in source.items()}
 assert {p:models[p] for p in physics}==physics=={p:H(v) for p,v in blobs(BASE,physics).items()}
 import sys
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(driver);assert {p.relative_to(R).as_posix() for p in units}==set(models) and len(units)==31
 selected='SELECT_LONG_V1.json' if long_duration else 'SELECT_LOCAL_V1.json'
 selection=json.loads(git('show',actor+':tests/nomacro_science76/'+selected));assert selection['actual_new_compiles_per_opt']==1 and selection['actual_reused_physical_objects_per_opt']==30
 if native:
  selected_native=json.loads(git('show',actor+':tests/nomacro_science76/SELECT_NATIVE76.json'))
  assert selected_native['stage']=='ACTUAL_NATIVE_TEMPORAL76_SELECTED' and selected_native['source_sha256'][driver]==models
 compiler=pathlib.Path(shutil.which('gfortran')).resolve() if native else pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 hot_steps=42 if long_duration else 39
 if preflight:print(json.dumps(dict(status='PREFLIGHT_ONLY',actual_source=actor,unchanged_physical_objects=30,driver_compiles=1,main_new_hot_intervals=hot_steps,targeted_cold_replay_intervals=1,duration_scale=10 if long_duration else 1,unmodified_coarse_infiltration_periods_repeated=0)));return
 assert not output.exists();output.mkdir()
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)]
 report=dict(status='BUILDING',actual_source=actor,optimization=opt,native_actor=native,duration_scale=10 if long_duration else 1,source_sha256=models,retained_provider=ar.pin,provider_prefix=prefix,actual_retained_physical_producer=old['actual_source'],compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,selected_main_hot_intervals=hot_steps,targeted_cold_replay_intervals=1,unmodified_coarse_infiltration_periods_repeated=0,reused_objects={},events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 save();objects=[]
 for name in ar.manifest['files']:
  if name.startswith(prefix) and pathlib.PurePosixPath(name).name.endswith(('.mod','.smod')):(output/pathlib.PurePosixPath(name).name).write_bytes(ar.read(name))
 for p,row in old['reused_objects'].items():
  name=prefix+pathlib.PurePosixPath(row['member']).name;b=ar.read(name);assert H(b)==row['sha256'];obj=output/pathlib.PurePosixPath(name).name;obj.write_bytes(b);objects.append(obj);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 for j,p in enumerate(NEW75):
  name=prefix+'new'+str(j)+'.o';b=ar.read(name);obj=output/('new'+str(j)+'.o');obj.write_bytes(b);objects.append(obj);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 assert len(objects)==30 and set(report['reused_objects'])==set(physics)
 coarse={}
 for name in ['N2_hot.stdout',*[f'N2-hot/step{step}-{kind}.bin' for step in [1,2,3] for kind in ['before','accepted']]]:
  b=ar.read(prefix+name);coarse[name]=dict(member=prefix+name,bytes=len(b),sha256=H(b))
 (output/'REUSED_COARSE75.json').write_text(json.dumps(dict(pin=ar.pin,actual_source=old['actual_source'],members=coarse,no_model_replay=True),indent=2)+'\n')
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,kind,cwd,limit):
  save();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(out);(output/(kind+'.stderr')).write_bytes(err)
  event.update(kind=kind,command=list(map(str,argv)),working_directory=str(cwd),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err),actual_source=actor);report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 assert (R/driver).read_bytes().replace(b'\r\n',b'\n')==source[driver]
 obj=output/'driver76.o';run([compiler,*flags,'-c',R/driver,'-o',obj],'compile_driver',output,60);report['actual_compiles']=1
 exe=output/'temporal76.exe';run([compiler,*flags,*objects,obj,'-o',exe],'link',output,30);report['actual_links']=1;report['executable_sha256']=H(exe.read_bytes())
 for scenario,levels in [('infiltration',[1,2,4] if long_duration else [2,4]),('extraction',[1,2,4])]:
  for refinement in levels:
   name=scenario+'_r'+str(refinement);d=output/name;d.mkdir();report['actual_model_processes']+=1
   run([exe,refinement,scenario,'unused',0],name,d,120)
   assert (d/'step1-before.bin').read_bytes()==ar.read(prefix+'N2-hot/step1-before.bin'),'Nonliteral constructor/initial native frame'
 name='extraction_r4_cold_step2';d=output/name;d.mkdir();report['actual_model_processes']+=1
 run([exe,4,'extraction',output/'extraction_r4/step2-before.bin',2],name,d,120)
 for suffix in ['before','accepted']:assert (d/('step2-'+suffix+'.bin')).read_bytes()==(output/'extraction_r4'/('step2-'+suffix+'.bin')).read_bytes()
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=ar.pin,exact_read_members=ar.read_rows),indent=2)+'\n')
 assert actor==scope(long_duration);report['status']='TEMPORAL76_EXECUTED_INDEPENDENT_BALANCE_AND_CONVERGENCE_READ_PENDING';save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','selected_main_hot_intervals','targeted_cold_replay_intervals','unmodified_coarse_infiltration_periods_repeated']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--long-duration',action='store_true');p.add_argument('--native-original-cache',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only,a.long_duration,a.native_original_cache)
