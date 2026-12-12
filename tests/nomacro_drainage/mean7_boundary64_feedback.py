"""Boundary64 primary/cold window; zero outward flow is physical, all balance limits unchanged."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,shutil,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from frost_boundary_convergence import require_convergence
from mean7_dispatch61 import validate_candidate,metadata
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for n in ('inputs','reference-work','build','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--adopt-primary',type=Path);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and (a.adopt_primary or not list(a.build.iterdir())) and not a.output.exists();a.output.mkdir()
 project=m.e.load(a.inputs,original_output=True);switch=m.e.switches((a.inputs/'swap.swp').read_text(encoding='cp1252'));assert switch['SWHEA']==0 and switch['SWKMEAN']==7 and switch['SWCALT'] in (1,2)
 from mean7_boundary64 import project_selection
 assert project_selection(project) is not None
 q=dict(status='RUNNING_NEW_BOUNDARY64_MEAN7_PRIMARY_NOT_QUALIFIED',actual_source=head,optimization=a.optimization,days=4,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),actual_switches={k:switch.get(k) for k in ('SWHEA','SWCALT','SWSOLU','SWSP','SWDC','SWKMEAN','SWBOTB','SWTILL','SWDRA','SWCROP','SWINCO')},mean7_input=metadata(project),software_fixture_not_historical_field_case=True,old_primary_periods_reexecuted=0,commands=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  if a.adopt_primary:
   old_raw=(a.adopt_primary/'RESULT.json').read_bytes();old=json.loads(old_raw)
   assert old['status']=='FAILED_NEW_BOUNDARY64_MEAN7_PRIMARY_OR_COLD_NOT_QUALIFIED'
   assert 'solute_ledger_mg_cm2' in old['traceback'] and '[5]>0' in old['traceback']
   assert old['input_inventory']==dict(project.input_inventory) and old['trajectory']['status']=='SHORT_PASS'
   assert not subprocess.check_output(['git','diff','--name-only',old['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
   bundle=a.build/'bundle';meta,_=m.validate_bundle(bundle,a.reference_work,project)
   assert H((bundle/'BUILD.json').read_bytes())==old['actual_BUILD_sha256']
   shutil.copytree(a.adopt_primary/'trajectory',a.output/'trajectory')
   q.update(actual_source=old['actual_source'],actual_observer=head,actual_BUILD_sha256=old['actual_BUILD_sha256'],trajectory=old['trajectory'],original_failed_primary_result_sha256=H(old_raw),retained_primary_days=4,new_primary_days=0,original_BUILD_or_native_rewritten=False)
   (a.output/'original_failed_primary_RESULT.json').write_bytes(old_raw)
   data=m.rows(a.output/'trajectory');assert len(data)==4
  else:
   cmd=list(map(str,[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]))
   started=time.perf_counter()
   with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:v=subprocess.run(cmd,cwd=R,stdout=out,stderr=err,timeout=300)
   q['commands'].append(dict(command=cmd,returncode=v.returncode,seconds=time.perf_counter()-started));save();v.check_returncode()
   bundle=Path(q['bundle']);meta,_=m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
   q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',4,{1,2,4},300);save()
   q['new_primary_days']=4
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
    q['observed_CDE_signed_bottom_mg_cm2']=[str(row['solute_ledger_mg_cm2'][4]) for row in rows]
    q['observed_CDE_drainage_export_mg_cm2']=[str(row['solute_ledger_mg_cm2'][5]) for row in rows]
    water_export=any(row['drainage_outward_cm']>0 or row['bottom_outward_cm']>0 for row in rows)
    # Original ledger is [stock,delta,rain,irrigation,SIGNED bottom,drain,decay,root,residual].
    # Bottom export is negative slot4; slot5 alone is lateral drainage.
    if water_export:assert any(row['solute_ledger_mg_cm2'][5]>0 or row['solute_ledger_mg_cm2'][4]<0 for row in rows)
    q['positive_chemical_export_required_when_actual_water_export_active']=water_export
    # Original noheat branch sets ftemp=0, including SWDC1 (already retained in61).
    assert switch['SWHEA']==0 and all(v==0 for v in decay),'Original noheat decomposition contract changed'
    q['actual_decomposition_mg_cm2']=[str(v) for v in decay]
    q['decomposition_activity']='INACTIVE_ORIGINAL_NOHEAT_FTEMP_ZERO_NOT_ACTIVE_DECAY_EVIDENCE'
   elif project.age:
    from initial_profile_age_ledger import profile as age_ledger
    q['independent_AGE_moment_budget']=age_ledger(a.output);assert rows[-1]['age_end_cm_day']>rows[0]['age_start_cm_day']
  q['actual_native_checkpoints']=[]
  for day in (1,2,4):
   path=a.output/'trajectory'/f'accepted-column-1-day-{day}.zip'
   with zipfile.ZipFile(path) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
   validate_candidate(raw,receipt,project);q['actual_native_checkpoints'].append(dict(day=day,zip_sha256=H(path.read_bytes()),native_sha256=H(raw),native_bytes=len(raw)))
  q['own_cold']=[own(bundle,a.reference_work,project,a.output/'trajectory',data,2,4,a.output/'own-cold-2')];save();q['convergence']=require_convergence(a.output)
  q.update(status='NEW_BOUNDARY64_MEAN7_FOURDAY_DAILY_PREFIX_CONSTITUENT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_ADDITIONAL_INTERFACE_SCIENCE_PENDING',heat_energy_PDE_equivalence_claimed=False,boundary_event_hydraulic_cache_and_public_transaction_qualification='SEPARATE_REQUIRED_OBSERVER_NOT_CLAIMED_BY_LEDGER',canonical_admission=False)
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_NEW_BOUNDARY64_MEAN7_BUILD_OR_PRIMARY_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_NEW_BOUNDARY64_MEAN7_PRIMARY_OR_COLD_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
