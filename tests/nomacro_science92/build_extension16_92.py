"""One fresh local driver;44 actually retained unchanged source/compiler products."""
import argparse,json,os,re,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science92.scope_extension16_92 import scope,DRIVER
def main(output,opt,cache,preflight):
 actor,sel=scope();index=json.loads((cache/'CACHE92_V1.json').read_bytes());provider=index['contexts'][opt];fc=Path('C:/msys64/ucrt64/bin/gfortran.exe')
 assert H(fc.read_bytes())==provider['compiler_sha256'] and {n:H((fc.parent/n).read_bytes()) for n in provider['adjacent_GNU_runtime_files']}==provider['adjacent_GNU_runtime_files']
 assert len(provider['objects'])==44 and len(provider['modules'])==69
 for row in provider['objects']:
  assert row['source_sha256']==sel['source_sha256'][row['source']] and H((cache/opt/row['cache_file']).read_bytes())==row['sha256']
 for name,row in provider['modules'].items():assert H((cache/opt/name).read_bytes())==row['sha256']
 if preflight:
  print(json.dumps(dict(status='LOCAL92_PROSPECTIVE_ONE_COMPILE44_OBJECT_SOURCE_AND_CURRENT_ABI_PREFLIGHT_PASS',actual_source=actor,optimization=opt,compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 report=dict(status='BUILDING_LOCAL92',actual_source=actor,optimization=opt,source_sha256=sel['source_sha256'],literal_reader_dependency_sha256=sel['literal_reader_dependency_sha256'],compiler_sha256=provider['compiler_sha256'],adjacent_GNU_runtime_files=provider['adjacent_GNU_runtime_files'],flags=provider['flags'],retained_input_cache=dict(manifest_sha256=H((cache/'CACHE92_V1.json').read_bytes()),provider=provider),actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,events=[],whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,absolute_temporal_accuracy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=300);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=300)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  report['committed_intervals']=len([p for p in output.glob('*/step*-accepted.bin') if re.fullmatch(r'step[0-9]+-accepted\.bin',p.name)])
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 obj=output/'driver92.o';report['actual_compiles']=1;run([fc,*provider['flags'],'-J'+str(output),'-I'+str(output),'-I'+str(cache/opt),'-c',R/DRIVER,'-o',obj],'compile_driver',output)
 exe=output/'temporal_joint92.exe';report['actual_links']=1;run([fc,*provider['flags'],*[cache/opt/row['cache_file'] for row in provider['objects']],obj,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for scenario in sel['scenarios']:
  for refinement in sel['refinements']:
   folder=output/(scenario+'-r'+str(refinement));folder.mkdir();report['actual_model_processes']+=1;run([exe,scenario,str(refinement)],folder.name,folder)
 assert report['actual_model_processes']==2 and report['committed_intervals']==96 and scope()[0]==actor
 report.update(status='LOCAL92_R16_TEMPORAL_JOINT_ENERGY_TRAJECTORIES_EXECUTED_INDEPENDENT_READ_PENDING',old_separate_baseline_periods_repeated=0);flush()
 print(json.dumps({k:report[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.cache.resolve(),a.preflight_only)
