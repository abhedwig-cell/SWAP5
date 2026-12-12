"""Source-coherent current75 unqualified mutations; zero model/compiler calls."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import blobs,git,H
from tests.nomacro_science75.current_scope import check,tree,blob_entry,validate,CONTRACT
def main():
 check();actual=git('rev-parse','HEAD').decode().strip();now=tree(actual)
 c=json.loads((ROOT/CONTRACT).read_bytes());status='integration/nomacro-science75/STATUS.json'
 paths=set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,status,'tests/nomacro_science74/verify.py','app/soil_energy08/original_temperature.f90','tests/nomacro_science75/OBSERVER_ADDITIVE_DERIVATION_V1.json'}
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
 provider='src/solver/mod_frozen_liquid_hydraulics75.f90';cold='src/process/mod_frozen_water_energy75.f90';observer='src/adapter/mod_reference_water_energy_observer66.f90'
 reject(provider,current[provider].replace(b'if(iand(demand_mask,CONSTITUTIVE_DEMAND_CONDUCTIVITY)/=0)then',b'if(.true.)then',1))
 reject(cold,current[cold].replace(b'dt,s%ice,c%omega,k)',b'dt,0*s%ice,c%omega,k)',1))
 reject(cold,current[cold].replace(b'call derive_heads75(c,out%candidate%thermal,out%candidate%head',b'call derive_heads75(c,s%thermal,out%candidate%head',1))
 reject(cold,current[cold].replace(b'if(any(words(5:4+m)/=c%material_image))return',b'if(.false.)return',1))
 reject(cold,current[cold].replace(b'if(any(actual/=before))return',b'if(.false.)return',1))
 reject(observer,current[observer].replace(b'type is(b110_default_mvg_provider_t)',b'class is(b110_default_mvg_provider_t)',1))
 for path in ['src/process/mod_profile_gas_soil_energy62.f90','app/soil_energy08/original_temperature.f90','tests/nomacro_science74/verify.py']:reject(path,current[path]+b'\n! UNQUALIFIED_SOURCE_DELTA\n')
 reject('src/process/unqualified75.f90',b'! Unqualified production addition\n')
 path='.github/workflows/fci-canonical.yml';reject(path,current[path].replace(b'tests/nomacro_science75/verify.py',b'tests/nomacro_science74/verify.py',1))
 for key,value in [('whole_SWAP_energy_qualified',True),('universal_private_rollback_qualified',True),('excluded_pair_actual_selections',1),('SWTILL1_with_SWBOTB9_excluded',False),('native_whole_cross_opt_bitwise_qualified',True),('original71_failed_Windows_O2_job_still_failure',False),('temporal_convergence_qualified',True),('production_default_heat_repair_selected',True)]:
  s=json.loads(current[status]);s[key]=value;reject(status,json.dumps(s).encode())
 reject(cold,current[cold]+b'\n! COHERENT_UNQUALIFIED_PHYSICAL_AND_HASH_CHANGE\n',coherent=True)
 assert count==20 and actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 print('CURRENT75_TWENTY_SOURCE_COHERENT_UNQUALIFIED_MUTATIONS_REFUSED_ZERO_COMPILER_MODEL')
if __name__=='__main__':main()
