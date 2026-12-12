"""Source-coherent current74 refusals, no compiler or model executions."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import blobs,git
from tests.nomacro_science74.current_scope import check,tree,blob_entry,validate,CONTRACT
def main():
 check();actual=git('rev-parse','HEAD').decode().strip();now=tree(actual)
 c=json.loads((ROOT/CONTRACT).read_bytes());status='integration/nomacro-science74/STATUS.json'
 paths=set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,status,'tests/nomacro_science73/verify.py','app/soil_energy08/original_temperature.f90'}
 current=blobs(actual,sorted(paths));count=0
 def reject(path,body):
  nonlocal count
  assert current.get(path)!=body
  changed={**current,path:body};entries={**now,path:blob_entry(body)}
  try:validate(entries,lambda p:changed[p])
  except (AssertionError,KeyError):count+=1
  else:raise AssertionError(('unqualified source mutation accepted',path))
 joint='src/process/mod_joint_water_energy66.f90';surface='src/process/mod_surface_gas_energy63.f90'
 reject(joint,current[joint].replace(b'if(any(words(5:4+m)/=c%material_image))return',b'if(.false.)return',1))
 reject(joint,current[joint].replace(b'packet%theta_start,packet%theta_end,actual_dt,transport73',b'packet%theta_start,packet%theta_start,actual_dt,transport73',1))
 reject(surface,current[surface].replace(b'if(present(interior73))sf%conductance=real(real(interior73,real128)*dt,real64)',b'if(present(interior73))sf%conductance=0d0',1))
 reject(surface,current[surface].replace(b'type,public::surface_gas63_parameters_t\n',b'type,public::surface_gas63_parameters_t\n  real(real64)::unqualified_field=0\n',1))
 for path in ['app/soil_energy08/original_temperature.f90','tests/nomacro_science73/verify.py','tests/nomacro_science74/multistep_material_driver74.f90']:reject(path,current[path]+b'\n! UNQUALIFIED_SOURCE_DELTA\n')
 path='.github/workflows/fci-canonical.yml';reject(path,current[path].replace(b'tests/nomacro_science74/verify.py',b'tests/nomacro_science73/verify.py',1))
 for key,value in [('whole_SWAP_energy_qualified',True),('excluded_pair_actual_selections',1),('native_whole_cross_opt_bitwise_qualified',True),('runtime_robustness_qualified',True),('original71_failed_Windows_O2_job_still_failure',False)]:
  s=json.loads(current[status]);s[key]=value;reject(status,json.dumps(s).encode())
 reject('src/process/unqualified74.f90',b'! Unqualified production addition\n')
 assert count==14 and actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 print('CURRENT74_FOURTEEN_SOURCE_COHERENT_UNQUALIFIED_MUTATIONS_REFUSED_ZERO_COMPILER_MODEL')
if __name__=='__main__':main()
