"""One coherent original detailed-weather/RIA cohort, preserving completed exact periods."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from ria12_detailed_weather42_science import observe
from implicit_ria12_noheat_transaction_science import observe as transactions_science
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['reference-work','input-root','build-root','output','oracle']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--completed-profile',type=Path);p.add_argument('--completed-native',type=Path);p.add_argument('--completed-transactions',type=Path);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 manifest=json.loads((a.input_root/'SOURCE.json').read_bytes());assert len(manifest['records'])==6
 assert a.build_root.is_dir() and not list(a.build_root.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_ACTUAL_DETAILED_WEATHER_RIA_COHERENT_BATCH_NOT_ADMITTED',actual_source=head,optimization=a.optimization,contexts=[],canonical_admission=False)
 target=a.output/'BATCH.json';save=lambda:target.write_text(json.dumps(q,indent=2)+'\n');save();started=time.perf_counter()
 def run(script,args,label):
  command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)]
  with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:child=subprocess.run(command,cwd=R,stdout=out,stderr=err,timeout=420)
  child.check_returncode()
 try:
  for item in manifest['records']:
   case=item['case'];inputs=a.input_root/case;profile=a.output/(case+'-runtime');native=a.output/(case+'-native');tx=a.output/(case+'-transactions');reuse=None
   if a.completed_profile and case=='hourly-cde-heat-v0':
    profile=a.completed_profile;prior_raw=(profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw)
    assert prior['status']=='ACTUAL_DETAILED_WEATHER_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED' and prior['optimization']==a.optimization
    assert not git('diff','--name-only',prior['actual_binary_producer_source'],head,'--','app','src','tools','reference')
    reuse=dict(actual_profile_source=prior['actual_source'],actual_binary_producer=prior['actual_binary_producer_source'],original_profile_sha256=SHA(prior_raw),compiler_executions=0,unchanged_model_periods_reexecuted=0,source_or_BUILD_rebound=False)
   else:run('ria12_detailed_weather42_runtime.py',['--input',inputs,'--reference-work',a.reference_work,'--build-root',a.build_root/case,'--output',profile,'--optimization',a.optimization,'--days',35,'--time-step-policy','configured-dtmax-physical-growth-v2'],case+'-runtime')
   runtime=json.loads((profile/'RESULT.json').read_bytes())
   if reuse and a.completed_native:native=a.completed_native
   else:run('ria12_detailed_weather42_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--oracle',a.oracle,'--output',native],case+'-native')
   if reuse and a.completed_transactions:tx=a.completed_transactions
   else:run('ria12_detailed_weather42_transactions.py',['--profile',profile,'--reference-work',a.reference_work,'--output',tx],case+'-transactions')
   rows,science=observe(profile,Path(runtime['build_root']),inputs);science['complete_public_transactions']=transactions_science(profile,tx)
   n=json.loads((native/'RESULT.json').read_bytes());assert n['status']=='ACTUAL_ACTIVE_RIA_NATIVE_OWN_POSITIVE_ORIGINAL_READER_AND_REFUSALS_PASS_ZERO_MODEL_DAYS' and n['original_reader_parameters_and_fixed_cache_exact'] and n['genuine_own_positive_ready']
   assert n['actual_binary_producer_source']==runtime['actual_binary_producer_source']
   report=case+'-INDEPENDENT.json';(a.output/report).write_text(json.dumps(science,indent=2)+'\n')
   q['contexts'].append(dict(case=case,actual_binary_producer=runtime['actual_binary_producer_source'],runtime=str(profile),native=str(native),transactions=str(tx),compiled_native_refusals=len(n['refusals']),independent_report=report,completed_period_reuse=reuse));save()
   assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
   print('ACTUAL_DETAILED_WEATHER_RIA_FULL35_NATIVE_COLD_PUBLIC_PASS',a.optimization,case,len(q['contexts']),flush=True)
  q.update(status='SIX_ACTUAL_DETAILED_WEATHER_RIA_FULL35_NATIVE_COLD_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED',primary_days=210,exact_cold_windows=18,public_contexts=6,complete_public_native_endpoints=24,compiled_native_refusals=sum(v['compiled_native_refusals'] for v in q['contexts']),whole_scientific_equivalence='NOT_QUALIFIED',whole_functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',RC3_changed=False)
 except Exception as error:q.update(status='FAILED_ACTUAL_DETAILED_WEATHER_RIA_BATCH_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-started;save()
 print(q['status'],a.optimization,q['seconds'],flush=True)
if __name__=='__main__':main()
