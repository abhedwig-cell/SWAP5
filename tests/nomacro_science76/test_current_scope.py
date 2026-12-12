"""Source-coherent unqualified mutations; no compiler/model execution."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import blobs,git,H
from tests.nomacro_science76.current_scope import check,tree,blob_entry,validate,CONTRACT
def main():
 check();actual=git('rev-parse','HEAD').decode().strip();now=tree(actual)
 c=json.loads((ROOT/CONTRACT).read_bytes());status='integration/nomacro-science76/STATUS.json'
 paths=set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,status,'tests/nomacro_science75/verify.py','app/soil_energy08/original_temperature.f90'}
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
 for path in ['src/process/mod_frozen_water_energy75.f90','src/solver/mod_frozen_liquid_hydraulics75.f90','src/adapter/mod_reference_water_energy_observer66.f90','tests/nomacro_science76/temporal_driver76.f90','tests/nomacro_science76/long_temporal_driver76.f90','tests/nomacro_science76/read76.py','tests/nomacro_science76/READ_CRITERIA_V1.json']:
  reject(path,current[path]+b'\n! coherent-unqualified-change\n',coherent=True)
 for path in c['shared_inverse_insertions']:reject(path,current[path]+b'\n# changed prior dispatch\n')
 for path in ['tests/nomacro_science75/verify.py','app/soil_energy08/original_temperature.f90']:reject(path,current[path]+b'\n! changed prior qualified bytes\n')
 for key in ['whole_SWAP_energy_qualified','absolute_continuum_accuracy_certified','runtime_robustness_qualified','production_B1_heat_defect_established','actual_surface_atmosphere_cold_coupling_qualified','actual_original_frozen_material_transport_qualified']:
  s=json.loads(current[status]);s[key]=True;reject(status,json.dumps(s).encode())
 s=json.loads(current[status]);s['short_ice_temporal_difference_still_unresolved']=False;reject(status,json.dumps(s).encode())
 assert count==20;print(json.dumps(dict(source_coherent_unqualified_mutations_refused=count,compiler_executions=0,model_executions=0)))
if __name__=='__main__':main()
