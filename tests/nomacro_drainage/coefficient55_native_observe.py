"""Independent exact affine derivative and original native input bit observations."""
from pathlib import Path
import argparse,hashlib,json,math,struct
H=lambda raw:hashlib.sha256(raw).hexdigest()

def observe(roots):
 verified=[];native=[]
 for root in roots:
  q=json.loads((root/'RESULT.json').read_bytes())
  assert q['status']=='REAL_COMPILED_COEFFICIENT_DERIVATIVE_AND_STATIC_INPUT_WITNESS_COMPONENT_PASS_NOT_FULL_RUNTIME_ADMISSION'
  assert len(q['contexts'])==18 and q['positive_components']==2 and q['genuine_compiled_refusals']==16 and q['model_days']==0 and q['full_native_model_restart_claimed'] is False
  for item in q['compiler_and_link_commands']+q['contexts']:
   out=(root/item['stdout']).read_bytes();err=(root/item['stderr']).read_bytes()
   assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
   if 'expected_refusal' in item:
    assert item['actual_outcome_matches']
    if item['expected_refusal'] is None:assert item['returncode']==0 and b'COEFFICIENT55_STATIC_INPUT_WITNESS_COMPONENT_PASS' in out
    else:assert item['returncode']!=0 and item['expected_refusal'].encode() in out+err
   else:assert item['returncode']==0
  good=(root/'positive-write/component-native.bin').read_bytes();words=6*1000*5+12*113
  assert len(good)==16*words+236 and good[:8*words]==good[8*words:16*words]
  bits=struct.unpack('<'+str(words)+'d',good[:8*words]);assert all(map(math.isfinite,bits))
  counts=0;maximum_fd_error=0.
  for role in ['positive-write','positive-own-read']:
   item=next(v for v in q['contexts'] if v['role']==role)
   for row in (root/item['stdout']).read_text().splitlines():
    values=row.split()
    if not values or values[0]!='COEFFICIENT55_CORRECTED_DERIVATIVE':continue
    lay,j=int(values[1]),int(values[2]);head,w,c,k,dk,fd=map(float,values[3:]);x=abs(head)
    index=1+int(100*x) if head>-1 else 101+int(100*math.log10(x))
    actual_slope=bits[5*5000+(lay-1)*1000+index-1]
    assert dk==-actual_slope,(lay,j,dk,actual_slope)
    maximum_fd_error=max(maximum_fd_error,abs(dk-fd));counts+=1
  assert counts==30
  verified.append(dict(actual_source=q['actual_source'],optimization=q['optimization'],executable_sha256=q['executable_sha256'],original_provider_sha256=q['original_provider_sha256'],native_provider_sha256=q['native_provider_sha256'],exact_affine_derivative_observations=counts,FD_secondary_diagnostic_maximum_error=maximum_fd_error,genuine_compiled_refusals=16,positive_component_calls=2,native_input_bits_sha256=H(good),native_input_bytes=len(good),model_days=0))
  native.append(good)
 assert native[0]==native[1]
 return dict(status='BOTH_REAL_COMPILED_OPTIMIZATIONS_EXACT_DERIVATIVE_ACTUAL_TTUTIL_INPUT_BITS_AND32_GENUINE_REFUSALS_PASS',contexts=verified,exact_derivative_observations=60,genuine_compiled_refusals=32,positive_component_calls=4,actual_original_TTUTIL_bits_preserved=True,tolerance_or_parser_normalization=False,model_days=0,full_native_model_restart_claimed=False,canonical_admission=False)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,action='append',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=observe(a.root);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],flush=True)
