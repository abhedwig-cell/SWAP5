"""Persistent combined87 hot/cold; exact39 objects85 and matching O0 pilot observer."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science87.build_pilot87 import scope as pilot_scope,PIN
R=Path(__file__).resolve().parents[2];TARGET='tests/nomacro_science87/root_point_persistent87.f90';ADAPTER='src/adapter/mod_reference_root_surface_energy_observer87.f90'

def scope():
 actor=pilot_scope();d=json.loads(git('show',actor+':tests/nomacro_science87/PERSISTENT_FIXTURE_DERIVATION_V1.json'));body=git('show',d['parent']+':'+d['original_path']).decode();assert H(body.encode())==d['original_sha256']
 for row in d['replacements']:assert body.count(row['old'])==row['count'];body=body.replace(row['old'],row['new'])
 assert H(body.encode())==d['new_sha256'] and body.encode()==git('show',actor+':'+TARGET)
 return actor

def main(output,opt,preflight):
 actor=scope();selection=json.loads(git('show',actor+':tests/nomacro_science87/SELECT_PERSISTENT_V1.json'));assert selection['optimizations']==['O0','O2']
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 paths=[p.relative_to(R).as_posix() for p in closure(TARGET)[0]];assert len(paths)==41
 source={p:H(v) for p,v in blobs(actor,paths).items()};assert source==selection['source_sha256']
 ar=RetainedArchive(PIN);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'));oldpaths=list(old['source_sha256']);assert len(oldpaths)==40
 rows={}
 for path in paths:
  if path in [TARGET,ADAPTER]:continue
  assert source[path]==old['source_sha256'][path]
  leaf='observer85.o' if path=='src/adapter/mod_reference_root_energy_observer85.f90' else 'object'+str(oldpaths.index(path))+'.o'
  body=ar.read(prefix+leaf);rows[path]=dict(member=prefix+leaf,sha256=H(body),body=body)
 assert len(rows)==39
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256'];runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 pilot_pin=json.loads(git('show',actor+':integration/nomacro-science87/LOCAL_PILOT_CUSTODY_V1.json'));pilot=RetainedArchive(pilot_pin);pb=json.loads(pilot.read('pilot-O0/BUILD.json'))
 assert pb['source_sha256'][ADAPTER]==source[ADAPTER] and pilot.manifest['physical_reader_controls_refused']==22
 if opt=='O0':assert pb['compiler_sha256']==old['compiler_sha256'] and pb['flags']==old['flags'] and pb['adjacent_GNU_runtime_files']==runtime
 if preflight:print(json.dumps(dict(status='PERSISTENT87_EXACT_SOURCE_AND_QUALIFIED_PRODUCTS_PREFLIGHT_PASS',actual_source=actor,optimization=opt,new_compiles=1 if opt=='O0' else 2,qualified85_objects=39,reused_pilot_observer=opt=='O0',links=1,selected_model_processes=6,selected_committed_intervals=10,compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 report=dict(status='BUILDING_PERSISTENT87',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=old['flags'],retained_qualified_local85=PIN,retained_qualified_pilot87=pilot_pin,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for path,row in rows.items():
  body=row.pop('body');obj=output/('object'+str(paths.index(path))+'.o');obj.write_bytes(body);objects.append(obj);report['reused_objects'][path]=row
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   body=ar.read(name);leaf=Path(name).name;(output/leaf).write_bytes(body);report['original_modules'][leaf]=dict(member=name,sha256=H(body))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  assert actor==scope();flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=300);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=300)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event);report['committed_intervals']=len(list(output.glob('*/step*-accepted.bin')))
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 obj=output/'observer87.o'
 if opt=='O0':
  body=pilot.read('pilot-O0/observer87.o');obj.write_bytes(body);objects.append(obj);module='mod_reference_root_surface_energy_observer87.mod';body_mod=pilot.read('pilot-O0/'+module);(output/module).write_bytes(body_mod)
  report['reused_qualified_pilot_observer']=dict(member='pilot-O0/observer87.o',sha256=H(body),module_member='pilot-O0/'+module,module_sha256=H(body_mod),source_sha256=source[ADAPTER],actual_original_producer=pb['actual_source'])
 else:report['actual_compiles']=1;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/ADAPTER,'-o',obj],'compile_observer',output);objects.append(obj)
 obj=output/'fixture87.o';report['actual_compiles']+=1;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/TARGET,'-o',obj],'compile_fixture',output)
 exe=output/'root_point_persistent87.exe';report['actual_links']=1;run([fc,*old['flags'],*objects,obj,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold2=output/(scenario+'-cold2');cold2.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',hot/'step2-before.bin','2'],scenario+'_cold2',cold2)
  cold3=output/(scenario+'-cold3');cold3.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',cold2/'step2-accepted.bin','3'],scenario+'_cold3',cold3)
  for step,cold in [(2,cold2),(3,cold3)]:
   for kind in ['before','accepted']:assert (hot/f'step{step}-{kind}.bin').read_bytes()==(cold/f'step{step}-{kind}.bin').read_bytes()
 if opt=='O0':
  for kind in ['before','accepted']:assert (output/'frozen-hot'/('step1-'+kind+'.bin')).read_bytes()==pilot.read('pilot-O0/frozen-hot/step1-'+kind+'.bin')
  report['exact_unchanged_pilot_before_and_accepted_images']=2
 assert report['actual_model_processes']==6 and report['committed_intervals']==10 and actor==scope()
 report.update(status='LOCAL87_PERSISTENT_ROOT_DYNAMIC_FROZEN_SURFACE_HOT_AND_CHAINED_COLD_EXECUTED_INDEPENDENT_READ_PENDING',exact_own_hot_chained_cold_native_image_pairs=8);flush();print(json.dumps({k:report[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.opt,a.preflight_only)
