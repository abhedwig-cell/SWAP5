"""Selected new joint fixed-event feedback; preserve every actual source/build/failure role."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from mean7_dispatch61 import metadata,validate_candidate
from mean7_irrigation70 import project_selection
from frost_boundary_convergence import require_convergence
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','reference-work','build','output','source-A-report'):p.add_argument('--'+name,required=True,type=Path)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build.is_dir() and not list(a.build.iterdir()) and not a.output.exists()
 selection_raw=(R/'integration/f-ci/nomacro-complete01/SWKMEAN70_RUNTIME_PILOT_SELECTION_V1.json').read_bytes();selection=json.loads(selection_raw)
 assert a.inputs.name in selection['selected_cases'] and a.optimization in selection['optimizations']
 manifest_raw=(a.inputs.parent/'INPUTS.json').read_bytes();assert H(manifest_raw)==selection['input_manifest_sha256']
 item=next(v for v in json.loads(manifest_raw)['cases'] if v['name']==a.inputs.name)
 source_raw=a.source_A_report.read_bytes();source=json.loads(source_raw);assert H(source_raw)==selection['source_A_report_sha256']
 assert len(source['contexts'])==18 and source['compiler_executions']==source['model_executions']==0
 assert not g('diff','--name-only',selection['source_postimage'],'HEAD','--','app','src','tools','reference')
 project=m.e.load(a.inputs,original_output=True);assert project_selection(project) is not None and dict(project.input_inventory)==item['input_inventory']
 a.output.mkdir();q=dict(status='RUNNING_SELECTED_FIXED_IRRIGATION70_SEVEN_DAY_JOINT_PILOT_NOT_QUALIFIED',actual_source=head,actual_compile_source=head,optimization=a.optimization,days=7,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),mean7_input=metadata(project),selection_sha256=H(selection_raw),source_A_report_sha256=H(source_raw),commands=[],old_primary_periods_reexecuted=0,new_primary_model_days=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  cmd=list(map(str,[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]))
  started=time.perf_counter()
  with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:result=subprocess.run(cmd,cwd=R,stdout=out,stderr=err,timeout=300)
  q['commands'].append(dict(command=cmd,returncode=result.returncode,seconds=time.perf_counter()-started));save();result.check_returncode()
  bundle=Path(q['bundle']);m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
  q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',7,set(range(1,8)),420);q['new_primary_model_days']=len(data);save()
  rows=[json.loads(line,parse_float=Decimal) for line in (a.output/'trajectory/daily.jsonl').read_text().splitlines()];assert len(rows)==7
  with localcontext() as context:
   context.prec=80;daily=prefix=worst=Decimal(0)
   for row in rows:
    residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);daily=max(daily,abs(residual));prefix+=residual;worst=max(worst,abs(prefix))
    assert row['committed'] and abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
   q['independent_water_budgets']=dict(primary_days=7,daily_max_cm=str(daily),every_prefix_max_cm=str(worst))
   measured=[row['external_flux_cm'][3]+row['external_flux_cm'][5] for row in rows]
   for i,depth in enumerate((0,Decimal('2.4'),0,0,Decimal('1.2'),0,0)):assert abs(measured[i]-depth)<=Decimal('1e-10'),(i,measured)
   q['measured_original_irrigation_cm']=[str(v) for v in measured]
   if project.solute:
    cd=cp=Decimal(0);flows=[Decimal(0)]*6
    for row in rows:
     ledger=row['solute_ledger_mg_cm2'];first=row['solute_start_mg_cm2'];last=row['solute_end_mg_cm2'];residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);cd=max(cd,abs(residual));assert abs(residual)<=Decimal('1e-10') and abs(last-ledger[0])<=Decimal('1e-10')
     flows=[x+y for x,y in zip(flows,ledger[2:8])];residual=last-rows[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);cp=max(cp,abs(residual));assert abs(residual)<=Decimal('1e-10')
    assert all(rows[i]['solute_ledger_mg_cm2'][3]>0 for i in (1,4))
    q['independent_CDE_budgets']=dict(daily_max_mg_cm2=str(cd),every_prefix_max_mg_cm2=str(cp),positive_irrigation_mass_days=[2,5])
   elif project.age:
    from initial_profile_age_ledger import profile as age_ledger
    q['independent_AGE_moment_budget']=age_ledger(a.output)
  q['actual_native_checkpoints']=[]
  for day in range(1,8):
   path=a.output/'trajectory'/f'accepted-column-1-day-{day}.zip'
   with zipfile.ZipFile(path) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
   validate_candidate(raw,receipt,project);q['actual_native_checkpoints'].append(dict(day=day,zip_sha256=H(path.read_bytes()),native_sha256=H(raw),native_bytes=len(raw)))
  q['own_cold']=[own(bundle,a.reference_work,project,a.output/'trajectory',data,3,7,a.output/'own-cold-3')];save()
  q['convergence']=require_convergence(a.output)
  q.update(status='SELECTED_FIXED_IRRIGATION70_SEVEN_DAY_LEDGER_MEASURED_ACTIVE_EVENTS_FULL_NATIVE_COLD_AND_OUTPUT_PASS_INDEPENDENT_NATIVE_INTERFACE_SCIENCE_PENDING',universal_inner_rollback_claimed=False,canonical_admission=False)
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_SELECTED_FIXED_IRRIGATION70_PILOT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_SELECTED_FIXED_IRRIGATION70_PILOT_ORIGINAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)

if __name__=='__main__':main()
