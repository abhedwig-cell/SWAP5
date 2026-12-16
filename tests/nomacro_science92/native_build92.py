"""Fresh current-host45-unit builds; no historical compiler products or periods."""
import argparse,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science92.native_scope92 import scope
def main(output,opt,preflight):
 actor,sel=scope();context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt;flags=sel['original_native90_flags']['contexts'][context]['flags'];fc=Path(shutil.which('gfortran')).resolve();assert fc.is_file();queries=[]
 def query(args):
  q=subprocess.run([str(fc),*args],capture_output=True,check=True,timeout=30);queries.append(dict(command=[str(fc),*args],returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)));return q.stdout.decode().strip()
 version=query(['--version']);runtime={};runtime_paths={}
 if os.name=='nt':
  for path in sorted(fc.parent.glob('*.dll')):runtime[path.name]=H(path.read_bytes());runtime_paths[path.name]=str(path)
  assert all(n in runtime for n in ['libgfortran-5.dll','libquadmath-0.dll'])
 else:
  for n in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1','libgomp.so.1']:
   path=Path(query(['-print-file-name='+n])).resolve();assert path.is_file();runtime[n]=H(path.read_bytes());runtime_paths[n]=str(path)
 if preflight:
  print(json.dumps(dict(status='NATIVE92_FRESH45_UNIT_CURRENT_COMPILER_AND_EXACT_MODEL_BODY_PREFLIGHT_PASS',actual_source=actor,input_context=context,actual_compiles=0,actual_links=0,compiler_identity_queries=len(queries),model_executions=0)));return
 assert not output.exists();output.mkdir(parents=True)
 report=dict(status='BUILDING_NATIVE92',actual_source=actor,native_actor=True,input_context=context,optimization=opt,source_sha256=sel['source_sha256'],literal_reader_dependency_sha256=sel['literal_reader_dependency_sha256'],compiler_sha256=H(fc.read_bytes()),compiler_version=version,compiler_identity_queries=queries,current_runtime_files=runtime,current_runtime_paths=runtime_paths,flags=flags,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},all45_objects_fresh_current_compiler=True,historical_compiler_product_ABI_reuse=False,reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,events=[],whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,absolute_temporal_or_continuum_accuracy_certified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');flush();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=300);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=300)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  report['committed_intervals']=len([p for p in output.glob('*/step*-accepted.bin') if re.fullmatch(r'step[0-9]+-accepted\.bin',p.name)])
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 objects=[];report['compiled_objects']={}
 for j,path in enumerate(sel['source_sha256']):
  obj=output/('object'+str(j)+'.o');report['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/path,'-o',obj],'compile_'+str(j),output);objects.append(obj);report['compiled_objects'][path]=dict(file=obj.name,sha256=H(obj.read_bytes()))
 report['fresh_modules']={p.name:H(p.read_bytes()) for p in output.glob('*.mod')}
 exe=output/'temporal_joint92.exe';report['actual_links']=1;run([fc,*flags,*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for scenario in sel['scenarios']:
  for refinement in sel['refinements']:
   folder=output/(scenario+'-r'+str(refinement));folder.mkdir();report['actual_model_processes']+=1;run([exe,scenario,str(refinement)],folder.name,folder)
 assert report['actual_compiles']==45 and report['actual_model_processes']==10 and report['committed_intervals']==186 and scope()[0]==actor
 report.update(status='NATIVE92_FRESH45_DYADIC_TEMPORAL_JOINT_ENERGY_TRAJECTORIES_EXECUTED_INDEPENDENT_READ_PENDING',old_separate_baseline_periods_repeated=0);flush();print(json.dumps({k:report[k] for k in ['status','actual_source','input_context','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
