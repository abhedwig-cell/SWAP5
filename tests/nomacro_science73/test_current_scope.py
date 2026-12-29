"""Source-coherent negative controls for this new owner, zero compiler/model."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import blobs,git
from tests.nomacro_science73.current_scope import check,tree,blob_entry,validate
def main():
 check();actual=git('rev-parse','HEAD').decode().strip();now=tree(actual)
 contract=json.loads((ROOT/'tests/nomacro_science73/CURRENT_SOURCE_CONTRACT_V1.json').read_bytes())
 paths=set(contract['fixed_source_sha256'])|set(contract['shared_inverse_insertions'])|{'integration/nomacro-science73/STATUS.json','tests/nomacro_science72/verify.py'}
 current=blobs(actual,sorted(paths));count=0
 def reject(path,body):
  nonlocal count
  changed={**current,path:body};entries={**now,path:blob_entry(body)}
  try:validate(entries,lambda p:changed[p])
  except (AssertionError,KeyError):count+=1
  else:raise AssertionError(('unqualified source mutation accepted',path))
 joint='src/process/mod_joint_water_energy66.f90';surface='src/process/mod_surface_gas_energy63.f90'
 reject(joint,current[joint].replace(b'if(any(words(5:4+m)/=c%material_image))return',b'if(.false.)return',1))
 reject(joint,current[joint].replace(b'packet%theta_start,packet%theta_end,actual_dt,transport73',b'packet%theta_start,packet%theta_start,actual_dt,transport73',1))
 reject(surface,current[surface].replace(b'if(present(interior73))sf%conductance=real(real(interior73,real128)*dt,real64)',b'if(present(interior73))sf%conductance=0d0',1))
 reject(surface,current[surface].replace(b'type,public::surface_gas63_parameters_t\n',b'type,public::surface_gas63_parameters_t\n  real(real64)::unqualified_field=0\n',1))
 path='app/soil_energy08/original_temperature.f90';reject(path,current[path]+b'! UNQUALIFIED_DEFAULT_HEAT_DELTA\n')
 path='tests/nomacro_science72/verify.py';reject(path,current[path]+b'\n# UNQUALIFIED_CLOSED_OWNER_DELTA\n')
 path='.github/workflows/fci-canonical.yml';reject(path,current[path].replace(b'tests/nomacro_science73/verify.py',b'tests/nomacro_science72/verify.py',1))
 path='integration/nomacro-science73/STATUS.json'
 s=json.loads(current[path]);s['whole_SWAP_energy_qualified']=True;reject(path,json.dumps(s).encode())
 s=json.loads(current[path]);s['excluded_pair_actual_selections']=1;reject(path,json.dumps(s).encode())
 assert count==9 and actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 print('CURRENT73_NINE_SOURCE_COHERENT_UNQUALIFIED_MUTATIONS_REFUSED_ZERO_COMPILER_MODEL')
if __name__=='__main__':main()
