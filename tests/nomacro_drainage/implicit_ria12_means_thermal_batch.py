"""Qualify all five original means with numerical heat and optional original Snow."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
from decimal import Decimal,localcontext
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from implicit_ria12_science import observe as science
from implicit_ria12_noheat_transaction_science import observe as transactions_science
p=argparse.ArgumentParser()
for name in ['reference-work','build-root','output','input-root']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--optimization',choices=['O0','O2'],required=True)
p.add_argument('--event-closure-case',action='append',default=[],choices=['cde-snow1-mean'+str(m) for m in range(2,7)])
a=p.parse_args();a.output.mkdir();a.build_root.mkdir(exist_ok=True);assert not list(a.build_root.iterdir())
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();manifest=json.loads((a.input_root/'SOURCE.json').read_bytes());assert len(manifest['records'])==20 and manifest['accepted_input_archive_sha256']=='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
q=dict(status='RUNNING_ORIGINAL_THERMAL_MEANS_NOT_QUALIFIED',actual_source=head,optimization=a.optimization,contexts=[],explicit_event_closure_cases=sorted(set(a.event_closure_case)),canonical_admission=False);start=time.perf_counter()
save=lambda:(a.output/'BATCH.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()
def run(name,args):subprocess.run([sys.executable,'-B',str(R/'tests/nomacro_drainage'/name),*map(str,args)],cwd=R,check=True)
try:
 for item in manifest['records']:
  case=item['case'];mean=item['mean'];assert mean in range(2,7);profile=a.output/'current'/case;profile.parent.mkdir(exist_ok=True);build=a.build_root/case;native=a.output/('native-'+case);tx=a.output/('transactions-'+case)
  for name,value in item['files'].items():assert hashlib.sha256((a.input_root/case/name).read_bytes()).hexdigest()==value['actual_sha256']
  policy='original-adaptive-event-closure-v1' if case in a.event_closure_case else 'original-adaptive-day-seed-v1'
  run('implicit_ria12_runtime.py',['--input',a.input_root/case,'--reference-work',a.reference_work,'--build-root',build,'--output',profile,'--optimization',a.optimization,'--days',35,'--time-step-policy',policy])
  run('implicit_ria12_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--output',native])
  run('implicit_ria12_transactions.py',['--profile',profile,'--reference-work',a.reference_work,'--output',tx])
  rows,report=science(profile,build/'bundle',a.input_root/case,expected_mean=mean);
  with localcontext() as context:
   context.prec=80;flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
   total=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
   report['budgets']['full_period_water_residual_cm_measured']=str(total);report['budgets']['new_global_water_acceptance_limit_invented']=False
  report['complete_transaction_native']=transactions_science(profile,tx)
  (a.output/(case+'-INDEPENDENT.json')).write_bytes((json.dumps(report,indent=2)+'\n').encode());q['contexts'].append(dict(case=case,mean=mean,time_step_policy=policy,actual_binary_producer=report['actual_binary_producer'],actual_trajectory_source=report['actual_trajectory_observer'],report=case+'-INDEPENDENT.json'));save()
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
 assert len(q['contexts'])==20;q.update(status='TWENTY_ORIGINAL_THERMAL_SNOW_MEANS_FULL35_COLD_NATIVE_EXTERNAL_AND_DAILY_BUDGET_PASS_NOT_ADMITTED',primary_days=700,exact_cold_windows=60,native_own_positives=20,compiled_native_refusals=400,public_transactions=20,global_water_below_1e10_claimed=False)
except Exception as error:q.update(status='FAILED_ORIGINAL_THERMAL_MEANS_BATCH_NOT_QUALIFIED',error=repr(error));raise
finally:q['seconds']=time.perf_counter()-start;save()
print(q['status'],a.optimization,q['seconds'],flush=True)
