"""One new thermal mean7 primary/cold window; original owners and unchanged limits."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,io,json,shutil,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m,own
from frost_boundary_convergence import require_convergence
from mean7_dispatch61 import validate_candidate,metadata
H=lambda b:hashlib.sha256(b).hexdigest()

def source_A(identity,inputs,optimization,local_report=None):
 if local_report is not None:
  raw=local_report.read_bytes();report=json.loads(raw);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
  assert not subprocess.check_output(['git','diff','--name-only',report['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
  assert report['emitted']==120 and report['refused']==0 and not report['blocked_calls']
  emission=next(v for v in report['contexts'] if v['name']==Path(inputs).name)['emission']
  assert emission['actual_head']==report['actual_source'] and emission['compiler_executions']==emission['model_executions']==0
  assert identity['donor_generated']==emission['generated']
  assert identity['donor_flags']==['-'+optimization,*emission['donor_flags'][1:]]
  for actual,prior in [('donor_objects','unchanged_donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert identity[actual]==emission[prior],actual
  return dict(actual_current_platform_source_A_sha256=H(raw),actual_original_source_A=report['actual_source'],actual_current_observer=head,all_actual_compiled_SOURCE_equal_actual_platform_A=True,all_actual_platform_objects_modules_flags_and_library_equal_platform_A=True,compiler_executions_in_source_A=0,model_executions_in_source_A=0)
 data='544a87d273587cbb3335a4d7b6e2e0b35571359c';stem='SWKMEAN66_COMPLETE_SOURCE_INTERFACES_WHOLE_EXISTING_NATIVE_CROP_PARENTS_REFERENCE_CONTROLS_AND_ORIGINAL_OBSERVER_ROLES_RAW_V2';prefix='integration/f-ci/nomacro-complete01/'
 def blob(n):return subprocess.check_output(['git','cat-file','blob',data+':'+prefix+n],cwd=R)
 meta=json.loads(blob(stem+'.json'));body=b''.join(blob(v['file']) for v in meta['parts']);assert H(body)==meta['sha256']=='4381b0c5fb3269aaf3b052920dacb39cab986abcb48bd7cb2d3a55e4ed7a30d7'
 with zipfile.ZipFile(io.BytesIO(body)) as z:report=json.loads(z.read('original-records/SWKMEAN66_FULL_A120_COMPOSED_SOURCE_INTERFACES_V1.json'))
 item=next(v for v in report['contexts'] if v['name']==Path(inputs).name);emission=item['emission']
 assert identity['donor_generated']==emission['generated']
 assert sys.platform=='win32' and identity['donor_flags']==['-'+optimization,*emission['donor_flags'][1:]]
 for actual,prior in [('donor_objects','unchanged_donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert identity[actual]==emission[prior],actual
 return dict(actual_source_A_data=data,actual_original_source_A_emission=emission['actual_head'],actual_source_A_archive_sha256=meta['sha256'],all_actual_compiled_SOURCE_equal_original_A=True,all_unchanged_donor_objects_modules_and_library_equal_original_A=True,actual_selected_optimization=optimization,only_selected_optimization_flag_differs=optimization!='O0')


def main():
 p=argparse.ArgumentParser()
 for n in ('inputs','reference-work','build','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--source-A-report',type=Path);p.add_argument('--reuse-primary',type=Path);p.add_argument('--reuse-build',type=Path);a=p.parse_args();assert (a.reuse_primary is None)==(a.reuse_build is None)
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir()) and not a.output.exists();a.output.mkdir()
 project=m.e.load(a.inputs,original_output=True);switch=m.e.switches((a.inputs/'swap.swp').read_text(encoding='cp1252'));assert switch['SWHEA']==1 and switch['SWKMEAN']==7 and switch['SWCALT'] in (1,2) and switch['SWCROP']==1
 from mean7_crop_boundary66 import project_selection,metadata as crop_boundary_metadata
 assert project_selection(project) is not None
 q=dict(status='RUNNING_NEW_CROP_BOUNDARY66_MEAN7_PRIMARY_NOT_QUALIFIED',actual_source=head,optimization=a.optimization,days=4,input_inventory=dict(project.input_inventory),bundle=str(a.build/'bundle'),actual_switches={k:switch.get(k) for k in ('SWHEA','SWCALT','SWSOLU','SWSP','SWDC','SWKMEAN','SWBOTB','SWTILL')},mean7_input=metadata(project),software_fixture_not_historical_field_case=True,old_primary_periods_reexecuted=0,commands=[],canonical_admission=False)
 if a.reuse_primary is not None:
  old_raw=(a.reuse_primary/'RESULT.json').read_bytes();old=json.loads(old_raw)
  assert old['status']=='FAILED_NEW_CROP_BOUNDARY66_MEAN7_PRIMARY_OR_COLD_NOT_QUALIFIED' and old['error']=='AssertionError()' and 'if water_export:assert any' in old['traceback']
  assert old['trajectory']['days']==4 and old['input_inventory']==dict(project.input_inventory) and 'own_cold' not in old
  assert not subprocess.check_output(['git','diff','--name-only',old['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
  assert H((a.reuse_build/'BUILD.json').read_bytes())==old['actual_BUILD_sha256']
  q.update(actual_source=old['actual_source'],actual_current_observer=head,bundle=str(a.reuse_build),new_primary_model_days=0,original_failed_primary_report=dict(path=str(a.reuse_primary/'RESULT.json'),sha256=H(old_raw),actual_original_status=old['status'],actual_original_model_producer=old['actual_source'],actual_original_bundle=old['bundle'],original_error=old['error']),original_build_commands_inherited_without_execution=old['commands'],original_primary_not_reexecuted=True)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  if a.reuse_primary is None:
   cmd=list(map(str,[sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',a.inputs,'--original-output','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',q['bundle']]))
   started=time.perf_counter()
   with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:v=subprocess.run(cmd,cwd=R,stdout=out,stderr=err,timeout=300)
   q['commands'].append(dict(command=cmd,returncode=v.returncode,seconds=time.perf_counter()-started));save();v.check_returncode()
  bundle=Path(q['bundle']);meta,_=m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=H((bundle/'BUILD.json').read_bytes());save()
  q['actual_source_A_compiled_closure']=source_A(meta['identity'],a.inputs,a.optimization,a.source_A_report);assert meta['identity'].get('mean7_crop_boundary66')==crop_boundary_metadata(project) and 'mean7_thermal_boundary65' not in meta['identity'];save()
  if a.reuse_primary is None:
   q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',4,{1,2,4},300);q['new_primary_model_days']=4;save()
  else:
   shutil.copytree(a.reuse_primary/'trajectory',a.output/'trajectory');copies={}
   for path in (a.reuse_primary/'trajectory').rglob('*'):
    if path.is_file():
     rel=path.relative_to(a.reuse_primary/'trajectory');body=path.read_bytes();assert (a.output/'trajectory'/rel).read_bytes()==body;copies[rel.as_posix()]=dict(bytes=len(body),sha256=H(body))
   q['exact_original_primary_materialization']=copies;q['trajectory']=old['trajectory'];data=m.rows(a.output/'trajectory');assert len(data)==4;m.check(data);save()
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
    from mean7_crop_boundary66_export_activity import observe as export_activity
    q['chemical_export_activity']=export_activity(rows)
    if switch['SWDC']==1:assert all(v>0 for v in decay),'Selected original thermal decomposition inactive'
    else:assert all(v==0 for v in decay)
    q['actual_decomposition_mg_cm2']=[str(v) for v in decay];q['decomposition_activity']='POSITIVE_ORIGINAL_THERMAL_DECOMPOSITION_LEDGER' if switch['SWDC']==1 else 'CONSERVATIVE_SWDC0'
   elif project.age:
    from initial_profile_age_ledger import profile as age_ledger
    q['independent_AGE_moment_budget']=age_ledger(a.output);assert rows[-1]['age_end_cm_day']>rows[0]['age_start_cm_day']
  q['actual_native_checkpoints']=[]
  for day in (1,2,4):
   path=a.output/'trajectory'/f'accepted-column-1-day-{day}.zip'
   with zipfile.ZipFile(path) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
   validate_candidate(raw,receipt,project);q['actual_native_checkpoints'].append(dict(day=day,zip_sha256=H(path.read_bytes()),native_sha256=H(raw),native_bytes=len(raw)))
  q['own_cold']=[own(bundle,a.reference_work,project,a.output/'trajectory',data,2,4,a.output/'own-cold-2')];save();q['convergence']=require_convergence(a.output);q['new_cold_model_days']=2
  q.update(status='NEW_CROP_BOUNDARY66_MEAN7_FOURDAY_DAILY_PREFIX_CONSTITUENT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_ADDITIONAL_INTERFACE_SCIENCE_PENDING',heat_energy_PDE_equivalence_claimed=False,temperature_native_pointwise_and_positive_decay_law_qualification='SEPARATE_REQUIRED_OBSERVER_NOT_CLAIMED_BY_LEDGER',canonical_admission=False)
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_NEW_CROP_BOUNDARY66_MEAN7_BUILD_OR_PRIMARY_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_NEW_CROP_BOUNDARY66_MEAN7_PRIMARY_OR_COLD_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
