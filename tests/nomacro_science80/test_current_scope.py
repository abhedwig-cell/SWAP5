"""Source-coherent unqualified mutations; immutable source map cannot lose paths."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import blobs,git,H
from tests.nomacro_science80.current_scope import check,tree,blob_entry,validate,CONTRACT
def main():
 check();actual=git('rev-parse','HEAD').decode().strip();now=tree(actual)
 c=json.loads((ROOT/CONTRACT).read_bytes());status='integration/nomacro-science80/STATUS.json'
 paths=set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,status,'tests/nomacro_science77/verify.py','app/soil_energy08/original_temperature.f90'}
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
 for path in ['src/process/mod_frozen_ice_surface_energy80.f90','src/process/mod_surface_gas_energy63.f90','src/process/mod_profile_gas_soil_energy62.f90','src/adapter/mod_reference_water_energy_observer66.f90','tests/nomacro_science80/ice_surface_driver80.f90','tests/nomacro_science80/read80.py','tests/nomacro_science80/SELECT_NATIVE80.json']:
  reject(path,current[path]+b'\n! coherent-unqualified-change\n',coherent=True)
 for path in c['shared_inverse_insertions']:reject(path,current[path]+b'\n# changed prior dispatch\n')
 for path in ['tests/nomacro_science77/verify.py','app/soil_energy08/original_temperature.f90']:reject(path,current[path]+b'\n! changed prior qualified bytes\n')
 for key in ['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','actual_dynamic_surface_mass_cold_coupling_qualified','actual_original_frozen_material_transport_qualified']:
  s=json.loads(current[status]);s[key]=True;reject(status,json.dumps(s).encode())
 s=json.loads(current[status]);s['short76_ice_temporal_difference_still_unresolved']=False;reject(status,json.dumps(s).encode())
 for key,value in [('original71_runtime_failure_cause','FIXED'),('previous79_short_unresolved_fields',0),('previous79_long_unresolved_fields',0)]:
  s=json.loads(current[status]);s[key]=value;reject(status,json.dumps(s).encode())
 # Coherently swap a newly added physical path out of the source map without
 # changing its count: no admitted map may silently stop guarding that unit.
 changed={**current};entries={**now};contract=json.loads(current[CONTRACT]);path='src/process/mod_frozen_ice_surface_energy80.f90'
 del contract['fixed_source_sha256'][path];contract['fixed_source_sha256']['integration/nomacro-science80/PURE_ICE_SURFACE_ENERGY_CONTRACT_V1.json']=H(git('show',actual+':integration/nomacro-science80/PURE_ICE_SURFACE_ENERGY_CONTRACT_V1.json'))
 changed[CONTRACT]=json.dumps(contract).encode();entries[CONTRACT]=blob_entry(changed[CONTRACT]);changed[path]=current[path]+b'\n! unguarded model change\n';entries[path]=blob_entry(changed[path])
 try:validate(entries,lambda p:changed[p])
 except (AssertionError,KeyError):count+=1
 else:raise AssertionError('Coherent source-map path exchange accepted')
 assert count==24;print(json.dumps(dict(source_coherent_unqualified_mutations_refused=count,compiler_executions=0,model_executions=0)))
if __name__=='__main__':main()
