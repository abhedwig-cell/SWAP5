"""Compile literal E08 plus one new actual-water adapter; no old hydraulic replay."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
def build(requests,out,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert out.is_dir() and not any(out.iterdir());manifest=json.loads((requests/'REQUESTS96.json').read_bytes());assert len(manifest['source_bindings'])==36 and manifest['original_models_or_periods_reexecuted']==0
 paths=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','tests/nomacro_science96/actual_water_e08_96.f90'];units={p:git('show','HEAD:'+p) for p in paths}
 for p in paths[:3]:assert units[p]==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+p)
 assert git('show',manifest['actual_preparation_source']+':tests/nomacro_science96/make_requests96.py')==git('show','HEAD:tests/nomacro_science96/make_requests96.py')
 copied=out/'requests';copied.mkdir();(copied/'REQUESTS96.json').write_bytes((requests/'REQUESTS96.json').read_bytes())
 for row in manifest['requests']:
  b=(requests/row['file']).read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256'];(copied/row['file']).write_bytes(b)
 for p,b in units.items():(out/Path(p).name).write_bytes(b)
 compiler=Path(shutil.which('gfortran')).resolve();flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];report=dict(status='BEFORE_ACTUAL96_CONSERVATIVE_TRIAL_BUILD',actual_source=actor,input_preparation_source=manifest['actual_preparation_source'],request_manifest_sha256=H((requests/'REQUESTS96.json').read_bytes()),requests=manifest['requests'],source_sha256={p:H(b) for p,b in units.items()},all_three_E08_physical_sources_literal_to_qualified92=True,compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version'],text=True),compiler_identity_queries=1,optimization=opt,flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,actual_E08_trial_calls=0,original_hydraulic_thermal_or_project_periods_reexecuted=0,events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(out/'BUILD96.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(cmd,label):
  persist();start=time.monotonic()
  try:q=subprocess.run(list(map(str,cmd)),cwd=out,capture_output=True,timeout=60);stdout,stderr=q.stdout,q.stderr;event=dict(returncode=q.returncode,censored=False)
  except subprocess.TimeoutExpired as e:stdout,stderr=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored=True)
  (out/(label+'.stdout')).write_bytes(stdout);(out/(label+'.stderr')).write_bytes(stderr);event.update(argv=list(map(str,cmd)),seconds=time.monotonic()-start,label=label);report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  persist();assert event['returncode']==0,(label,stderr.decode(errors='replace')[-2500:]);return stdout
 persist()
 for p in paths:
  report['actual_compiles']+=1;run([compiler,*flags,'-c',Path(p).name],Path(p).stem+'.compile')
 exe=out/'actual96.exe';report['actual_links']=1;run([compiler,*flags,*[Path(p).with_suffix('.o').name for p in paths],'-o',exe],'link');results=out/'results';results.mkdir();report['actual_model_processes']=1
 stdout=run([exe,copied,results,len(manifest['requests'])],'trials');assert b'ACTUAL96_UNCHANGED_E08_REAL_WATER_CORRECTIONS_AND_ORIGINAL_WATER_REFUSALS' in stdout
 files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in results.iterdir()};assert len(files)==len(manifest['requests'])
 report.update(status='ACTUAL96_UNCHANGED_E08_REAL_WATER_TRIALS_COMPLETE_INDEPENDENT_BALANCE_READ_PENDING',actual_E08_trial_calls=len(files),positive_correction_calls=manifest['unique_positive_requests'],original_water_refusal_calls=manifest['unique_negative_requests'],result_files=files,compiled_objects={Path(p).with_suffix('.o').name:H((out/Path(p).with_suffix('.o').name).read_bytes()) for p in paths},module_sha256={p.name:H(p.read_bytes()) for p in out.glob('*.mod')},executable_sha256=H(exe.read_bytes()))
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');persist();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','actual_E08_trial_calls','positive_correction_calls','original_water_refusal_calls']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--requests',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.requests,a.output,a.opt)
