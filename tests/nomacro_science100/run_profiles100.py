"""Execute only new original case0/case2 domains with exact qualified99 whole program."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science100.common100 import contract,input_text,local_provider

def run(output,opt,provider_root=None,native=False):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');c=contract()
 assert c['actual99_code_and_metadata_admission_complete'] and c['excluded_pair_actual_selections']==0
 if not output.exists():output.mkdir(parents=True)
 assert output.is_dir() and not any(output.iterdir())
 summary=dict(status='BEFORE100_QUALIFIED_PROGRAM_REUSE_VALIDATION',actual_execution_driver_source100=actor,optimization=opt,new_compiles=0,new_links=0,actual_model_processes=0,profiles=[],excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
 def persist():(output/'EXECUTION100.json').write_text(json.dumps(summary,indent=2)+'\n')
 persist()
 try:
  if native:
   from tests.nomacro_science100.native_provider100 import native_provider
   exe,proof=native_provider(output,opt)
  else:
   assert provider_root is not None;exe,proof=local_provider(provider_root,opt)
 except Exception as e:summary.update(status='PROGRAM_PROVIDER100_REFUSED_BEFORE_NEW_MODELS',error_type=type(e).__name__);persist();raise
 (output/'PROGRAM_PROVIDER100.json').write_text(json.dumps(proof,indent=2)+'\n');a95=RetainedArchive(c['original95']);env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 sys.path.insert(0,str(R/'app/hybrid_water'));from experimental_project import switches
 for case_id in [0,2]:
  profile=output/('case'+str(case_id));profile.mkdir();results=profile/'results';results.mkdir();(profile/'PROGRAM_PROVIDER100.json').write_text(json.dumps(proof,indent=2)+'\n')
  b=dict(status='BEFORE100_NEW_ORIGINAL_PROFILE_EXECUTION',actual_execution_driver_source100=actor,actual_program_source99=proof['actual_program_source99'],optimization=opt,original95_case=case_id,program_executable_sha256=proof['executable_sha256'],new_compiles=0,new_links=0,actual_model_processes=0,environment=dict(OMP_NUM_THREADS='1',OMP_DYNAMIC='false'),cases=[],events=[])
  def save():(profile/'BUILD_EXECUTION100.json').write_text(json.dumps(b,indent=2)+'\n')
  save();summary['profiles'].append(dict(original95_case=case_id,relative_bundle=profile.name,status='BEFORE100_PROFILE',completed_calendar_days=0));persist()
  expected=c['profiles'][str(case_id)]['files'];assert len(expected)==10
  for label in ['full-two-day','hot-day1','cold-day2']:
   target=results/label;target.mkdir()
   for name,row in expected.items():
    raw=a95.read(row['logical_member']);assert len(raw)==row['bytes'] and H(raw)==row['sha256'];(target/name).write_bytes(raw)
   swp=target/'swap.swp';text=input_text(swp.read_bytes(),label);swp.write_text(text,encoding='cp1252')
   if label=='cold-day2':restart=(results/'hot-day1/result.end').read_bytes();(target/'restart.end').write_bytes(restart)
   selectors=switches(text);assert all(selectors[k]==v for k,v in dict(SWTILL=0,SWMACRO=0,SWBOTB=6,SWDRA=0,SWFROST=0,SWSNOW=0,SWSOLU=0,SWHEA=1,SWCALT=2).items())
   row=dict(label=label,input_inventory={p.name:H(p.read_bytes()) for p in target.iterdir()},status='BEFORE100_CHANGED_PROFILE_PROCESS',actual_process_index=b['actual_model_processes']+1);b['cases'].append(row);b['actual_model_processes']+=1;summary['actual_model_processes']+=1;save();persist()
   event=dict(argv=[str(exe),'./swap.swp'],cwd=str(target),original95_case=case_id,route=label);start=time.monotonic()
   try:q=subprocess.run(event['argv'],cwd=target,capture_output=True,timeout=c['timeout_seconds_per_process'],env=env)
   except subprocess.TimeoutExpired as e:
    (target/'PROCESS100.stdout').write_bytes(e.stdout or b'');(target/'PROCESS100.stderr').write_bytes(e.stderr or b'');event.update(returncode=None,censored=True,seconds=time.monotonic()-start);b['events'].append(event);row['status']='ORIGINAL100_TIMEOUT_CENSORED_NOT_QUALIFIED';summary['status']=row['status'];save();persist();raise
   (target/'PROCESS100.stdout').write_bytes(q.stdout);(target/'PROCESS100.stderr').write_bytes(q.stderr);event.update(returncode=q.returncode,censored=False,seconds=time.monotonic()-start);b['events'].append(event)
   row.update(returncode=q.returncode,swap_ok=(target/'swap.ok').is_file(),swap_error_bytes=(target/'swap.err').stat().st_size if (target/'swap.err').exists() else 0)
   if q.returncode!=100 or not row['swap_ok'] or row['swap_error_bytes']:
    row['status']='ORIGINAL100_PROFILE_REFUSAL_PRESERVED_NOT_QUALIFIED';summary['status']=row['status'];save();persist();raise AssertionError((case_id,label,q.returncode,q.stderr.decode(errors='replace')[-2000:]))
   marker=(target/'COUNTS99.txt').read_text().splitlines();assert marker[0]=='FULL_PERIOD_COUNTS_NOT_A_COMPLETION_CLAIM';count,trials,positive,negative=map(int,marker[1].split());assert 10<count<=512 and (trials,positive,negative)==(count+2,count+1,1)
   assert len(list(target.glob('e08-request99-*.bin')))==len(list(target.glob('e08-result99-*.bin')))==count
   assert (target/'late99_BEFORE.bin').read_bytes()==(target/'late99_AFTER_BAD.bin').read_bytes()==(target/'late99_AFTER_RETRY.bin').read_bytes() and (target/'late99_VALID_CANDIDATE.bin').read_bytes()==(target/'late99_RETRY_CANDIDATE.bin').read_bytes()==(target/'e08-result99-004.bin').read_bytes()
   row.update(status='NORMAL_ORIGINAL_CLI_COMPLETION_INDEPENDENT_BALANCE_READ_PENDING',accepted_corrected_callbacks=count,actual_original_thermal_calls=count,actual_E08_trial_calls=trials,actual_E08_positive_calls=positive,actual_real_E08_water_refusals=negative,completed_calendar_days=2 if label=='full-two-day' else 1,original_full_CLI_period_censored=False,result_files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in target.iterdir()});save()
  b.update(status='ORIGINAL100_NEW_PROFILE_FULL_TWO_DAY_AND_NATIVE_SPLIT_CONTINUATION_NORMAL_COMPLETION_INDEPENDENT_ENERGY_READ_PENDING',accepted_corrected_callbacks=sum(x['accepted_corrected_callbacks'] for x in b['cases']),actual_E08_trial_calls=sum(x['actual_E08_trial_calls'] for x in b['cases']),actual_E08_positive_calls=sum(x['actual_E08_positive_calls'] for x in b['cases']),actual_real_E08_water_refusals=3,completed_calendar_days=4,original_full_CLI_periods_censored=0);save();summary['profiles'][-1].update(status=b['status'],accepted_corrected_callbacks=b['accepted_corrected_callbacks'],completed_calendar_days=4);persist()
 assert H(exe.read_bytes())==proof['executable_sha256'] and actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 summary.update(status='ORIGINAL100_UNIFORM_AND_REVERSE_FULL_PERIOD_AND_NATIVE_CONTINUATION_EXECUTED_INDEPENDENT_READ_PENDING',accepted_corrected_callbacks=sum(x['accepted_corrected_callbacks'] for x in summary['profiles']),completed_calendar_days=8,distinct_simulated_calendar_days=2,original_configured_CLI_periods_normally_completed=6,unchanged_original99_case1_periods_reexecuted=0);persist();print(json.dumps({k:summary[k] for k in ['status','optimization','new_compiles','new_links','actual_model_processes','accepted_corrected_callbacks','completed_calendar_days']}));return summary
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-root',type=Path);p.add_argument('--native',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_root,a.native)
