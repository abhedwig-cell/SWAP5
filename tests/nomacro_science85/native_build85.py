"""One research fixture compile;38 exact current local81 physical objects."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science85.build_persistent85 import R,TARGET,ADAPTER,SHARED,scope
from tests.nomacro_science82.native_cache82 import OriginalNative81Cache,PRODUCER

def main(output,opt,preflight):
 actor=scope();selection=json.loads(git('show',actor+':tests/nomacro_science85/SELECT_NATIVE85.json'));assert opt in selection['optimizations']
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 paths=[p.relative_to(R).as_posix() for p in closure(TARGET)[0]];assert len(paths)==40
 source={p:H(v) for p,v in blobs(actor,paths).items()};assert source==selection['source_sha256']
 ar=OriginalNative81Cache(opt);prefix='';old=json.loads(ar.read('BUILD.json'));oldpaths=list(old['source_sha256'])
 assert old['actual_source']==PRODUCER and old['actual_compiles']==7 and old['actual_model_processes']==4
 rows={}
 for path in paths:
  if path in [TARGET,ADAPTER]:continue
  assert source[path]==old['source_sha256'][path]
  if path in SHARED:
   leaf='new'+str(SHARED.index(path))+'.o'
  else:leaf='object'+str(oldpaths.index(path))+'.o'
  body=ar.read(prefix+leaf);rows[path]=dict(member=prefix+leaf,sha256=H(body),body=body)
 assert len(rows)==38
 fc=Path(shutil.which('gfortran')).resolve();assert H(fc.read_bytes())==old['compiler_sha256'];runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 if preflight:print(json.dumps(dict(status='EXACT85_PERSISTENT40_SOURCE_AND38_LITERAL_SHARED_PRODUCTS_PREFLIGHT_PASS',actual_source=actor,new_compiles=2,links=1,selected_model_processes=2,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING_PERSISTENT85',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=old['flags'],retained_current_native81=ar.pin,native_actor=True,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for path,row in rows.items():
  body=row.pop('body');obj=output/('object'+str(paths.index(path))+'.o');obj.write_bytes(body);objects.append(obj);report['reused_objects'][path]=row
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   body=ar.read(name);leaf=Path(name).name;(output/leaf).write_bytes(body);report['original_modules'][leaf]=dict(member=name,sha256=H(body))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=300);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=300)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event);report['committed_intervals']=len(list(output.glob('*/step*-accepted.bin')))
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 adapter_obj=output/'observer85.o';report['actual_compiles']=1;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/ADAPTER,'-o',adapter_obj],'compile_observer',output);objects.append(adapter_obj)
 obj=output/'fixture85.o';report['actual_compiles']=2;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/TARGET,'-o',obj],'compile_fixture',output)
 exe=output/'phase_root85.exe';report['actual_links']=1;run([fc,*old['flags'],*objects,obj,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 hot=output/'frozen-hot';hot.mkdir();report['actual_model_processes']+=1;run([exe,'frozen','hot'],'frozen_hot',hot)
 cold=output/'frozen-cold2';cold.mkdir();report['actual_model_processes']+=1;run([exe,'frozen','cold',hot/'step1-accepted.bin','2'],'frozen_cold2',cold)
 for kind in ['before','accepted']:assert (hot/('step2-'+kind+'.bin')).read_bytes()==(cold/('step2-'+kind+'.bin')).read_bytes()
 assert report['committed_intervals']==3 and actor==scope()
 lines=(output/'frozen_hot.stdout').read_text().splitlines();counts=[list(map(int,s.split()[1:])) for s in lines if s.lstrip().startswith('ACTUAL_MELT_COUPLING')];assert len(counts)==2 and all(1<=v[0]<=16 and v[0]==v[1]==v[2] for v in counts)
 assert [s.split() for s in lines if s.lstrip().startswith('ACTUAL_MIXED_PHASE_RETENTION_EXPORT')]==[['ACTUAL_MIXED_PHASE_RETENTION_EXPORT','1']]
 assert [s.split() for s in lines if s.lstrip().startswith('ACTUAL_MIXED_PHASE_COOLING_NO_EXPORT')]==[['ACTUAL_MIXED_PHASE_COOLING_NO_EXPORT','1']]
 (output/'COMPILER_INPUT_CUSTODY85.json').write_text(json.dumps(dict(original81=dict(pin=ar.pin,exact_read_members=ar.read_rows)),indent=2)+'\n')
 report.update(status='LOCAL85_PERSISTENT_FROZEN_ROOT_RETENTION_AND_COOLING_EXECUTED_INDEPENDENT_READ_PENDING',baseline_accepted_coupling_previews=counts,additional_refusal_retry_calls='Actual printed call counts; baseline counts exclude negative/retry calls.');flush()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
