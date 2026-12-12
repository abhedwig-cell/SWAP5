"""Short current native/physics preservation of real admitted numerical routes."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,zipfile
R=Path(__file__).resolve().parents[2]
CASES=['noheat-water-d1-b6-mean1-i1-h0-v1','thermal-water-snow0-mean6-i0-h1-v0','thermal-cde-snow1-mean6-i1-h1-v1']
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['reference-work','prior-batch','build-root','output','oracle']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*v],cwd=R)
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 prior=json.loads(a.prior_batch.read_bytes());assert len(prior['contexts'])==54 and prior['optimization']==a.optimization
 lookup={v['case']:v for v in prior['contexts']};assert set(CASES)<=lookup.keys()
 assert a.build_root.is_dir() and not any(a.build_root.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_SHORT_CURRENT_NATIVE_PRESERVATION',actual_source=head.decode().strip(),optimization=a.optimization,actual_controller_sha256=SHA(Path(__file__).read_bytes()),original_prior_batch_sha256=SHA(a.prior_batch.read_bytes()),contexts=[],primary_days_selected=6,unchanged_full35_periods_selected=0,canonical_admission=False)
 save=lambda:(a.output/'PRESERVATION.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()
 def run(script,args,label):
  command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)]
  with (a.output/(label+'.stdout.txt')).open('xb') as stdout,(a.output/(label+'.stderr.txt')).open('xb') as stderr:
   subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,check=True,timeout=420)
 start=time.perf_counter()
 try:
  for case in CASES:
   old_profile=Path(lookup[case]['original_runtime_profile']);old_raw=(old_profile/'RESULT.json').read_bytes();old=json.loads(old_raw)
   assert old['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED' and old['days']==35
   profile=a.output/case
   run('implicit_ria12_runtime.py',['--input',old['input_root'],'--reference-work',a.reference_work,'--build-root',a.build_root/case,'--output',profile,'--optimization',a.optimization,'--days',2,'--time-step-policy',old['time_step_policy']],case+'-runtime')
   current=json.loads((profile/'RESULT.json').read_bytes());assert current['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
   assert current['input_inventory']==old['input_inventory'] and current['selected']==old['selected']
   old_rows=(old_profile/'trajectory/daily.jsonl').read_bytes().splitlines();new_rows=(profile/'trajectory/daily.jsonl').read_bytes().splitlines()
   assert len(old_rows)==35 and len(new_rows)==2 and new_rows==old_rows[:2],'Changed actual whole physical ledger; never normalize fields'
   native={}
   with zipfile.ZipFile(profile/'trajectory/accepted-column-1-day-2.zip') as fresh,zipfile.ZipFile(old_profile/'trajectory/accepted-column-1-day-2.zip') as accepted:
    for name in ['macro.bin','result.end']:
     raw=fresh.read(name);assert raw==accepted.read(name),'Changed actual admitted complete native payload: '+name
     native[name]=dict(bytes=len(raw),sha256=SHA(raw))
   controls=a.output/('native-'+case)
   run('ria12_temperature_routes_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--oracle',a.oracle,'--output',controls,'--checkpoint-day',2],case+'-native')
   controlled=json.loads((controls/'RESULT.json').read_bytes());assert controlled['genuine_own_positive_ready'] and controlled['model_days']==0
   q['contexts'].append(dict(case=case,actual_original_binary_producer=old['actual_binary_producer_source'],actual_current_binary_producer=current['actual_binary_producer_source'],original_profile_sha256=SHA(old_raw),current_profile_sha256=SHA((profile/'RESULT.json').read_bytes()),all_actual_physical_ledger_fields_original_bytes_exact=True,complete_native_payload_exact=native,current_compiled_native_refusals=len(controlled['refusals']),original_reader_parameters_exact=controlled['original_reader_parameters_and_fixed_cache_exact'],old_BUILD_or_namespace_rebound=False));save()
   assert git('rev-parse','HEAD')==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
   print('CURRENT_OLD_NUMERIC_NATIVE_TWO_DAY_LEDGER_AND_PAYLOAD_EXACT',a.optimization,case,len(q['contexts']),flush=True)
  q['status']='THREE_CURRENT_OLD_NUMERIC_NATIVE_CONTEXTS_TWO_DAY_LEDGER_COMPLETE_NATIVE_EXACT_AND_COMPILED_REFUSALS_PASS'
 except Exception as error:q.update(status='FAILED_CURRENT_PARENT_NATIVE_PRESERVATION_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-start;save()
 print(q['status'],a.optimization,q['seconds'],flush=True)


if __name__=='__main__':main()
