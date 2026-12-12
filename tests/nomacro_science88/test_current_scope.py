"""Coherent source, status, physical-report and diagnostic-difference refusal controls."""
import argparse,copy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git,blobs,RetainedArchive
from tests.nomacro_science88.current_scope import check,tree,validate,blob_entry,CONTRACT,FALSE_FLAGS,TRUE_FLAGS,DISPATCH
from tests.nomacro_science88.evidence import PINS,bounded_report,controls_report,typed_differences

def run(output):
 baseline=check();now=tree('HEAD');c=json.loads(git('show','HEAD:'+CONTRACT));paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science88/STATUS.json','tests/nomacro_science87/verify.py','app/hybrid_water/project_window.f90'});original=blobs('HEAD',paths);refused=[]
 def reject(label,fn):
  try:fn()
  except (AssertionError,KeyError,ValueError):refused.append(label)
  else:raise AssertionError(('corruption accepted',label))
 def changed(label,path,body,contract=None):
  data=dict(original);image=dict(now);data[path]=body;image[path]=blob_entry(body)
  if contract is not None:data[CONTRACT]=json.dumps(contract).encode();image[CONTRACT]=blob_entry(data[CONTRACT])
  reject(label,lambda:validate(image,lambda p:data[p]))
 for path in ['src/adapter/mod_reference_root_surface_energy_observer87.f90','src/adapter/mod_reference_richards_legacy_binding.f90','app/hybrid_water/project_window.f90','tests/nomacro_science87/verify.py','tests/nomacro_science88/root_point_workspace_driver88.f90','tests/nomacro_science88/read_workspace88.py']:
  changed('literal-source:'+path,path,original[path]+b'\n! altered\n')
 c=json.loads(original[CONTRACT]);path='tests/nomacro_science88/root_point_workspace_driver88.f90';body=original[path]+b'\n! coherent alteration\n'
 from tests.nomacro_science71.git_bytes import H
 c['fixed_source_sha256'][path]=H(body);changed('coherent-fixture-and-hash-forgery',path,body,c)
 for path in sorted(DISPATCH):
  insertion=json.loads(original[CONTRACT])['shared_inverse_insertions'][path][0].encode()
  changed('removed-new-dispatch:'+path,path,original[path].replace(insertion,b'',1))
  changed('changed-prior-dispatch:'+path,path,original[path]+b'\n# changed prior bytes\n')
 path='integration/nomacro-science88/STATUS.json'
 fields=[(k,True) for k in FALSE_FLAGS]+[(k,False) for k in TRUE_FLAGS]+[('excluded_pair_actual_selections',1),('native_exact_diagnostic_image_pair_comparisons',36),('native_unequal_diagnostic_image_pair_comparisons',0),('native_residual_difference_source_cause','ESTABLISHED'),('native_residual_difference_word_offsets',[]),('native_actual_backend_calls',12),('native_changed_root_one_Newton_refusals',0),('root_rates_A_cm_day',[0.,0.]),('failed_root_rates_B_cm_day',[.001,.002])]
 for key,value in fields:
  s=json.loads(original[path]);s[key]=value;changed('status:'+key,path,json.dumps(s).encode())
 a=RetainedArchive(PINS['local']);r=json.loads(a.read('audit/LOCAL_O0_CONTROLS88_V1-BASELINE.json'))
 for key,value in [('actual_failed_Newton_iterations',0),('actual_failed_observer_status',0),('actual_accepted_A_value_packet_cleared_after_failed_B',False),('same_workspace_direct_retry_without_reset_or_restore',False),('actual_failed_root_rates_B_cm_day',[.001,.002]),('model_executions',1),('universal_private_rollback_qualified',True)]:
  q=copy.deepcopy(r);q[key]=value;reject('physical-report:'+key,lambda q=q:bounded_report(q,False))
 q=copy.deepcopy(r);q['maxima']['local_water_mass_kg_m2']=1e-10;reject('physical-report:mass-limit',lambda:bounded_report(q,False))
 q=copy.deepcopy(r);q['raw_images']['retry.bin']={'bytes':0,'sha256':'0'*64};reject('physical-report:retry-image',lambda:bounded_report(q,False))
 q=json.loads(a.read('audit/LOCAL_O0_CONTROLS88_V1.json'));q['refused']=q['refused'][:-1];reject('missing-physical-negative',lambda:controls_report(q))
 a=RetainedArchive(PINS['native']);d=json.loads(a.read('audit/ORIGINAL_NATIVE_RESIDUAL_DIFFERENCES88_V1.json'))
 for key,value in [('exact_full_diagnostic_pairs',36),('unequal_full_diagnostic_pairs',0),('accepted_witness_different_zero_based_word_offsets',[]),('refused_B_different_zero_based_word_offsets',[]),('source_level_cause','FMA_ASSUMED'),('all_other_serialized_words_exact',False),('profile_local_baseline_retry_pristine_full_images_exact',False),('whole_project_cross_opt_bitwise_qualified',True),('original_failed_B_remains_refused',False)]:
  q=copy.deepcopy(d);q[key]=value;reject('native-difference:'+key,lambda q=q:typed_differences(q))
 assert git('rev-parse','HEAD').decode().strip()==baseline['actual_head'] and not git('status','--porcelain')
 result=dict(status='CURRENT88_COHERENT_REFUSAL_CONTROLS_PASS',actual_head=baseline['actual_head'],refused=refused,count=len(refused),source_and_raw_bytes_unchanged=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
 if output is not None:output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result));return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);run(p.parse_args().output)
