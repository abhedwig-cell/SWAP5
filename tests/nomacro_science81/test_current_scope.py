"""Refuse coherent unqualified source changes and erased historical roles."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import blobs,git,H
from tests.nomacro_science81.current_scope import check,tree,blob_entry,validate,CONTRACT,SHARED

def main():
 check();actual=git('rev-parse','HEAD').decode().strip();now=tree(actual)
 c=json.loads((ROOT/CONTRACT).read_bytes());status='integration/nomacro-science81/STATUS.json'
 paths=set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,status,'tests/nomacro_science80/verify.py','app/soil_energy08/original_temperature.f90'}
 current=blobs(actual,sorted(paths));count=0
 def reject(path,body,coherent=False):
  nonlocal count
  assert current.get(path)!=body
  changed={**current,path:body};entries={**now,path:blob_entry(body)}
  if coherent:
   contract=json.loads(current[CONTRACT]);contract['fixed_source_sha256'][path]=H(body);changed[CONTRACT]=json.dumps(contract).encode();entries[CONTRACT]=blob_entry(changed[CONTRACT])
  try:validate(entries,lambda p:changed[p])
  except (AssertionError,KeyError):count+=1
  else:raise AssertionError(('unqualified source mutation accepted',path))
 selected=SHARED+['src/process/mod_profile_gas_soil_energy62.f90','src/solver/mod_frozen_liquid_hydraulics75.f90','tests/nomacro_science81/coupled_driver81.f90','tests/nomacro_science81/read_coupled81.py','tests/nomacro_science81/native_build81.py','tests/nomacro_science81/SELECT_NATIVE81.json']
 for path in selected:reject(path,current[path]+b'\n! coherent-unqualified-change\n',coherent=True)
 for path in c['shared_inverse_insertions']:reject(path,current[path]+b'\n# changed prior dispatch\n')
 for path in ['tests/nomacro_science80/verify.py','app/soil_energy08/original_temperature.f90']:reject(path,current[path]+b'\n! changed prior qualified bytes\n')
 for key in ['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','actual_original_frozen_material_transport_qualified','general_release_ready']:
  s=json.loads(current[status]);s[key]=True;reject(status,json.dumps(s).encode())
 for key in ['original71_runtime_failure_cause','short76_ice_temporal_difference_still_unresolved']:
  s=json.loads(current[status]);s['prior_failure_and_unresolved_roles'][key]='ERASED';reject(status,json.dumps(s).encode())
 for key,value in [('old_original71_Windows_O2_N4_failure','FIXED'),('previous79_short_unresolved_fields',0),('previous79_long_unresolved_fields',0)]:
  s=json.loads(current[status]);s[key]=value;reject(status,json.dumps(s).encode())
 changed={**current};entries={**now};contract=json.loads(current[CONTRACT]);path=SHARED[0]
 del contract['fixed_source_sha256'][path];contract['fixed_source_sha256']['integration/nomacro-science81/STATUS.json']=H(current[status])
 changed[CONTRACT]=json.dumps(contract).encode();entries[CONTRACT]=blob_entry(changed[CONTRACT]);changed[path]=current[path]+b'\n! unguarded model change\n';entries[path]=blob_entry(changed[path])
 try:validate(entries,lambda p:changed[p])
 except (AssertionError,KeyError):count+=1
 else:raise AssertionError('Coherent source-map path exchange accepted')
 assert count==30;print(json.dumps(dict(source_coherent_unqualified_mutations_refused=count,compiler_executions=0,model_executions=0)))

if __name__=='__main__':main()
