"""Selected new joint fixed-event feedback; preserve every actual source/build/failure role."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_dispatch61 import metadata,validate_candidate
from mean7_irrigation70 import project_selection
from frost_boundary_convergence import require_convergence
H=lambda b:hashlib.sha256(b).hexdigest()

def own_with_cap(build,reference,project,full,data,start,end,out,cap):
 """Same complete native/output comparison as the existing owner, explicit wall cap."""
 from groundwater_water_output import metadata as output_metadata
 from original_output_files import compare
 meta,case=m.validate_bundle(build,reference,project);source=full/f'accepted-column-1-day-{start}.zip';digest=m.sha(source)
 origin=out.with_name(out.name+'-origin');receipt=m.h.verify_checkpoint(source,start,meta['binding'],origin);out.mkdir()
 result,seconds=m.bounded(cap,lambda:m.h.run(m.h.executable(build,'day_donor'),m.h.executable(build,'day_kernel'),case,out,end,checkpoint_day=start,origin=origin,origin_receipt=receipt,runtime=True,publish_day=end,checkpoint_binding=meta['binding'],model=project.model,project=project))
 assert result['first_refusal'] is None,result
 actual=m.rows(out);m.check(actual);assert m.physical(actual)==m.physical(data[start:end])
 with zipfile.ZipFile(full/f'accepted-column-1-day-{end}.zip') as a,zipfile.ZipFile(out/f'accepted-column-1-day-{end}.zip') as b:
  assert a.read('macro.bin')[:8]==m.e.auxiliary_magic(project)
  for name in ('result.end','macro.bin'):assert a.read(name)==b.read(name),name
 files=compare(full/'original',out/'original',output_metadata(project),start,end,project.start_date);assert m.sha(source)==digest
 return dict(start=start,end=end,exact_physical=True,exact_complete_native=True,exact_user_output=files,origin_unchanged=True,seconds=seconds,selected_wall_cap_seconds=cap)

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','reference-work','build','output','source-A-report'):p.add_argument('--'+name,required=True,type=Path)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--selection',type=Path,default=R/'integration/f-ci/nomacro-complete01/SWKMEAN70_RUNTIME_PILOT_SELECTION_V1.json');a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build.is_dir() and not list(a.build.iterdir()) and not a.output.exists()
 selection_raw=a.selection.read_bytes();selection=json.loads(selection_raw)
 assert a.inputs.name in selection['selected_cases'] and a.optimization in selection['optimizations']
 manifest_raw=(a.inputs.parent/'INPUTS.json').read_bytes();assert H(manifest_raw)==selection['input_manifest_sha256']
 item=next(v for v in json.loads(manifest_raw)['cases'] if v['name']==a.inputs.name)
 source_raw=a.source_A_report.read_bytes();source=json.loads(source_raw);assert H(source_raw)==selection['source_A_report_sha256']
 assert len(source['contexts']) in (9,18) and source['compiler_executions']==source['model_executions']==0
 assert any(row['name']==a.inputs.name for row in source['contexts'])
 delta=g('diff','--name-only',selection['source_postimage'],'HEAD','--','app','src','tools','reference').decode().splitlines()
 if delta:
  assert selection.get('inherit_source_A_through_exact_CLI_only_bridge') is True and delta==['tools/solute/run_water.py'],delta
  before=g('cat-file','blob',selection['source_postimage']+':tools/solute/run_water.py')
  after=g('cat-file','blob','HEAD:tools/solute/run_water.py')
  old=b'host_module.COEFFICIENT59_CDE_WATER_CLOCK),';new=b'host_module.COEFFICIENT59_CDE_WATER_CLOCK,host_module.MEAN7_IRRIGATION70_WATER_POLISH),'
  assert before.count(old)==after.count(new)==1 and after.replace(new,old,1)==before
 project=m.e.load(a.inputs,original_output=True,water_polish_policy=selection.get('water_polish_policy'));assert project_selection(project) is not None and dict(project.input_inventory)==item['input_inventory']
 days=item.get('days',7);gifts=item.get('active_gift_days',[2,5]);cold_window=item.get('cold_window',[3,7]);assert days in (4,7) and len(gifts)==2 and 0<cold_window[0]<cold_window[1]<=days
 a.output.mkdir();q=dict(status='RUNNING_SELECTED_FIXED_IRRIGATION70_JOINT_EVENT_PROFILE_NOT_QUALIFIED',actual_source=head,actual_compile_source=head,optimization=a.optimization,days=days,actual_active_gift_days=gifts,actual_cold_window=cold_window,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),mean7_input=metadata(project),selection_sha256=H(selection_raw),source_A_report_sha256=H(source_raw),commands=[],old_primary_periods_reexecuted=0,new_primary_model_days=0,canonical_admission=False)
 q.update(explicit_water_polish_policy=project.water_polish_policy,selected_primary_wall_cap_seconds=selection.get('primary_wall_cap_seconds',420),selected_cold_wall_cap_seconds=selection.get('cold_wall_cap_seconds',90))
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  cmd=list(map(str,[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]))
  if selection.get('water_polish_policy'):cmd+=['--experimental-water-polish-policy',project.water_polish_policy]
  started=time.perf_counter()
  with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:result=subprocess.run(cmd,cwd=R,stdout=out,stderr=err,timeout=300)
  q['commands'].append(dict(command=cmd,returncode=result.returncode,seconds=time.perf_counter()-started));save();result.check_returncode()
  bundle=Path(q['bundle']);m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
  q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',days,set(range(1,days+1)),q['selected_primary_wall_cap_seconds']);q['new_primary_model_days']=len(data);save()
  rows=[json.loads(line,parse_float=Decimal) for line in (a.output/'trajectory/daily.jsonl').read_text().splitlines()];assert len(rows)==days
  with localcontext() as context:
   context.prec=80;daily=prefix=worst=Decimal(0)
   for row in rows:
    residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);daily=max(daily,abs(residual));prefix+=residual;worst=max(worst,abs(prefix))
    assert row['committed'] and abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
   q['independent_water_budgets']=dict(primary_days=days,daily_max_cm=str(daily),every_prefix_max_cm=str(worst))
   measured=[row['external_flux_cm'][3]+row['external_flux_cm'][5] for row in rows]
   expected=[Decimal(0)]*days
   for day,depth in zip(gifts,(Decimal('2.4'),Decimal('1.2'))):expected[day-1]=depth
   for i,depth in enumerate(expected):assert abs(measured[i]-depth)<=Decimal('1e-10'),(i,measured)
   q['measured_original_irrigation_cm']=[str(v) for v in measured]
   if project.solute:
    cd=cp=Decimal(0);flows=[Decimal(0)]*6
    for row in rows:
     ledger=row['solute_ledger_mg_cm2'];first=row['solute_start_mg_cm2'];last=row['solute_end_mg_cm2'];residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);cd=max(cd,abs(residual));assert abs(residual)<=Decimal('1e-10') and abs(last-ledger[0])<=Decimal('1e-10')
     flows=[x+y for x,y in zip(flows,ledger[2:8])];residual=last-rows[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);cp=max(cp,abs(residual));assert abs(residual)<=Decimal('1e-10')
    assert all(rows[day-1]['solute_ledger_mg_cm2'][3]>0 for day in gifts)
    q['independent_CDE_budgets']=dict(daily_max_mg_cm2=str(cd),every_prefix_max_mg_cm2=str(cp),positive_irrigation_mass_days=gifts)
   elif project.age:
    from initial_profile_age_ledger import profile as age_ledger
    q['independent_AGE_moment_budget']=age_ledger(a.output)
  q['actual_native_checkpoints']=[]
  for day in range(1,days+1):
   path=a.output/'trajectory'/f'accepted-column-1-day-{day}.zip'
   with zipfile.ZipFile(path) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
   validate_candidate(raw,receipt,project);q['actual_native_checkpoints'].append(dict(day=day,zip_sha256=H(path.read_bytes()),native_sha256=H(raw),native_bytes=len(raw)))
  start,end=cold_window
  q['own_cold']=[own_with_cap(bundle,a.reference_work,project,a.output/'trajectory',data,start,end,a.output/('own-cold-'+str(start)),q['selected_cold_wall_cap_seconds'])];save()
  q['convergence']=require_convergence(a.output)
  q.update(status=('SELECTED_FIXED_IRRIGATION70_SEVEN_DAY_' if days==7 else 'SELECTED_FIXED_IRRIGATION70_FOUR_DAY_')+'LEDGER_MEASURED_ACTIVE_EVENTS_FULL_NATIVE_COLD_AND_OUTPUT_PASS_INDEPENDENT_NATIVE_INTERFACE_SCIENCE_PENDING',universal_inner_rollback_claimed=False,canonical_admission=False)
 except (subprocess.TimeoutExpired,TimeoutError) as error:q.update(status='CENSORED_SELECTED_FIXED_IRRIGATION70_PILOT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_SELECTED_FIXED_IRRIGATION70_PILOT_ORIGINAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)

if __name__=='__main__':main()
