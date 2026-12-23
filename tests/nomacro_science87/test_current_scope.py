"""Coherent source/status and independent physical/read-only provenance corruption controls."""
import argparse,copy,io,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science87.current_scope import check,tree,validate,blob_entry,CONTRACT,FALSE_FLAGS,TRUE_FLAGS,DISPATCH
from tests.nomacro_science87.evidence import PINS,bounded_report,controls_report,readonly_receipt

def run(output):
 baseline=check();now=tree('HEAD');c=json.loads(git('show','HEAD:'+CONTRACT));targets=['src/adapter/mod_reference_root_energy_observer85.f90','src/adapter/mod_reference_root_surface_energy_observer87.f90','app/hybrid_water/project_window.f90','tests/nomacro_science86/verify.py','tests/nomacro_science87/root_point_persistent87.f90','tests/nomacro_science87/read_persistent87.py']
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science87/STATUS.json'}|set(targets));original=blobs('HEAD',paths);refused=[]
 def reject(label,fn):
  try:fn()
  except (AssertionError,KeyError,ValueError):refused.append(label)
  else:raise AssertionError(('corruption accepted',label))
 def changed(label,path,body,contract=None):
  data=dict(original);image=dict(now);data[path]=body;image[path]=blob_entry(body)
  if contract is not None:data[CONTRACT]=json.dumps(contract).encode();image[CONTRACT]=blob_entry(data[CONTRACT])
  reject(label,lambda:validate(image,lambda p:data[p]))
 for path in targets:changed('literal-source:'+path,path,original[path]+b'\n! altered\n')
 cc=json.loads(original[CONTRACT]);path=targets[-2];body=original[path]+b'\n! coherent source alteration\n';cc['fixed_source_sha256'][path]=H(body);changed('coherent-fixture-and-hash-forgery',path,body,cc)
 for path in sorted(DISPATCH):
  insertion=json.loads(original[CONTRACT])['shared_inverse_insertions'][path][0].encode();changed('removed-new-dispatch:'+path,path,original[path].replace(insertion,b'',1));changed('changed-prior-dispatch:'+path,path,original[path]+b'\n# changed prior bytes\n')
 path='integration/nomacro-science87/STATUS.json';fields=[(k,True) for k in FALSE_FLAGS]+[(k,False) for k in TRUE_FLAGS]+[('excluded_pair_actual_selections',1),('original_native_job_terminal_failures',0),('original_native_job_terminal_successes',4),('corrected_host_readonly_jobs_terminal_success',0),('native_exact_full_state_image_pair_comparisons',119),('native_corrected_physical_reader_controls_refused',0),('native_original_compiles',0),('native_original_model_processes',0),('root_prescribed_rates_cm_day',[.002,.002]),('actual_soil_heat_J_m2_per_cell_per_interval',[43200,-17280,25920]),('original_mistyped_soil_power_condition','QUALIFIED')]
 for key,value in fields:
  s=json.loads(original[path]);s[key]=value;changed('status:'+key,path,json.dumps(s).encode())
 s=json.loads(original[path]);s['inherited_science86_status']['native_diagnostic_bitwise_equal_across_profiles']=True;changed('old86-residual-differences-promoted',path,json.dumps(s).encode())
 local=RetainedArchive(PINS['local']);r=json.loads(local.read('audit/PERSISTENT_O0_READ87_V1.json'))
 for key,value in [('universal_private_rollback_qualified',True),('production_B1_heat_defect_established',True),('model_executions',1),('same_actual_solve_observer_bindings_refused',0)]:
  q=copy.deepcopy(r);q[key]=value;reject('physical-report:'+key,lambda q=q:bounded_report(q,False))
 for key,value in [('local_actual_Reference_water',1e-10),('column_complete_interval_energy',1e-3),('fixed_origin_global_complete_energy',1e-3),('actual_root_liquid_caloric_port',1e-8)]:
  q=copy.deepcopy(r);q['maxima'][key]=value;reject('physical-report:limit:'+key,lambda q=q:bounded_report(q,False))
 q=copy.deepcopy(r);q['rows'][0]['actual_root_rates_cm_day']=[.002,.002];reject('physical-report:root-rate',lambda:bounded_report(q,False))
 q=copy.deepcopy(r);q['counts']['cold_native_image_pairs']=0;reject('physical-report:cold-count',lambda:bounded_report(q,False))
 ar=RetainedArchive(PINS['native']);mf=ar.manifest;aid=next(iter(mf['corrected_readonly_HTTP_members']));z=zipfile.ZipFile(io.BytesIO(ar.read('corrected-readonly-http/'+aid+'.zip')));names={Path(n).name:n for n in z.namelist() if not n.endswith('/')};receipt=json.loads(z.read(names['READ_ONLY87_RESULT.json']));control=json.loads(z.read(names['CORRECTED_CURRENT_CONTROLS87.json']))
 for key,value in [('positive_control_reports_kept_in_memory',False),('full_baseline_report_exact_after_controls',False),('all_original_source_and_raw_bytes_unchanged',False)]:
  q=copy.deepcopy(control);q[key]=value;reject('corrected-control:'+key,lambda q=q:controls_report(q,True))
 q=copy.deepcopy(control);q['refused']=q['refused'][:-1];reject('corrected-control:missing-negative',lambda:controls_report(q,True))
 for key,value in [('original_native_jobs_remain_failure',False),('compiler_executions',1),('model_executions',1),('actual_reader','0'*40),('actual_original_producer','0'*40),('original_regular_members_read_and_unchanged',150),('corrected_physical_recovery_and_cold_controls_refused',0),('corrected_immutable_directory_guard_tested_with_output_inside_input_directory',False)]:
  q=copy.deepcopy(receipt);q[key]=value;reject('read-only-receipt:'+key,lambda q=q:readonly_receipt(q))
 q=copy.deepcopy(receipt);q['observed_child_commands'].append(['gfortran','-c','unqualified.f90']);reject('read-only-receipt:compiler-child',lambda:readonly_receipt(q))
 q=copy.deepcopy(receipt);q['original']['original_profile_matches_current_host']=False;reject('read-only-receipt:foreign-host',lambda:readonly_receipt(q))
 assert git('rev-parse','HEAD').decode().strip()==baseline['actual_head'] and not git('status','--porcelain')
 result=dict(status='CURRENT87_COHERENT_SOURCE_STATUS_ENERGY_AND_READONLY_REFUSAL_CONTROLS_PASS',actual_head=baseline['actual_head'],refused=refused,count=len(refused),source_and_raw_bytes_unchanged=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
 if output is not None:output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result));return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);run(p.parse_args().output)
