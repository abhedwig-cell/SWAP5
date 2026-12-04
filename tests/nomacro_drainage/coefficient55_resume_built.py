"""Run previously source-refused genuine bundles after a literal Python-only guard extension."""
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
 for name in ['inputs','reference-work','build','failed','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R);head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 failure_raw=(a.failed/'RESULT.json').read_bytes();failure=json.loads(failure_raw);assert failure['status']=='FAILED_BOUNDED_EXTERNAL_COEFFICIENT55_MODEL_FEEDBACK_NOT_QUALIFIED' and 'Foreign actual ordinary implicit coupled HeadCalc provider' in failure['error'] and failure['commands'][0]['returncode']==0 and 'trajectory' not in failure
 build_raw=(a.build/'BUILD.json').read_bytes();project=m.e.load(a.inputs,original_output=True,soil_table_policy=POLICY);m.validate_bundle(a.build,a.reference_work,project);a.output.mkdir()
 q=dict(status='RUNNING_EXISTING_GENUINE_COEFFICIENT55_BUNDLE_AFTER_SOURCE_GUARD_EXTENSION',actual_current_reader=head,actual_binary_producer=failure['actual_source'],actual_BUILD_sha256=H(build_raw),retained_failure_RESULT_sha256=H(failure_raw),optimization=failure['optimization'],days=3,compiler_executions=0,qualified_model_periods_reexecuted=0,original_BUILD_or_native_rebound=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  q['trajectory'],data=m.trajectory(a.build,a.reference_work,project,a.output/'trajectory',3,{1,3},300);save();daily=prefix=worst=Decimal(0)
  with localcontext() as context:
   context.prec=80
   for row in [json.loads(v,parse_float=Decimal) for v in (a.output/'trajectory/daily.jsonl').read_text().splitlines()]:
    residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);daily=max(daily,abs(residual));prefix+=residual;worst=max(worst,abs(prefix));assert abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
  q['independent_water_budgets']=dict(primary_days=3,daily_max_cm=str(daily),every_prefix_max_cm=str(worst));q['own_cold']=own(a.build,a.reference_work,project,a.output/'trajectory',data,1,3,a.output/'own-cold-1');q['convergence']=require_convergence(a.output);q['status']='EXISTING_GENUINE_COEFFICIENT55_BUNDLE_STRICT_PRIMARY_EXACT_NATIVE_USER_OUTPUT_COLD_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_EXISTING_GENUINE_COEFFICIENT55_BUNDLE_MODEL_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 assert (a.build/'BUILD.json').read_bytes()==build_raw and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored');print(q['status'],q['optimization'],flush=True)

if __name__=='__main__':main()
