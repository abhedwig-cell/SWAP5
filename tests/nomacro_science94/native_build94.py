"""Fresh host compilation of13 exact retained source units; no compiler-product reuse."""
import argparse,datetime,json,os,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science94.native_scope94 import scope,ORIGINAL_UNITS,E08_UNITS
def main(output,opt,preflight=False):
 actor,sel,ar=scope();context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt
 if preflight:print(json.dumps(dict(status='NATIVE94_LITERAL13_UNIT_AND_UNCHANGED_ARITHMETIC_PREFLIGHT_PASS',actual_source=actor,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir(parents=True);fc=Path(shutil.which('gfortran')).resolve();assert fc.is_file();queries=[];runtime={};runtime_paths={}
 def query(args):
  q=subprocess.run([str(fc),*args],capture_output=True,check=True,timeout=30);queries.append(dict(command=[str(fc),*args],returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)));return q.stdout.decode().strip()
 version=query(['--version'])
 if os.name=='nt':
  for p in sorted(fc.parent.glob('*.dll')):runtime[p.name]=H(p.read_bytes());runtime_paths[p.name]=str(p)
  assert all(n in runtime for n in ['libgfortran-5.dll','libquadmath-0.dll'])
 else:
  for n in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']:
   p=Path(query(['-print-file-name='+n])).resolve();assert p.is_file();runtime[n]=H(p.read_bytes());runtime_paths[n]=str(p)
 report=dict(status='BUILDING_NATIVE94',actual_source=actor,input_context=context,optimization=opt,native_actor=True,selection_sha256=H(git('show','HEAD:tests/nomacro_science94/SELECT_NATIVE94.json')),source_unit_sha256=sel['native_unit_sha256'],compiler_path=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,compiler_identity_queries=queries,current_runtime_files=runtime,current_runtime_paths=runtime_paths,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},all13_compiler_objects_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,actual_original_thermal_steps=0,actual_E08_trials=0,events=[],whole_SWAP_energy_qualified=False,original_hydraulic_solves=0,original_project_periods=0,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(cmd,label,cwd):
  assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');flush();start=time.monotonic();utc=datetime.datetime.now(datetime.timezone.utc).isoformat();argv=list(map(str,cmd))
  try:q=subprocess.run(argv,cwd=cwd,env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=180);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=180)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=argv,seconds=time.monotonic()-start,start_UTC=utc,end_UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 for group,names in [('original',ORIGINAL_UNITS),('e08',E08_UNITS)]:
  folder=output/group;folder.mkdir();flags=sel['flags'][group][opt];b=json.loads(ar.read(('original-O0/BUILD94.json') if group=='original' else 'e08-O0/BUILD_E08_94.json'));b.update(actual_source=actor,native_actor=True,input_context=context,flags=flags,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),actual_compiles=0,actual_links=0,actual_model_processes=0,commands=[],all_compiler_objects_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,original_historical_source_identity_retained_by_exact_selected_unit_closure=True);b.pop('raw_results',None);b.pop('compiled_objects',None);b.pop('executable_sha256',None)
  objects=[]
  for name in names:
   body=ar.read(group+'-O0/'+name);assert H(body)==sel['native_unit_sha256'][group+'/'+name];(folder/name).write_bytes(body)
   obj=folder/Path(name).with_suffix('.o');cmd=[fc,*flags,'-J'+str(folder),'-I'+str(folder),'-c',folder/name,'-o',obj];b['commands'].append(list(map(str,cmd)));b['actual_compiles']+=1;report['actual_compiles']+=1;run(cmd,group+'_compile_'+name,folder);objects.append(obj)
  exe=folder/(group+'94.exe');cmd=[fc,*flags,*objects,'-o',exe];b['commands'].append(list(map(str,cmd)));b['actual_links']=1;report['actual_links']+=1;run(cmd,group+'_link',folder);results=folder/'results';results.mkdir()
  if group=='original':cmd=[exe,results]
  else:
   inputs=folder/'actual-original-inputs';inputs.mkdir();ob=json.loads((output/'original/BUILD94.json').read_bytes());b.update(original_model_source=actor,original_build_sha256=H((output/'original/BUILD94.json').read_bytes()),actual_original_inputs=ob['raw_results'])
   for name,row in ob['raw_results'].items():
    raw=(output/'original/results'/name).read_bytes();assert H(raw)==row['sha256'];(inputs/name).write_bytes(raw)
   cmd=[exe,inputs,results]
  b['commands'].append(list(map(str,cmd)));report['actual_model_processes']+=1;run(cmd,group+'_run',folder);b['actual_model_processes']=1
  if group=='original':b.update(actual_original_thermal_steps=4);report['actual_original_thermal_steps']=4
  else:b.update(actual_E08_trials=4,original_thermal_steps_reexecuted=0);report['actual_E08_trials']=4
  b.update(stage='ACTUAL_NATIVE94_FRESH_LITERAL_CLOSED_'+group.upper()+'_OUTPUTS',raw_results={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in results.iterdir()},compiled_objects={p.name:H(p.read_bytes()) for p in objects},fresh_modules={p.name:H(p.read_bytes()) for p in folder.glob('*.mod')},executable_sha256=H(exe.read_bytes()))
  assert len(b['raw_results'])==4;(folder/('BUILD94.json' if group=='original' else 'BUILD_E08_94.json')).write_text(json.dumps(b,indent=2)+'\n');report.setdefault('subrecipes',{})[group]=b
 assert report['actual_compiles']==13 and report['actual_links']==report['actual_model_processes']==2 and report['actual_original_thermal_steps']==report['actual_E08_trials']==4 and scope()[0]==actor
 report['status']='NATIVE94_FRESH13_ORIGINAL_AND_UNCHANGED_CONSERVATIVE_COMPONENTS_READ_PENDING';flush();print(json.dumps({k:report[k] for k in ['status','actual_source','input_context','actual_compiles','actual_links','actual_model_processes','actual_original_thermal_steps','actual_E08_trials']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
