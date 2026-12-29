"""Exercise public discard/replay/recovery on exact completed aquifer/RIA builds."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from implicit_ria12_transactions import controls
from implicit_ria12_noheat_transaction_science import observe as endpoints
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['profiles-root','reference-work','output']:p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 batch_raw=(a.profiles_root.parent/'BATCH.json').read_bytes();batch=json.loads(batch_raw)
 assert batch['status']=='TWENTY_TWO_FRESH_FULL35_RIA_AQUIFER_CURRENT_NATIVE_COLD_AND_INDEPENDENT_COMPOUND_BUDGET_PASS' and len(batch['contexts'])==22
 assert not git('diff','--name-only',batch['actual_source'],head,'--','app','src','tools','reference')
 a.output.mkdir();started=time.perf_counter()
 q=dict(status='RUNNING_ACTUAL_PUBLIC_AQUIFER_RIA_TRANSACTIONS',actual_observer=head,actual_binary_producer=batch['actual_source'],actual_BATCH_sha256=SHA(batch_raw),actual_controller_sha256=SHA(Path(__file__).read_bytes()),platform=batch['platform'],optimization=batch['optimization'],contexts=[],compiler_executions=0,full_periods_replayed=0,canonical_admission=False)
 save=lambda:(a.output/'BATCH.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()
 try:
  for index,record in enumerate(batch['contexts'],1):
   slot='c'+str(index).zfill(2);assert record['actual_output_slot']==slot
   profile=a.profiles_root/slot;raw=(profile/'RESULT.json').read_bytes();assert SHA(raw)==record['actual_profile_sha256']
   selected=json.loads(raw);assert selected['selected']['kind']=='cde_aquifer'
   result=controls(profile,a.reference_work,a.output/slot)
   checked=endpoints(profile,a.output/slot)
   assert result['actual_observer']==head and result['actual_binary_producer_source']==batch['actual_source'] and result['actual_BUILD_sha256']==record['actual_BUILD_sha256']
   q['contexts'].append(dict(case=record['case'],slot=slot,actual_transaction_RESULT_sha256=SHA((a.output/slot/'RESULT.json').read_bytes()),actual_build_sha256=record['actual_BUILD_sha256'],complete_four_native_endpoints=checked));save()
   print('ACTUAL_PUBLIC_COMPOSED_AQUIFER_RIA_TRANSACTION_PASS',batch['platform'],batch['optimization'],slot,flush=True)
  q.update(status='TWENTY_TWO_ACTUAL_PUBLIC_RIA_AQUIFER_DISCARD_REPLAY_ACCEPT_RECOVERY_COMPLETE_NATIVE_PASS',actual_public_transactions=22,actual_native_endpoints=88,actual_transaction_trial_days=66)
 except Exception as error:q.update(status='FAILED_ACTUAL_PUBLIC_RIA_AQUIFER_TRANSACTIONS_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-started;save()
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],q['seconds'],flush=True)


if __name__=='__main__':main()
