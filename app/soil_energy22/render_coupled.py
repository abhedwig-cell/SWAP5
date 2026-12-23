"""One actual soil solve, explicit wet domain and fresh external rain/vapor ledger."""
import hashlib,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';PATH='src/process/mod_soil_canopy_energy20.f90';H=lambda b:hashlib.sha256(b).hexdigest()
TYPES=''' type,public::soil_canopy22_request_t
  type(soil_canopy20_request_t)::coupled
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::instantaneous_warm_massless_leaf_declared=.false.
 end type
 type,public::soil_canopy22_result_t
  integer::status=E20_INPUT,soil_status=0,leaf_status=0
  logical::produced=.false.,complete_for_declared_soil_skin_instantaneous_leaf=.false.
  logical::soil_trial_produced=.false.,leaf_trial_attempted=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(soil_canopy20_result_t)::coupled
  type(instantaneous_canopy22_result_t)::canopy
 end type
 public::trial_soil_canopy20,trial_soil_canopy22'''
WRAPPERS=''' subroutine trial_soil_canopy20(r,result)
  type(soil_canopy20_request_t),intent(in)::r
  type(soil_canopy20_result_t),intent(out)::result
  type(instantaneous_canopy22_request_t)::unused
  type(instantaneous_canopy22_result_t)::discarded
  call trial_soil_canopy22_core(r,result,r%dry_massless_domain_declared,.false.,unused,discarded)
 end subroutine

 subroutine trial_soil_canopy22(r,result)
  type(soil_canopy22_request_t),intent(in)::r
  type(soil_canopy22_result_t),intent(out)::result
  type(soil_canopy20_result_t)::part
  type(instantaneous_canopy22_request_t)::wet
  type(instantaneous_canopy22_result_t)::candidate
  result=soil_canopy22_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available)return
  result%status=E20_DOMAIN
  if(.not.r%instantaneous_warm_massless_leaf_declared.or.r%coupled%dry_massless_domain_declared)return
  wet%interception_in=r%interception_in;wet%interception_vapor=r%interception_vapor;wet%rain_temperature=r%rain_temperature
  wet%actual_interception_owned=r%actual_interception_owned;wet%rain_donor_available=r%rain_donor_available
  wet%instantaneous_warm_massless_leaf_declared=r%instantaneous_warm_massless_leaf_declared
  call trial_soil_canopy22_core(r%coupled,part,r%instantaneous_warm_massless_leaf_declared,.true.,wet,candidate)
  result%status=part%status;result%soil_status=part%soil_status;result%leaf_status=part%leaf_status
  result%soil_trial_produced=part%soil_trial_produced;result%leaf_trial_attempted=part%leaf_trial_attempted
  if(.not.part%produced)return
  result%coupled=part;result%coupled%complete_for_declared_soil_skin_leaf=.false.
  result%canopy=candidate;result%produced=.true.;result%complete_for_declared_soil_skin_instantaneous_leaf=.true.
 end subroutine

 subroutine trial_soil_canopy22_core(r,result,domain_declared,wet_enabled,wet_input,wet_result)'''

def render():
    original=subprocess.check_output(['git','cat-file','blob',BASE+':'+PATH],cwd=ROOT);source=original.decode();text=source;changes=[]
    def replace(old,new,count=1):
        nonlocal text
        assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
    replace(' use mod_dry_canopy_energy19,only:dry_canopy19_request_t,dry_canopy19_result_t,trial_dry_canopy19',
      ' use mod_dry_canopy_energy19,only:dry_canopy19_request_t,dry_canopy19_result_t,trial_dry_canopy19, &\n  instantaneous_canopy22_request_t,instantaneous_canopy22_result_t,trial_instantaneous_canopy22')
    replace(' public::trial_soil_canopy20',TYPES)
    replace('  if(.not.r%dry_massless_domain_declared.or.r%other_canopy_heat_or_storage_active.or.r%skin%bare_massless_domain_declared)return',
      '  if(.not.domain_declared.or.r%other_canopy_heat_or_storage_active.or.r%skin%bare_massless_domain_declared)return')
    replace('  call trial_partitioned_soil_skin20(r%soil,f,r%dry_massless_domain_declared,skin)',
      '  call trial_partitioned_soil_skin20(r%soil,f,domain_declared,skin)')
    replace(' subroutine trial_soil_canopy20(r,result)',WRAPPERS)
    replace('  type(bare_surface15_forcing_t)::f',
      '  logical,intent(in)::domain_declared,wet_enabled\n  type(instantaneous_canopy22_request_t),intent(in)::wet_input\n  type(instantaneous_canopy22_result_t),intent(out)::wet_result\n  type(instantaneous_canopy22_request_t)::wet_request\n  type(bare_surface15_forcing_t)::f')
    replace('  result=soil_canopy20_result_t()',
      '  result=soil_canopy20_result_t()\n  wet_result=instantaneous_canopy22_result_t()')
    old='  call trial_dry_canopy19(leaf_request,leaf)'
    replace(old,'''  if(wet_enabled)then
   wet_request=wet_input;wet_request%leaf=leaf_request
   call trial_instantaneous_canopy22(wet_request,wet_result)
   leaf=wet_result%leaf
   if(.not.wet_result%produced)leaf%status=wet_result%status
  else
'''+old+'''
  endif''')
    anchor='  result%status=E20_ENERGY'
    replace(anchor,'''  if(wet_enabled)then
   combined=combined-real(4.18d0,real128)*real(wet_input%interception_in,real128)*real(wet_input%rain_temperature,real128)+ &
    real(wet_input%interception_vapor,real128)*(real(2501d0,real128)+real(1.819d0,real128)*real(leaf%leaf_temperature,real128))
  endif
'''+anchor)
    inverse=text
    for q in reversed(changes):
        assert inverse.count(q['new'])==q['count'];inverse=inverse.replace(q['new'],q['old'])
    assert inverse==source
    for name in ('soil_canopy20_request_t','soil_canopy20_result_t'):
        start=source.index(' type,public::'+name);end=source.index(' end type',start)+len(' end type');assert source[start:end] in text
    assert text.count('call trial_partitioned_soil_skin20(')==1
    return text.encode(),dict(base=BASE,path=PATH,original_sha256=H(original),target_sha256=H(text.encode()),changes=changes,complete_inverse=True,old_public_types_and_signatures_literal=True,old_dry_numeric_statements_literal=True,actual_soil_solve_calls_in_one_shared_body=1,whole_external_ledger_reconstructed_not_residual_sum=True,root_donor_actual_soil_candidate=True,whole_SWAP_energy_qualified=False)
