"""Bounded AGE/GW-CDE57 feedback with existing physical/native/output owners."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from external_coefficients55 import POLICY,validate_candidate
from frost_boundary_convergence import require_convergence
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','build','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--days',type=int,choices=[3,8,35,120],default=3);p.add_argument('--water-polish-policy');p.add_argument('--soil-table-policy',default=POLICY);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir();project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy)
 q=dict(status='RUNNING_BOUNDED_EXTERNAL_PROCESS57_MODEL_FEEDBACK_NOT_ADMITTED',actual_source=head,optimization=a.optimization,days=a.days,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),synthetic_external_coefficients_not_historical_field_case=True,original_scalar_case_and_weather_retained=True,old_qualified_full_periods_reexecuted=0,commands=[],contexts=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 q['explicit_water_polish_policy']=project.water_polish_policy
 q['explicit_soil_table_policy']=project.soil_table_policy
 save()
 try:
  cmd=[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--experimental-soil-table-policy',a.soil_table_policy,'--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]
  if a.water_polish_policy:cmd+=['--experimental-water-polish-policy',a.water_polish_policy]
  started=time.perf_counter()
  with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:run=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=300)
  q['commands'].append(dict(command=list(map(str,cmd)),returncode=run.returncode,seconds=time.perf_counter()-started));save();run.check_returncode()
  bundle=Path(q['bundle']);meta,_=m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
  windows=[(63,67),(102,106),(110,118)] if a.days==120 else [(2,4),(7,9),(30,34)] if a.days==35 else [(1,a.days)]
  cuts={1,a.days}|{day for window in windows for day in window}
  q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',a.days,cuts|({7,9,34,35,111,115} if a.days==120 else set()),900 if a.days==120 else 300);save()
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
  q['own_cold']=[]
  for start,end in windows:
   q['own_cold'].append(own(bundle,a.reference_work,project,a.output/'trajectory',data,start,end,a.output/('own-cold-'+str(start))));save()
  q['convergence']=require_convergence(a.output);q['status']='BOUNDED_EXTERNAL_PROCESS57_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_BOUNDED_EXTERNAL_PROCESS57_MODEL_FEEDBACK_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,a.days,flush=True)

if __name__=='__main__':main()
