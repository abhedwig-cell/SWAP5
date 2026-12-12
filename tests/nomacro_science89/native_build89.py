"""Three tiny literal/new leaf units; no soil/skin/heat model periods."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2]
BASE='15091233db0c439476bfcd9b9be4ce573044a903'
TARGET='tests/nomacro_science89/cold_root_leaf_driver89.f90'
KERNEL='src/process/mod_cold_root_warm_leaf89.f90'

def leaf_closure():
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 raw=[p.relative_to(R).as_posix() for p in closure(TARGET)[0]];external='src/legacy/b1_10_port/headcalc.f90'
 # The general project builder appends this external solver unconditionally.
 # These three leaf-only units contain no HeadCalc call or reference.
 assert raw.count(external)==1
 paths=[p for p in raw if p!=external]
 assert set(paths)=={'src/process/mod_dry_canopy_energy19.f90',KERNEL,TARGET}
 assert all('headcalc' not in (R/p).read_text().lower() for p in paths)
 return paths

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science89/','integration/nomacro-science89/')) or p in [KERNEL,'.github/workflows/nomacro-science89.yml'] for p in delta),delta
 old,now=tree(BASE),tree(actor)
 for p,entry in old.items():
  if p.startswith(('src/','app/','reference/')):assert now[p]==entry,p
 assert [p for p in sorted(set(now)-set(old)) if p.startswith('src/')]==[KERNEL]
 return actor

def main(output,opt,preflight):
 actor=scope();selection=json.loads(git('show',actor+':tests/nomacro_science89/SELECT_NATIVE89.json'));assert selection['optimizations']==['O0','O2']
 paths=leaf_closure();assert len(paths)==3
 source={p:H(v) for p,v in blobs(actor,paths).items()};assert source==selection['source_sha256']
 prior=json.loads(git('show',actor+':integration/nomacro-science89/UNCHANGED_PRIOR_CUSTODY_V1.json'));pin=prior['pins']['local88'];ar=RetainedArchive(pin);old=json.loads(ar.read('local-'+opt+'/BUILD.json'))
 fc=Path(shutil.which('gfortran')).resolve();assert fc.is_file();identity_queries=[]
 def query(args):
  q=subprocess.run([str(fc),*args],capture_output=True,timeout=30);identity_queries.append(dict(command=[str(fc),*args],returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace')));assert q.returncode==0;return q.stdout.decode().strip()
 version=query(['--version']);runtime={};runtime_paths={}
 if os.name=='nt':
  candidates=set()
  for pattern in ['libgfortran-*.dll','libquadmath-*.dll','libgcc_s_*.dll','libwinpthread-*.dll','libgomp-*.dll']:candidates.update(fc.parent.glob(pattern))
  assert any(v.name.startswith('libgfortran-') for v in candidates) and any(v.name.startswith('libquadmath-') for v in candidates)
  for v in sorted(candidates):runtime[v.name]=H(v.read_bytes());runtime_paths[v.name]=str(v)
 else:
  names=['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']+(['libgomp.so.1'] if '-fopenmp' in old['flags'] else [])
  for name in names:
   v=Path(query(['-print-file-name='+name])).resolve();assert v.is_file();runtime[name]=H(v.read_bytes());runtime_paths[name]=str(v)
 local_qualification=RetainedArchive(selection['local_qualified_custody']);assert local_qualification.manifest['counts']['coherent_reader_corruptions_refused']==68 and local_qualification.manifest['counts']['new_soil_skin_heat_periods']==0
 assert local_qualification.manifest['whole_SWAP_energy_qualified'] is local_qualification.manifest['whole_crop_energy_qualified'] is False
 context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt;bindings=json.loads(git('show',actor+':'+selection['input_bindings_path']));row=bindings['contexts'][context];original=git('show',actor+':'+row['path']);assert len(original)==row['bytes']==608 and H(original)==row['sha256']
 if preflight:print(json.dumps(dict(status='EXACT89_DECLARED_SOURCE_COMPILER_RUNTIME_AND_RETAINED_ROOT_INPUT_PREFLIGHT_PASS',actual_source=actor,optimization=opt,source_files=3,selected_compiles=3,selected_links=1,selected_leaf_fixture_processes=1,selected_new_leaf_calls=73,selected_old_leaf_calls=7,new_heat_periods=0,compiler_executions=len(identity_queries),model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING_NATIVE_LEAF89',native_actor=True,actual_producer_platform=sys.platform,no_compiler_product_ABI_reuse=True,all_three_objects_fresh_current_compiler=True,compiler_version=version,compiler_identity_queries=identity_queries,actual_GNU_runtime_paths=runtime_paths,local_qualified_custody=selection['local_qualified_custody'],actual_source=actor,optimization=opt,input_context=context,source_sha256=source,compiler_sha256=H(fc.read_bytes()),compiler_flags_recipe_compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=old['flags'],compiler_recipe_source=pin,input_source_path=row['path'],input_sha256=H(original),events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,observed_new_leaf_start_markers=[],observed_old_leaf_start_markers=[],new_soil_skin_heat_periods=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'INPUT89.bin').write_bytes(original)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label):
  assert actor==scope();flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=120);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=120)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if label=='model':
   lines=out.decode(errors='replace').splitlines();report['observed_new_leaf_start_markers']=[int(s.split()[1]) for s in lines if s.startswith('ACTUAL_NEW_LEAF_CALL ')];report['observed_old_leaf_start_markers']=[int(s.split()[1]) for s in lines if s.startswith('ACTUAL_OLD_WARM_LEAF_CALL ')]
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 objects=[]
 for j,path in enumerate(paths):
  obj=output/('object'+str(j)+'.o');report['actual_compiles']+=1;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/path,'-o',obj],'compile_'+str(j));objects.append(obj)
 exe=output/'cold_root_leaf89.exe';report['actual_links']=1;run([fc,*old['flags'],*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes())
 report['actual_model_processes']=1;run([exe,'INPUT89.bin'],'model')
 lines=(output/'model.stdout').read_text().splitlines();assert lines[0]=='SCIENCE89_ACTUAL_RETAINED_COLD_LIQUID_ROOT_TO_WARM_DRY_LEAF_V1' and lines[-1]=='BOUNDED89_COLD_LIQUID_ROOT_WARM_DRY_LEAF_ONLY_NO_SOIL_OR_HEAT_REPLAY'
 assert report['observed_new_leaf_start_markers']==list(range(1,74)) and report['observed_old_leaf_start_markers']==list(range(1,8))
 assert lines[-2].split()==['ACTUAL89_COUNTS','73','7','33','33','6','1']
 assert len(list(output.glob('*.bin')))==161 and actor==scope()
 report.update(status='NATIVE89_COLD_ROOT_WARM_DRY_LEAF_EXECUTED_INDEPENDENT_FULL_ENERGY_READ_PENDING',actual_new_leaf_calls=73,actual_old_leaf_calls=7,actual_refusals=33,exact_direct_retries=33,selected_actual_root_cases=6,warm_legacy_full_result_preservation_pairs=1);flush();print(json.dumps({k:report[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','actual_new_leaf_calls','actual_refusals','new_soil_skin_heat_periods']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
