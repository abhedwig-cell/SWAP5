"""Coherent current source/status/custody controls, no new model execution."""
import argparse,copy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science90.current_scope import check,tree,validate,blob_entry,CONTRACT,FALSE_FLAGS,TRUE_FLAGS,DISPATCH

def run(output):
 baseline=check();now=tree('HEAD');c=json.loads(git('show','HEAD:'+CONTRACT));custody='integration/nomacro-science90/CURRENT_CUSTODY_V1.json';status='integration/nomacro-science90/STATUS.json'
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,custody,status,'tests/nomacro_science89/verify.py','app/hybrid_water/project_window.f90'});original=blobs('HEAD',paths);refused=[]
 def reject(label,fn):
  try:fn()
  except (AssertionError,KeyError,ValueError):refused.append(label)
  else:raise AssertionError(('current90 corruption accepted',label))
 def changed(label,path,body,contract=None):
  data=dict(original);image=dict(now);data[path]=body;image[path]=blob_entry(body)
  if contract is not None:data[CONTRACT]=json.dumps(contract).encode();image[CONTRACT]=blob_entry(data[CONTRACT])
  reject(label,lambda:validate(image,lambda p:data[p]))
 sources=['src/process/mod_cold_root_warm_leaf89.f90','src/adapter/mod_reference_root_surface_energy_observer87.f90','app/hybrid_water/project_window.f90','tests/nomacro_science89/verify.py','tests/nomacro_science90/joint_soil_leaf90.f90','tests/nomacro_science90/retained_frozen_surface87.f90','tests/nomacro_science90/persistent_joint_driver90.f90','tests/nomacro_science90/read_joint90.py','tests/nomacro_science90/native_prior90.py']
 for path in sources:changed('literal-source:'+path,path,original[path]+b'\n! altered\n')
 path='tests/nomacro_science90/joint_soil_leaf90.f90';body=original[path]+b'\n! coherent source hash forgery\n';coherent=copy.deepcopy(c);coherent['fixed_source_sha256'][path]=H(body);changed('coherent-private-carrier-and-source-hash-forgery',path,body,coherent)
 for path in sorted(DISPATCH):
  insertion=c['shared_inverse_insertions'][path][0].encode();changed('removed-new-dispatch:'+path,path,original[path].replace(insertion,b'',1));changed('changed-prior-dispatch:'+path,path,original[path]+b'\n# prior bytes changed\n')
 fields=[(k,True) for k in FALSE_FLAGS]+[(k,False) for k in TRUE_FLAGS]+[('excluded_pair_actual_selections',1),('historical_scientific_equivalence','QUALIFIED'),('actual_native_model_source','0'*40),('actual_native_fresh_reader','0'*40),('native_original_HTTP_members',0),('native_full_binary_image_pairs',0),('native_exact_binary_image_pairs',0),('native_actual_compiles',0),('native_actual_model_processes',0),('native_committed_intervals',0),('native_new_joint_soil_skin_heat_trial_periods',0),('native_actual_post_soil_leaf_refusals',0),('native_exact_direct_retry_full_joint_images',0),('native_reader_controls_refused',0),('native_descriptor_identity_role_controls_refused',0),('native_stale_refusals',0),('native_forged_refusals',0),('native_exact_own_cold_joint_image_pairs',0),('local_full_binary_image_pairs',0),('local_exact_binary_image_pairs',0),('local_reader_controls_refused',0),('leaf_range_C',[-20,50]),('liquid_donor_range_C',[-21,20])]
 for key,value in fields:
  altered=json.loads(original[status]);altered[key]=value;changed('status:'+key,status,json.dumps(altered).encode())
 altered=json.loads(original[custody]);altered['native90']['sha256']='0'*64;coherent=copy.deepcopy(c);coherent['scientific_custody']=altered;changed('coherent-custody-and-contract-forgery',custody,json.dumps(altered).encode(),coherent)
 assert git('rev-parse','HEAD').decode().strip()==baseline['actual_head'] and not git('status','--porcelain')
 r=dict(status='CURRENT90_COHERENT_SOURCE_CUSTODY_AND_BOUNDED_SCIENTIFIC_PROMOTION_CONTROLS_PASS',actual_head=baseline['actual_head'],refused=refused,count=len(refused),source_and_raw_bytes_unchanged=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,excluded_pair_actual_selections=0)
 if output is not None:output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);run(p.parse_args().output)
