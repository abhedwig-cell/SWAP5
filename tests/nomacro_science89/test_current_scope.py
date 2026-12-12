"""Coherent source, scientific promotion and independent root-port controls."""
import argparse,copy,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science89.current_scope import check,tree,validate,blob_entry,CONTRACT,FALSE_FLAGS,TRUE_FLAGS,DISPATCH,KERNEL
from tests.nomacro_science89.evidence import pins,check_controls
from tests.nomacro_science89 import read_leaf89 as physical

def run(output):
 baseline=check();now=tree('HEAD');c=json.loads(git('show','HEAD:'+CONTRACT));paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science89/STATUS.json','tests/nomacro_science88/verify.py','app/hybrid_water/project_window.f90'});original=blobs('HEAD',paths);refused=[]
 def reject(label,fn):
  try:fn()
  except (AssertionError,KeyError,ValueError):refused.append(label)
  else:raise AssertionError(('corruption accepted',label))
 def changed(label,path,body,contract=None):
  data=dict(original);image=dict(now);data[path]=body;image[path]=blob_entry(body)
  if contract is not None:data[CONTRACT]=json.dumps(contract).encode();image[CONTRACT]=blob_entry(data[CONTRACT])
  reject(label,lambda:validate(image,lambda p:data[p]))
 for path in [KERNEL,'src/process/mod_dry_canopy_energy19.f90','src/adapter/mod_reference_root_surface_energy_observer87.f90','app/hybrid_water/project_window.f90','tests/nomacro_science88/verify.py','tests/nomacro_science89/cold_root_leaf_driver89.f90','tests/nomacro_science89/read_leaf89.py']:
  changed('literal-source:'+path,path,original[path]+b'\n! altered\n')
 c=json.loads(original[CONTRACT]);body=original[KERNEL]+b'\n! coherent source and map alteration\n';c['fixed_source_sha256'][KERNEL]=H(body);changed('coherent-kernel-and-hash-forgery',KERNEL,body,c)
 for path in sorted(DISPATCH):
  insertion=json.loads(original[CONTRACT])['shared_inverse_insertions'][path][0].encode();changed('removed-new-dispatch:'+path,path,original[path].replace(insertion,b'',1));changed('changed-prior-dispatch:'+path,path,original[path]+b'\n# changed prior bytes\n')
 path='integration/nomacro-science89/STATUS.json';fields=[(k,True) for k in FALSE_FLAGS]+[(k,False) for k in TRUE_FLAGS]+[('excluded_pair_actual_selections',1),('native_original_HTTP_members',0),('native_full_binary_image_pair_comparisons',0),('native_exact_binary_image_pair_comparisons',0),('native_physical_reader_controls_refused',0),('native_new_leaf_calls',0),('native_old_leaf_calls',0),('native_invalid_input_refusals',0),('native_exact_direct_retry_images',0),('new_soil_skin_heat_periods',1),('native_exact_old_warm_result_preservation_pairs',0),('native_actual_root_leaf_cases',0),('native_independent_soil_cells',0),('leaf_range_C',[-20,50]),('liquid_donor_range_C',[-21,20]),('historical_scientific_equivalence','QUALIFIED')]
 for key,value in fields:
  s=json.loads(original[path]);s[key]=value;changed('status:'+key,path,json.dumps(s).encode())
 a=RetainedArchive(pins()['local89']);r=json.loads(a.read('audit/LOCAL_O0_CONTROLS89_V1.json'));q=copy.deepcopy(r);q['refused']=q['refused'][:-1];reject('missing-reader-negative',lambda:check_controls(q,r['actual_reader']));q=copy.deepcopy(r);q['actual_reader']='0'*40;reject('forged-reader-identity',lambda:check_controls(q,r['actual_reader']))
 req=physical.request(a.read('local-O0/case1-before.bin'));res=physical.result(a.read('local-O0/case1-result.bin'))
 for label,index,value in [('unsigned-root-heat',17,abs(float(physical.rational([res['words'][17]])[0]))),('missing-vapor-heat',19,0.),('false-leaf-temperature',16,30.),('whole-crop-promotion',9,1),('whole-model-promotion',10,1)]:
  w=list(res['words']);w[index]=struct.unpack('<Q',struct.pack('<d',value))[0] if index>=16 else value;bad=physical.result(struct.pack('<'+'Q'*len(w),*w));reject(label,lambda bad=bad:physical.leaf_balance(req,bad))
 assert git('rev-parse','HEAD').decode().strip()==baseline['actual_head'] and not git('status','--porcelain')
 result=dict(status='CURRENT89_COHERENT_SOURCE_PROMOTION_AND_SIGNED_ROOT_PORT_REFUSAL_CONTROLS_PASS',actual_head=baseline['actual_head'],refused=refused,count=len(refused),source_and_raw_bytes_unchanged=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
 if output is not None:output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);run(p.parse_args().output)
