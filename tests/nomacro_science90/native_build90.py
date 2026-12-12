"""Fresh current-host45-unit persistent joint transaction; no compiler product ABI reuse."""
import argparse,json,os,re,subprocess,sys,time,shutil
from tests.nomacro_science90.native_prior90 import OriginalLeaf89,original_soil87
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2]
BASE='1c6ff128b0cf727ae92f213d8ca2632baba3be72'
OLD='tests/nomacro_science87/root_point_persistent87.f90'
FRESH=['src/process/mod_dry_canopy_energy19.f90','src/process/mod_cold_root_warm_leaf89.f90','tests/nomacro_science90/retained_frozen_surface87.f90','tests/nomacro_science90/joint_soil_leaf90.f90','tests/nomacro_science90/persistent_joint_driver90.f90']

def paths90():
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 old=[p.relative_to(R).as_posix() for p in closure(OLD)[0]];assert len(old)==41 and old[-1]==OLD
 paths=old[:-1]+FRESH;assert len(paths)==len(set(paths))==45;return paths

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 for p in ['src','app','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 b=json.loads(git('show',actor+':tests/nomacro_science90/SOIL87_MODULE_PREFIX_BINDING_V1.json'));raw=git('show',BASE+':'+b['original_path']);assert H(raw)==b['original_whole_file_sha256']
 prefix=raw[:b['prefix_bytes']];assert H(prefix)==b['prefix_sha256'] and prefix==git('show',actor+':'+b['new_path'])
 d=json.loads(git('show',actor+':tests/nomacro_science90/DRIVER_DERIVATION_V1.json'));s=raw.decode();s=s[s.index('\nprogram coupled_surface_driver87'):]
 for v in d['replacements']:assert s.count(v['old'])==v['count'];s=s.replace(v['old'],v['new'])
 assert H(s.encode())==d['new_sha256'] and s.encode()==git('show',actor+':'+d['new_path'])
 sel=json.loads(git('show',actor+':tests/nomacro_science90/SELECT_LOCAL90_V1.json'));paths=paths90();assert {p:H(v) for p,v in blobs(actor,paths).items()}==sel['source_sha256']
 assert sel['optimizations']==['O0','O2'] and sel['selected_new_compiles_per_opt']==5 and sel['qualified_reused_objects_per_opt']==40
 return actor,sel,paths

def main(output,opt,preflight):
 actor,selection,paths=scope();context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt
 declaration=json.loads(git('show',actor+':tests/nomacro_science90/SELECT_NATIVE90.json'));local=RetainedArchive(declaration['local_qualified_custody']);assert local.manifest['counts']['coherent_reader_corruptions_refused']==54 and local.manifest['counts']['actual_post_soil_leaf_refusals']==4
 flags_provider=OriginalLeaf89(context);old=flags_provider.build;provider=dict(flags=old['flags']);objects=[]
 fc=Path(shutil.which('gfortran')).resolve();assert fc.is_file();identity_queries=[]
 def query(args):
  p=subprocess.run([str(fc),*args],capture_output=True,check=True,env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH','')},timeout=30);identity_queries.append(dict(command=[str(fc),*args],returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr)));return p.stdout.decode().strip()
 version=query(['--version']);runtime={};runtime_paths={}
 if os.name=='nt':
  for p in sorted(fc.parent.glob('*.dll')):runtime[p.name]=H(p.read_bytes());runtime_paths[p.name]=str(p)
  assert all(name in runtime for name in ['libgfortran-5.dll','libquadmath-0.dll'])
 else:
  for name in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']+(['libgomp.so.1'] if '-fopenmp' in old['flags'] else []):
   p=Path(query(['-print-file-name='+name])).resolve();assert p.is_file();runtime[name]=H(p.read_bytes());runtime_paths[name]=str(p)
 if preflight:
  print(json.dumps(dict(status='NATIVE90_CURRENT_COMPILER_RUNTIME_AND45_FRESH_UNITS_PREFLIGHT_PASS',actual_source=actor,input_context=context,selected_compiles=45,compiler_product_ABI_reuse=False,selected_links=1,selected_model_processes=6,selected_committed_intervals=10,selected_actual_joint_trials=14,compiler_identity_queries=len(identity_queries),model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING_NATIVE90',native_actor=True,actual_producer_platform=sys.platform,input_context=context,actual_source=actor,optimization=opt,source_sha256=selection['source_sha256'],compiler_sha256=H(fc.read_bytes()),compiler_version=version,compiler_identity_queries=identity_queries,actual_GNU_runtime_paths=runtime_paths,adjacent_GNU_runtime_files=runtime,flags=provider['flags'],compiler_flags_recipe_compiler_sha256=old['compiler_sha256'],compiler_flags_recipe_native89=flags_provider.descriptor,all45_objects_fresh_current_compiler=True,no_compiler_product_ABI_reuse=True,reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,observed_joint_trial_starts=[],committed_intervals=0,events=[],whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,excluded_pair_actual_selections=0)

 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  assert scope()[0]==actor;flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=300);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=300)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if label.endswith(('_hot','_cold2','_cold3')):
   starts=[s.strip() for s in out.decode(errors='replace').splitlines() if s.strip().startswith('ACTUAL90_JOINT_TRIAL_START')];report['observed_joint_trial_starts'].append(dict(process=label,markers=starts))
  report['committed_intervals']=len([p for p in output.glob('*/step*-accepted.bin') if re.fullmatch(r'step[1-3]-accepted\.bin',p.name)])
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 for j,path in enumerate(paths):
  obj=output/('fresh'+str(j)+'.o');report['actual_compiles']+=1
  run([fc,*provider['flags'],'-J'+str(output),'-I'+str(output),'-c',R/path,'-o',obj],'compile_'+str(j),output);objects.append(obj)
 exe=output/'persistent_joint90.exe';report['actual_links']=1;run([fc,*provider['flags'],*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 prior=original_soil87(context,opt);prefix='';report['original_native87_provider']=prior.descriptor;flush()
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold2=output/(scenario+'-cold2');cold2.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',hot/'step2-before.bin','2'],scenario+'_cold2',cold2)
  cold3=output/(scenario+'-cold3');cold3.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',cold2/'step2-accepted.bin','3'],scenario+'_cold3',cold3)
  for directory,steps in [(hot,[1,2,3]),(cold2,[2]),(cold3,[3])]:
   for step in steps:
    for kind in ['before','accepted']:
     body=(directory/f'step{step}-soil-{kind}.bin').read_bytes();assert body==prior.read(prefix+directory.name+f'/step{step}-{kind}.bin'),('new successful soil subset differs from retained87',scenario,directory.name,step,kind)
  for step,cold in [(2,cold2),(3,cold3)]:
   for kind in ['before','accepted']:assert (hot/f'step{step}-{kind}.bin').read_bytes()==(cold/f'step{step}-{kind}.bin').read_bytes()
   for kind in ['leaf-request','leaf-result']:assert (hot/f'step{step}-{kind}.bin').read_bytes()==(cold/f'step{step}-{kind}.bin').read_bytes()
 assert report['actual_model_processes']==6 and report['committed_intervals']==10 and sum(len(v['markers']) for v in report['observed_joint_trial_starts'])==14
 assert actor==scope()[0]
 report.update(status='NATIVE90_PERSISTENT_SOIL_SKIN_COLD_ROOT_WARM_LEAF_HOT_COLD_AND_POST_SOIL_LEAF_REFUSAL_EXECUTED_INDEPENDENT_READ_PENDING',actual_joint_trial_calls=14,actual_post_soil_leaf_refusals=2,exact_direct_retry_full_joint_images=2,exact_own_hot_chained_cold_full_joint_image_pairs=8,exact_own_hot_chained_cold_leaf_request_result_pairs=8,retained87_native_subset_pairs_checked=20,new_joint_soil_skin_heat_trial_periods=14,old_separate_baseline_periods_repeated=0);flush()
 print(json.dumps({k:report[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','committed_intervals','actual_joint_trial_calls']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
