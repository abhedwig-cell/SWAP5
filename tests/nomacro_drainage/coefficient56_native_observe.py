"""Read actual original CDE component outputs and compiled input witnesses."""
from pathlib import Path
import argparse,hashlib,json,math,struct
H=lambda b:hashlib.sha256(b).hexdigest()


def observe(roots):
 rows=[];groups={}
 for root in roots:
  q=json.loads((root/'RESULT.json').read_bytes())
  assert q['status']=='REAL_COMPILED_COEFFICIENT_DERIVATIVE_AND_STATIC_INPUT_WITNESS_COMPONENT_PASS_NOT_FULL_RUNTIME_ADMISSION'
  assert len(q['contexts'])==18 and q['positive_components']==2 and q['genuine_compiled_refusals']==16 and q['model_days']==0 and q['full_native_model_restart_claimed'] is False
  derivative=0;initial=[]
  good=(root/'positive-write/component-native.bin').read_bytes();words=6*1000*5+12*113
  assert len(good)==16*words+236 and good[:8*words]==good[8*words:16*words]
  footer=struct.unpack('<8s20i64s64sddi',good[-236:]);assert footer[0]==b'S5CFX056' and footer[1]==56 and footer[1:11]==footer[11:21]
  values=struct.unpack('<'+str(words)+'d',good[:8*words]);assert all(map(math.isfinite,values))
  for item in q['compiler_and_link_commands']+q['contexts']:
   out=(root/item['stdout']).read_bytes();err=(root/item['stderr']).read_bytes();assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
   if 'expected_refusal' not in item:assert item['returncode']==0;continue
   assert item['actual_outcome_matches']
   if item['expected_refusal'] is not None:
    assert item['returncode']!=0 and item['expected_refusal'].encode() in out+err;continue
   assert item['returncode']==0 and b'COEFFICIENT56_STATIC_INPUT_WITNESS_COMPONENT_PASS' in out
   for line in out.decode('utf8').splitlines():
    v=line.split()
    if not v:continue
    if v[0]=='COEFFICIENT56_ACTUAL_ORIGINAL_CDE_INITIAL_STATE':
     assert int(v[1])==113;stock,cml_sum,cmsy_sum=map(float,v[2:]);assert stock>0 and cmsy_sum>0 and abs(cml_sum-113*.001)<=1e-15
     initial.append(dict(actual_original_stock_mg_cm2=stock,actual_original_concentration_sum_mg_cm3=cml_sum,actual_original_CMSY_sum_mg_cm3=cmsy_sum))
    if v[0]=='COEFFICIENT56_CORRECTED_DERIVATIVE':
     lay,j=int(v[1]),int(v[2]);head,w,c,k,dk,fd=map(float,v[3:]);x=abs(head);index=1+int(100*x) if head>-1 else 101+int(100*math.log10(x))
     assert dk==-values[5*5000+(lay-1)*1000+index-1];derivative+=1
  assert len(initial)==2 and derivative==30 and initial[0]==initial[1]
  key=q['input_inventory']['swap.swp'];group=groups.setdefault(key,{})
  assert q['optimization'] not in group;group[q['optimization']]=good
  rows.append(dict(root=str(root),actual_source=q['actual_source'],optimization=q['optimization'],actual_executable_sha256=q['executable_sha256'],actual_original_provider_sha256=q['original_provider_sha256'],actual_native_input_witness_sha256=H(good),actual_original_CDE_initializations=initial,exact_derivative_observations=derivative,genuine_compiled_refusals=16,positive_component_calls=2))
 assert len(groups)==2 and all(set(v)=={'O0','O2'} and v['O0']==v['O2'] for v in groups.values())
 return dict(status='FOUR_ACTUAL_ORIGINAL_CDE_COMPONENTS120_EXACT_DERIVATIVES64_COMPILED_REFUSALS_AND_INPUT_BITS_PASS',contexts=rows,original_chemical_input_contexts=2,compiler_optimization_contexts=4,positive_component_calls=8,exact_derivative_observations=120,genuine_compiled_refusals=64,actual_TTUTIL_input_bits_exact_across_optimizations=True,chemical_stock_law_scope='Original initializer observed and input constant concentration checked; independent dynamic native Freundlich inventory has a separate owner and failure record.',model_days=0,full_native_model_restart_claimed=False,canonical_admission=False)


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,action='append',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=observe(a.root);a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],flush=True)
