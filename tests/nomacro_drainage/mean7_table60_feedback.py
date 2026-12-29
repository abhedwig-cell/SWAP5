"""One actual mean7 four-day primary and full cold window, no unrelated model."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from mean7_table60_native import validate_candidate,metadata
from frost_boundary_convergence import require_convergence
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference-work','build','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 project=m.e.load(a.inputs,original_output=True);assert not project.solute and not project.age
 q=dict(status='RUNNING_BOUNDED_MEAN7_FOURDAY_PRIMARY_AND_EXACT_COLD_NOT_ADMITTED',actual_source=head,optimization=a.optimization,days=4,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),mean7_input=metadata(project),software_fixture_not_historical_field_case=True,old_primary_periods_reexecuted=0,commands=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  cmd=[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]
  started=time.perf_counter()
  try:
   with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:v=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=300)
  except subprocess.TimeoutExpired as error:q['commands'].append(dict(command=list(map(str,cmd)),returncode=None,wall_censored=True,seconds=time.perf_counter()-started));save();raise
  q['commands'].append(dict(command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-started));save();v.check_returncode()
  bundle=Path(q['bundle']);meta,_=m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
  q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',4,{1,2,4},300);save()
  daily=prefix=worst=Decimal(0)
  with localcontext() as context:
   context.prec=80;rows=[json.loads(line,parse_float=Decimal) for line in (a.output/'trajectory/daily.jsonl').read_text().splitlines()];assert len(rows)==4
   for row in rows:
    residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);daily=max(daily,abs(residual));prefix+=residual;worst=max(worst,abs(prefix));assert abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
  q['independent_water_budgets']=dict(primary_days=4,daily_max_cm=str(daily),every_prefix_max_cm=str(worst))
  assert any(any(abs(v)>Decimal('1e-16') for v in row['external_flux_cm']) or row['stock_start_cm']!=row['stock_end_cm'] for row in rows),'No observed water redistribution'
  q['actual_native_checkpoints']=[]
  for day in [1,2,4]:
   path=a.output/'trajectory'/f'accepted-column-1-day-{day}.zip'
   with zipfile.ZipFile(path) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
   validate_candidate(raw,receipt,project);q['actual_native_checkpoints'].append(dict(day=day,zip_sha256=H(path.read_bytes()),native_sha256=H(raw),native_bytes=len(raw)))
  q['own_cold']=[own(bundle,a.reference_work,project,a.output/'trajectory',data,2,4,a.output/'own-cold-2')];save()
  q['convergence']=require_convergence(a.output);q['status']='BOUNDED_MEAN7_FOURDAY_WATER_DAILY_PREFIX_FULL_NATIVE_AND_USER_OUTPUT_EXACT_COLD_PASS_NOT_ADMITTED'
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_MEAN7_PRIMARY_OR_BUILD_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_BOUNDED_MEAN7_FEEDBACK_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
