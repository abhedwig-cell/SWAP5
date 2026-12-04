"""New35-day qualification scope using actual existing binaries, retaining short feedback separately."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,subprocess,sys,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from external_coefficients55 import POLICY
from frost_boundary_convergence import require_convergence
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','build','feedback','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--water-polish-policy');a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 feedback=json.loads((a.feedback/'RESULT.json').read_bytes());build_raw=(a.build/'BUILD.json').read_bytes()
 assert feedback['actual_BUILD_sha256']==H(build_raw) and feedback['trajectory']['days']==3
 project=m.e.load(a.inputs,original_output=True,soil_table_policy=POLICY,water_polish_policy=a.water_polish_policy);meta,_=m.validate_bundle(a.build,a.reference_work,project)
 producer=feedback['actual_binary_producer'] if 'actual_binary_producer' in feedback else feedback['actual_source']
 a.output.mkdir();q=dict(status='RUNNING_NEW35_DAY_EXTERNAL_COEFFICIENT55_SCOPE_NOT_ADMITTED',actual_current_reader=head,actual_binary_producer=producer,actual_BUILD_sha256=H(build_raw),optimization=feedback['optimization'],retained_three_day_feedback=str(a.feedback),retained_feedback_RESULT_sha256=H((a.feedback/'RESULT.json').read_bytes()),selected_new_primary_days=35,unchanged_qualified_full35_day_periods_reexecuted=0,compiler_executions=0,old_BUILD_or_native_bytes_rebound=False,canonical_admission=False)
 q['explicit_water_polish_policy']=project.water_polish_policy
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  q['trajectory'],data=m.trajectory(a.build,a.reference_work,project,a.output/'trajectory',35,{2,4,7,9,30,34,35},300);save()
  daily=prefix=worst=Decimal(0)
  with localcontext() as context:
   context.prec=80
   rows=[json.loads(line,parse_float=Decimal) for line in (a.output/'trajectory/daily.jsonl').read_text().splitlines()];assert len(rows)==35
   for row in rows:
    residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);daily=max(daily,abs(residual));prefix+=residual;worst=max(worst,abs(prefix));assert abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
  q['independent_water_budgets']=dict(primary_days=35,daily_max_cm=str(daily),every_prefix_max_cm=str(worst));q['own_cold']=[];save()
  for start,end in [(2,4),(7,9),(30,34)]:q['own_cold'].append(own(a.build,a.reference_work,project,a.output/'trajectory',data,start,end,a.output/('own-cold-'+str(start))));save()
  q['convergence']=require_convergence(a.output);q['status']='NEW35_DAY_EXTERNAL_COEFFICIENT55_STRICT_BUDGETS_THREE_EXACT_NATIVE_AND_USER_OUTPUT_COLD_WINDOWS_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_NEW35_DAY_EXTERNAL_COEFFICIENT55_SCOPE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 assert (a.build/'BUILD.json').read_bytes()==build_raw and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],q['optimization'],flush=True)

if __name__=='__main__':main()
