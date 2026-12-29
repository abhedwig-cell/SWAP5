"""One read-only observer and one fixture compile;38 exact current81 physical objects."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='2880f45a1148637efe19ff65bdb57f54e7509b33'
TARGET='tests/nomacro_science85/phase_root_persistent85.f90'
ADAPTER='src/adapter/mod_reference_root_energy_observer85.f90'
PIN=dict(data='c187cdced33ffc1e5c417e8a372d0f18424ca765',path='integration/nomacro-science81/RAW/SCIENCE81_COMPLETE_LOCAL_POINT_FAMILY_COLD_LIQUID_SKIN_ENERGY_AND_PRESERVATION_V1.zip',sha256='0e9a151fae816dbdf40a0b9b76a2a65147af793a0c56fa3ba44c2ee0ea4b0455')
SHARED=['src/solver/mod_b110_dynamic_top_boundary_provider.f90','src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_surface_port_energy71.f90','src/process/mod_surface_gas_energy63.f90']

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 assert git('show',actor+':'+ADAPTER)==git('show','10c81db3a01e277dd960db8b28769bdfba09e087:'+ADAPTER),'Changed prospectively bound read-only observer'
 delta=git('diff','--name-only',BASE,actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science85/','integration/nomacro-science85/')) or p in [ADAPTER,'.github/workflows/nomacro-science85.yml'] for p in delta),delta
 d=json.loads(git('show',actor+':tests/nomacro_science85/PERSISTENT_FIXTURE_DERIVATION_V1.json'));assert d['parent']=='56ccc770738565dbe5de09221df15daf454e1abe'
 body=git('show',d['parent']+':'+d['original_path']).decode();assert H(body.encode())==d['original_sha256']
 for row in d['replacements']:assert body.count(row['old'])==row['count'];body=body.replace(row['old'],row['new'])
 assert H(body.encode())==d['new_sha256'] and body.encode()==git('show',actor+':'+TARGET)
 return actor

def main(output,opt,preflight):
 actor=scope();selection=json.loads(git('show',actor+':tests/nomacro_science85/SELECT_PERSISTENT_V1.json'));assert opt in selection['optimizations']
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 paths=[p.relative_to(R).as_posix() for p in closure(TARGET)[0]];assert len(paths)==40
 source={p:H(v) for p,v in blobs(actor,paths).items()};assert source==selection['source_sha256']
 ar=RetainedArchive(PIN);prefix='coupled-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'));oldpaths=list(old['source_sha256'])
 assert old['actual_source']=='696d19ffcc5460c108d85a9402adacebff3ea989' and old['actual_compiles']==1 and old['actual_model_processes']==4
 rows={}
 for path in paths:
  if path in [TARGET,ADAPTER]:continue
  assert source[path]==old['source_sha256'][path]
  if path in SHARED:
   j=SHARED.index(path);leaf='cached-point'+str(j)+'.o' if j<4 else 'cached-shared'+str(j-3)+'.o'
  else:leaf='object'+str(oldpaths.index(path))+'.o'
  body=ar.read(prefix+leaf);rows[path]=dict(member=prefix+leaf,sha256=H(body),body=body)
 assert len(rows)==38
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256'];runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 if preflight:print(json.dumps(dict(status='EXACT85_PERSISTENT40_SOURCE_AND38_LITERAL_SHARED_PRODUCTS_PREFLIGHT_PASS',actual_source=actor,new_compiles=2,links=1,selected_model_processes=2,compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 report=dict(status='BUILDING_PERSISTENT85',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=old['flags'],retained_current_local81=PIN,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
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
 report.update(status='LOCAL85_PERSISTENT_FROZEN_ROOT_RETENTION_AND_COOLING_EXECUTED_INDEPENDENT_READ_PENDING',baseline_accepted_coupling_previews=counts,additional_refusal_retry_calls='Actual printed call counts; baseline counts exclude negative/retry calls.');flush()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
