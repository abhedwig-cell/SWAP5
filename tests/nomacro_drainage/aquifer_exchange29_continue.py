"""Continue actual original1096-day AQ/RIA profiles from qualified day5/35; no replay."""
from pathlib import Path
import argparse,contextlib,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m,own
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['profile','reference-work','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 prior_raw=(a.profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw)
 assert prior['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED' and prior['days'] in (5,35)
 prefix_days=prior['days'];new_days=1096-prefix_days
 producer=prior['actual_binary_producer_source']
 changed=git('diff','--name-only',producer,head,'--','app','src','tools','reference').decode().splitlines()
 if changed:
  # Only the source-only compiler-count correction may differ. The exact
  # executed build branch, every scientific provider and all other source stay
  # literal; retain the genuine original producer/BUILD/checkpoint identity.
  assert changed==['app/hybrid_water/daily_host.py'],changed
  before=git('show',producer+':app/hybrid_water/daily_host.py').decode()
  after=git('show',head+':app/hybrid_water/daily_host.py').decode()
  edits=[("                subprocess.run([*common,'-c',str(reaction)],cwd=output,check=True)","                if not source_only:\n                    subprocess.run([*common,'-c',str(reaction)],cwd=output,check=True)"),('        subprocess.run([*common, "-c", str(budget_source)], cwd=output, check=True)','        if not source_only:\n            subprocess.run([*common, "-c", str(budget_source)], cwd=output, check=True)')]
  for old,new in edits:
   assert before.count(old)==1 and after.count(new)==1
   after=after.replace(new,old,1)
  assert before==after,'Changed actual production build body'
 project=m.e.load(prior['input_root'],original_output=True,time_step_policy=prior['time_step_policy'],water_polish_policy=prior.get('water_polish_policy',m.h.ALWAYS_WATER_POLISH))
 assert not project.macro and project.last_day==1096 and prior['selected']['kind']=='cde_aquifer'
 bundle=Path(prior['build_root']);meta,case=m.validate_bundle(bundle,a.reference_work,project)
 assert SHA((bundle/'BUILD.json').read_bytes())==prior['actual_BUILD_sha256']
 origin=a.profile/('trajectory/accepted-column-1-day-'+str(prefix_days)+'.zip');original_hash=SHA(origin.read_bytes())
 prefix_raw=(a.profile/'trajectory/daily.jsonl').read_bytes();prefix=[json.loads(line) for line in prefix_raw.splitlines()]
 assert len(prefix)==prefix_days and [r['day'] for r in prefix]==list(range(1,prefix_days+1))
 a.output.mkdir();trajectory=a.output/'continuation';trajectory.mkdir()
 q=dict(status='RUNNING_ACTUAL_ORIGINAL_FULL_AQUIFER_EXCHANGE_CONTINUATION',actual_observer=head,actual_binary_producer=producer,actual_controller_raw_sha256=SHA(Path(__file__).read_bytes()),actual_original_profile_sha256=SHA(prior_raw),actual_BUILD_sha256=prior['actual_BUILD_sha256'],original_prefix_journal_sha256=SHA(prefix_raw),original_prefix_days=prefix_days,actual_source_checkpoint_sha256=original_hash,actual_original_start_date=project.start_date,actual_original_end_date=project.end_date,new_primary_days_selected=new_days,compiler_executions=0,unchanged_qualified_prefix_days_repeated=0,model_wall_cap_seconds=900,cold=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 started=time.perf_counter();save();phase='PRIMARY_CONTINUATION'
 windows=[(100,102),(180,182),(364,366),(729,731),(1094,1096)]
 q['additional_diagnostic_native_days']=list(range(1053,1059));save()
 cuts={day for pair in windows for day in pair}|set(q['additional_diagnostic_native_days']);unpacked=a.output/('origin'+str(prefix_days));receipt=m.h.verify_checkpoint(origin,prefix_days,meta['binding'],unpacked)
 def warm():
  with contextlib.ExitStack() as stack:
   host=m.h.DailyHost(stack,m.h.executable(bundle,'day_donor'),m.h.executable(bundle,'day_kernel'),case,trajectory,[m.h.ColumnStart('original',prefix_days,unpacked,receipt)],checkpoint_enabled=True,runtime=True,binding=meta['binding'],model=project.model,project=project)
   with (trajectory/'daily.jsonl').open('x',encoding='utf8') as journal:
    for day in range(prefix_days+1,1097):
     row=host.step(1,checkpoint=day in cuts);journal.write(json.dumps(row)+'\n');journal.flush()
     assert row['day']==day and row['committed'] is True,('Actual full continuation refused day',day,row)
   host.close()
 try:
  _,q['primary_seconds']=m.bounded(900,warm)
  fresh=m.rows(trajectory);assert len(fresh)==new_days and fresh[0]['day']==prefix_days+1 and fresh[-1]['day']==1096
  q['existing_strict_receipt_budgets']=m.check(fresh)
  complete=prefix+fresh;assert [r['day'] for r in complete]==list(range(1,1097))
  q['actual_new_primary_days']=len(fresh);q['complete_original_period_days']=len(complete);save();phase='EXACT_COLD_NATIVE_AND_ORIGINAL_OUTPUT'
  for low,high in windows:
   q['cold'].append(own(bundle,a.reference_work,project,trajectory,complete,low,high,a.output/('cold-'+str(low))));save()
  assert SHA(origin.read_bytes())==original_hash and (a.profile/'trajectory/daily.jsonl').read_bytes()==prefix_raw
  q.update(status=('ACTUAL_ORIGINAL1096_DAY_PERIOD_WITH1061_NEW_CONTINUATION_DAYS_AND_FIVE_EXACT_COLD_NATIVE_OUTPUT_WINDOWS_PASS' if prefix_days==35 else 'ACTUAL_ORIGINAL1096_DAY_PERIOD_WITH1091_NEW_CONTINUATION_DAYS_AND_FIVE_EXACT_COLD_NATIVE_OUTPUT_WINDOWS_PASS'),all_original_input_bytes_preserved=True,actual_primary_binary_reused_without_BUILD_or_source_rebinding=True,original_uninterrupted_prefix_unchanged=True)
 except Exception as error:
  q.update(status='CENSORED_ACTUAL_FULL_CONTINUATION_NOT_QUALIFIED' if isinstance(error,TimeoutError) else 'FAILED_ACTUAL_FULL_CONTINUATION_NOT_QUALIFIED',failure_phase=phase,error=repr(error));raise
 finally:
  q['seconds']=time.perf_counter()-started
  journal=trajectory/'daily.jsonl'
  if journal.exists():q['actual_preserved_continuation_rows']=len(journal.read_bytes().splitlines());q['actual_continuation_journal_sha256']=SHA(journal.read_bytes())
  save()
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],prior['optimization'],a.profile.name,q['seconds'],flush=True)


if __name__=='__main__':main()
