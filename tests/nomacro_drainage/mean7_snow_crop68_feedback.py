"""Selected Snow/crop68 event feedback using the unchanged thermal65 ledger/cold method.

Optional pre-model recovery retains the original compiled BUILD and source role.
"""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from frost_boundary_convergence import require_convergence
from mean7_dispatch61 import validate_candidate,metadata
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for n in ('inputs','reference-work','build','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True)
 p.add_argument('--source-A-report',type=Path,required=True);p.add_argument('--reuse-failed-profile',type=Path);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir()) and not a.output.exists();a.output.mkdir()
 project=m.e.load(a.inputs,original_output=True);switch=m.e.switches((a.inputs/'swap.swp').read_text(encoding='cp1252'));assert switch['SWHEA']==1 and switch['SWKMEAN']==7 and switch['SWCALT'] in (1,2)
 from mean7_snow_crop68 import project_selection
 assert project_selection(project) is not None
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN68_SNOW_CROP_B_C_RUNTIME_SELECTION_V1.json').read_bytes());assert selection['B']['selected'] and a.optimization in selection['B']['optimizations']
 manifest=(a.inputs.parent/'INPUTS.json').read_bytes();assert H(manifest)==selection['input_manifest_sha256'];item=next(v for v in json.loads(manifest)['cases'] if v['name']==a.inputs.name);assert dict(project.input_inventory)==item['input_inventory']
 source_A_raw=a.source_A_report.read_bytes();sourceA=json.loads(source_A_raw)
 if sourceA['actual_manifest_sha256']==H(manifest):source_name=a.inputs.name
 else:
  assert H(source_A_raw)==selection['source_A_report_sha256'];source_name=item['parent_source_case']
 context=next(v for v in sourceA['contexts'] if v['name']==source_name);assert 'emission' in context and sourceA['compiler_executions']==sourceA['model_executions']==0
 delta=subprocess.check_output(['git','diff','--name-only',sourceA['actual_source'],head,'--','app','src','tools','reference'],cwd=R,text=True).splitlines();assert set(delta)<={'app/hybrid_water/snow_water_groundwater_source_guard.py'}
 q=dict(status='RUNNING_SELECTED_SNOW_CROP68_EVENT_B_NOT_QUALIFIED',actual_source=head,optimization=a.optimization,days=4,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),actual_switches={k:switch.get(k) for k in ('SWHEA','SWCALT','SWSOLU','SWSP','SWDC','SWKMEAN','SWBOTB','SWTILL')},mean7_input=metadata(project),software_fixture_not_historical_field_case=True,old_primary_periods_reexecuted=0,commands=[],canonical_admission=False)
 q.update(source_A_report_sha256=H(a.source_A_report.read_bytes()),selection_sha256=H((R/'integration/f-ci/nomacro-complete01/SWKMEAN68_SNOW_CROP_B_C_RUNTIME_SELECTION_V1.json').read_bytes()),new_primary_model_days=0,actual_compile_source=head,original_thermal65_controller_sha256=H(Path(__file__).with_name('mean7_thermal_boundary65_feedback.py').read_bytes()))
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  cmd=list(map(str,[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]))
  if a.reuse_failed_profile:
   original_raw=(a.reuse_failed_profile/'RESULT.json').read_bytes();original=json.loads(original_raw);assert original['status'].startswith('FAILED_') and 'trajectory' not in original and original['commands'][-1]['returncode']==0
   q.update(bundle=original['bundle'],actual_compile_source=original['actual_source'],original_failed_profile_sha256=H(original_raw),compiler_executions=0,reused_original_BUILD_without_rebinding=True);save()
  else:
   started=time.perf_counter()
   with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:v=subprocess.run(cmd,cwd=R,stdout=out,stderr=err,timeout=300)
   q['commands'].append(dict(command=cmd,returncode=v.returncode,seconds=time.perf_counter()-started));save();v.check_returncode()
  bundle=Path(q['bundle']);meta,_=m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
  q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',4,{1,2,3,4},300);q['new_primary_model_days']=4;save()
  rows=[json.loads(line,parse_float=Decimal) for line in (a.output/'trajectory/daily.jsonl').read_text().splitlines()];assert len(rows)==4
  with localcontext() as context:
   context.prec=80;daily=prefix=worst=Decimal(0)
   for row in rows:
    residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);daily=max(daily,abs(residual));prefix+=residual;worst=max(worst,abs(prefix));assert row['committed'] and abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
   q['independent_water_budgets']=dict(primary_days=4,daily_max_cm=str(daily),every_prefix_max_cm=str(worst))
   if project.solute:
    cd=cp=Decimal(0);flows=[Decimal(0)]*6
    for row in rows:
     ledger=row['solute_ledger_mg_cm2'];first=row['solute_start_mg_cm2'];last=row['solute_end_mg_cm2'];residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);cd=max(cd,abs(residual));assert abs(residual)<=Decimal('1e-10') and abs(last-ledger[0])<=Decimal('1e-10')
     flows=[x+y for x,y in zip(flows,ledger[2:8])];residual=last-rows[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);cp=max(cp,abs(residual));assert abs(residual)<=Decimal('1e-10')
    q['independent_CDE_budgets']=dict(daily_max_mg_cm2=str(cd),every_prefix_max_mg_cm2=str(cp));decay=[row['solute_ledger_mg_cm2'][6] for row in rows]
    assert rows[0]['solute_start_mg_cm2']>0
    water_export=any(row['drainage_outward_cm']>0 or row['bottom_outward_cm']>0 for row in rows)
    if water_export:assert any(row['solute_ledger_mg_cm2'][5]>0 or row['solute_ledger_mg_cm2'][4]<0 for row in rows)
    q['positive_chemical_export_required_when_actual_water_export_active']=water_export
    if switch['SWDC']==1:assert all(v>0 for v in decay),'Selected original thermal decomposition inactive'
    else:assert all(v==0 for v in decay)
    q['actual_decomposition_mg_cm2']=[str(v) for v in decay];q['decomposition_activity']='POSITIVE_ORIGINAL_THERMAL_DECOMPOSITION_LEDGER' if switch['SWDC']==1 else 'CONSERVATIVE_SWDC0'
   elif project.age:
    from initial_profile_age_ledger import profile as age_ledger
    q['independent_AGE_moment_budget']=age_ledger(a.output);assert rows[-1]['age_end_cm_day']>rows[0]['age_start_cm_day']
  q['actual_native_checkpoints']=[]
  for day in (1,2,3,4):
   path=a.output/'trajectory'/f'accepted-column-1-day-{day}.zip'
   with zipfile.ZipFile(path) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
   validate_candidate(raw,receipt,project);q['actual_native_checkpoints'].append(dict(day=day,zip_sha256=H(path.read_bytes()),native_sha256=H(raw),native_bytes=len(raw)))
  q['own_cold']=[own(bundle,a.reference_work,project,a.output/'trajectory',data,2,4,a.output/'own-cold-2')];save();q['convergence']=require_convergence(a.output)
  q.update(status='SELECTED_SNOW_CROP68_EVENT_B_FOURDAY_LEDGER_FULL_NATIVE_COLD_AND_OUTPUT_PASS_INDEPENDENT_EVENT_CACHE_SCIENCE_PENDING',heat_energy_PDE_equivalence_claimed=False,temperature_native_pointwise_and_positive_decay_law_qualification='SEPARATE_REQUIRED_OBSERVER_NOT_CLAIMED_BY_LEDGER',canonical_admission=False)
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_SELECTED_SNOW_CROP68_B_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_SELECTED_SNOW_CROP68_B_ACTUAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
