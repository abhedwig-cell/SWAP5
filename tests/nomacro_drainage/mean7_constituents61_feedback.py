"""Bounded AGE/GW-CDE59 feedback with existing physical/native/output owners."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from mean7_constituents61_native import validate_candidate,metadata
from mean7_constituents61 import describe
import zipfile
POLICY='original-tspack-v1'
from frost_boundary_convergence import require_convergence
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','build','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--existing-bundle',type=Path);p.add_argument('--original-build-profile',type=Path)
 p.add_argument('--retry-unpublished-first-day',action='store_true')
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--days',type=int,choices=[4],default=4);p.add_argument('--water-polish-policy');p.add_argument('--soil-table-policy',default=POLICY);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir()
 if a.existing_bundle is None:assert not list(a.build.iterdir())
 else:
  assert a.original_build_profile is not None
  if a.retry_unpublished_first_day:
   oldroot=a.original_build_profile/'trajectory'
   assert oldroot.is_dir() and (oldroot/'daily.jsonl').read_bytes()==b'' and not list(oldroot.glob('accepted-column-*.zip'))
  else:assert not (a.original_build_profile/'trajectory').exists(),'A completed/partial physical prefix requires explicit continuation, not a fresh rerun'
 a.output.mkdir();project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy)
 q=dict(status='RUNNING_RUNNING_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_ADMITTED',actual_source=head,optimization=a.optimization,days=a.days,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),labelled_mean7_and_constituent_software_fixture_not_historical_field_case=True,original_mean7_table_weather_and_non_SWP_inputs_retained=True,explicit_positive_CML_and_reactive_parameter_changes_declared=True,old_qualified_full_periods_reexecuted=0,commands=[],contexts=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 selected=describe(a.inputs,original_output=True);assert selected is not None
 q['mean7_input']=metadata(project);q['constituent_kind']=selected['kind'];q['reaction']=selected['reaction']
 q['explicit_water_polish_policy']=project.water_polish_policy
 q['explicit_soil_table_policy']=project.soil_table_policy
 save()
 try:
  cmd=[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--experimental-soil-table-policy',a.soil_table_policy,'--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]
  if a.water_polish_policy:cmd+=['--experimental-water-polish-policy',a.water_polish_policy]
  if a.existing_bundle is None:
   started=time.perf_counter()
   with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:run=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=300)
   q['commands'].append(dict(command=list(map(str,cmd)),returncode=run.returncode,seconds=time.perf_counter()-started));save();run.check_returncode()
  else:
   prior=json.loads((a.original_build_profile/'RESULT.json').read_bytes())
   assert prior['status']=='FAILED_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_QUALIFIED' and prior['bundle']==str(a.existing_bundle) and prior['input_inventory']==dict(project.input_inventory)
   previous=0
   if a.retry_unpublished_first_day:
    assert project.age and prior['error']=="ValueError('Missing actual AGE61 cache receipt')" and prior['actual_BUILD_sha256']==H((a.existing_bundle/'BUILD.json').read_bytes())
    oldstdout=(a.original_build_profile/'trajectory/original/donor.stdout').read_bytes()
    assert oldstdout.count(b'HYBRID_DAY_RETURN')==1
    previous=1;q['actual_unpublished_first_day_stdout_sha256']=H(oldstdout)
    q['first_day_retry_selection']='Changed host/native-cache receipt interface before any durable primary acceptance; original failed private day retained, no qualified period replay'
   else:assert len(prior['commands'])==1 and prior['commands'][0]['returncode']==0
   q.update(actual_source=prior['actual_source'],actual_observer_source=head,bundle=str(a.existing_bundle),actual_original_failed_profile_sha256=H((a.original_build_profile/'RESULT.json').read_bytes()),actual_old_BUILD_sha256=H((a.existing_bundle/'BUILD.json').read_bytes()),compiler_executions_in_this_recovery=0,previous_model_days_executed=previous,old_BUILD_or_source_rebound=False)
   save()
  bundle=Path(q['bundle']);meta,_=m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
  windows=[(2,4)]
  cuts={1,a.days}|{day for window in windows for day in window}
  q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',a.days,cuts,300);save()
  prefix=Decimal(0);daily=Decimal(0);worst=Decimal(0)
  with localcontext() as context:
   context.prec=80
   rows=[json.loads(line,parse_float=Decimal) for line in (a.output/'trajectory/daily.jsonl').read_text().splitlines()];assert len(rows)==a.days
   for row in rows:
    residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);daily=max(daily,abs(residual));prefix+=residual;worst=max(worst,abs(prefix));assert abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
  q['independent_water_budgets']=dict(primary_days=a.days,daily_max_cm=str(daily),every_prefix_max_cm=str(worst))
  assert project.solute != project.age
  if project.age:
   from initial_profile_age_ledger import profile as age_ledger
   q['independent_AGE_moment_budget']=age_ledger(a.output);save()
  else:
   chemical_daily=chemical_prefix=Decimal(0);chemical_flows=[Decimal(0)]*6
   with localcontext() as context:
    context.prec=80
    for row in rows:
     ledger=row['solute_ledger_mg_cm2'];first=row['solute_start_mg_cm2'];last=row['solute_end_mg_cm2']
     residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);chemical_daily=max(chemical_daily,abs(residual))
     assert row['committed'] is True and abs(residual)<=Decimal('1e-10') and abs(last-ledger[0])<=Decimal('1e-10')
     chemical_flows=[x+y for x,y in zip(chemical_flows,ledger[2:8])]
     residual=last-rows[0]['solute_start_mg_cm2']-sum(chemical_flows[:3])+sum(chemical_flows[3:]);chemical_prefix=max(chemical_prefix,abs(residual));assert abs(residual)<=Decimal('1e-10')
   q['independent_chemical_budgets']=dict(primary_days=a.days,daily_max_mg_cm2=str(chemical_daily),every_prefix_max_mg_cm2=str(chemical_prefix),scope='Independent Decimal stock/flux ledger; native concentration/sorption inventory law remains a separate required observer')
  if project.solute:
   assert rows[0]['solute_start_mg_cm2']>0 and any(row['solute_ledger_mg_cm2'][5]>0 for row in rows),'Constituent fixture has no active stock/drainage transfer'
   decay=[row['solute_ledger_mg_cm2'][6] for row in rows]
   # The actual original noheat branch sets ftemp=0, including SWDC1.
   # Retain this as inactive decomposition, never positive-decay qualification.
   assert all(v==0 for v in decay),'Original noheat decomposition contract changed'
   q['decomposition_activity']='INACTIVE_ORIGINAL_NOHEAT_FTEMP_ZERO_NOT_ACTIVE_DECAY_EVIDENCE'
   q['actual_positive_CDE_stock_and_drainage_transfer_observed']=True;q['actual_decomposition_mg_cm2']=[str(v) for v in decay]
  else:assert rows[-1]['age_end_cm_day']>rows[0]['age_start_cm_day']
  q['actual_native_checkpoints']=[]
  for day in [1,2,4]:
   path=a.output/'trajectory'/f'accepted-column-1-day-{day}.zip'
   with zipfile.ZipFile(path) as z:native=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
   validate_candidate(native,receipt,project);q['actual_native_checkpoints'].append(dict(day=day,zip_sha256=H(path.read_bytes()),native_sha256=H(native),native_bytes=len(native)))
  q['own_cold']=[]
  for start,end in windows:
   q['own_cold'].append(own(bundle,a.reference_work,project,a.output/'trajectory',data,start,end,a.output/('own-cold-'+str(start))));save()
  q['convergence']=require_convergence(a.output);q['status']='BOUNDED_MEAN7_CONSTITUENT61_FOURDAY_WATER_CONSTITUENT_EXACT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_NOT_ADMITTED'
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,a.days,flush=True)

if __name__=='__main__':main()
