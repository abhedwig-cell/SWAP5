"""One soil/skin solve and a fresh complete finite canopy-water inventory."""
import hashlib,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='bea0a3188afb3197395a4c1ea59acb6819438c25';PATH='src/process/mod_soil_canopy_energy20.f90';H=lambda b:hashlib.sha256(b).hexdigest()
TYPES=''' type,public::soil_canopy24_request_t
  type(soil_canopy20_request_t)::coupled
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  real(real64)::water0=0d0,water1=0d0,temperature0=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::actual_inventory_owned=.false.,initial_temperature_available=.false.
  logical::finite_water_warm_leaf_declared=.false.
 end type
 type,public::soil_canopy24_result_t
  integer::status=E20_INPUT,soil_status=0,leaf_status=0
  logical::produced=.false.,complete_for_declared_soil_skin_finite_water_leaf=.false.
  logical::soil_trial_produced=.false.,leaf_trial_attempted=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(soil_canopy20_result_t)::coupled
  type(finite_canopy24_result_t)::canopy
 end type
 public::trial_soil_canopy20,trial_soil_canopy22,trial_soil_canopy24'''
WRAPPER=''' subroutine trial_soil_canopy24(r,result)
  type(soil_canopy24_request_t),intent(in)::r
  type(soil_canopy24_result_t),intent(out)::result
  type(soil_canopy20_result_t)::part
  type(instantaneous_canopy22_request_t)::wet
  type(instantaneous_canopy22_result_t)::discarded
  type(finite_canopy24_request_t)::finite
  type(finite_canopy24_result_t)::candidate
  result=soil_canopy24_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available.or. &
   .not.r%actual_inventory_owned.or..not.r%initial_temperature_available)return
  result%status=E20_DOMAIN
  if(.not.r%finite_water_warm_leaf_declared.or.r%coupled%dry_massless_domain_declared)return
  wet%interception_in=r%interception_in;wet%interception_vapor=r%interception_vapor;wet%rain_temperature=r%rain_temperature
  finite%interception_in=r%interception_in;finite%interception_vapor=r%interception_vapor;finite%rain_temperature=r%rain_temperature
  finite%water0=r%water0;finite%water1=r%water1;finite%temperature0=r%temperature0
  finite%actual_interception_owned=r%actual_interception_owned;finite%rain_donor_available=r%rain_donor_available
  finite%actual_inventory_owned=r%actual_inventory_owned;finite%initial_temperature_available=r%initial_temperature_available
  finite%finite_water_warm_leaf_declared=r%finite_water_warm_leaf_declared
  call trial_soil_canopy22_core(r%coupled,part,r%finite_water_warm_leaf_declared,.true.,wet,discarded,finite,candidate)
  result%status=part%status;result%soil_status=part%soil_status;result%leaf_status=part%leaf_status
  result%soil_trial_produced=part%soil_trial_produced;result%leaf_trial_attempted=part%leaf_trial_attempted
  if(.not.part%produced)return
  result%coupled=part;result%coupled%complete_for_declared_soil_skin_leaf=.false.
  result%canopy=candidate;result%produced=.true.;result%complete_for_declared_soil_skin_finite_water_leaf=.true.
 end subroutine

'''
def render():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':'+PATH],cwd=ROOT);source=original.decode();text=source;changes=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 replace('  instantaneous_canopy22_request_t,instantaneous_canopy22_result_t,trial_instantaneous_canopy22','  instantaneous_canopy22_request_t,instantaneous_canopy22_result_t,trial_instantaneous_canopy22, &\n  finite_canopy24_request_t,finite_canopy24_result_t,trial_finite_canopy24')
 replace(' public::trial_soil_canopy20,trial_soil_canopy22',TYPES)
 header=' subroutine trial_soil_canopy22_core(r,result,domain_declared,wet_enabled,wet_input,wet_result)';replace(header,WRAPPER+header[:-1]+',finite_input,finite_result)')
 replace('  type(instantaneous_canopy22_result_t),intent(out)::wet_result','  type(instantaneous_canopy22_result_t),intent(out)::wet_result\n  type(finite_canopy24_request_t),intent(in),optional::finite_input\n  type(finite_canopy24_result_t),intent(out),optional::finite_result\n  type(finite_canopy24_request_t)::finite_request')
 anchor='  wet_result=instantaneous_canopy22_result_t()';replace(anchor,anchor+'\n  if(present(finite_input).neqv.present(finite_result))return\n  if(present(finite_result))finite_result=finite_canopy24_result_t()')
 old='''  if(wet_enabled)then
   wet_request=wet_input;wet_request%leaf=leaf_request
   call trial_instantaneous_canopy22(wet_request,wet_result)
   leaf=wet_result%leaf
   if(.not.wet_result%produced)leaf%status=wet_result%status
  else
  call trial_dry_canopy19(leaf_request,leaf)
  endif'''
 replace(old,'''  if(present(finite_input))then
   finite_request=finite_input;finite_request%leaf=leaf_request
   call trial_finite_canopy24(finite_request,finite_result)
   leaf=finite_result%leaf
   if(.not.finite_result%produced)leaf%status=finite_result%status
  else
'''+old+'''
  endif''')
 anchor='  result%status=E20_ENERGY';replace(anchor,'''  if(present(finite_input))then
   combined=combined+cw*(real(finite_input%water1,real128)*real(leaf%leaf_temperature,real128)- &
    real(finite_input%water0,real128)*real(finite_input%temperature0,real128))
  endif
'''+anchor)
 reverse=text
 for q in reversed(changes):
  assert reverse.count(q['new'])==q['count'];reverse=reverse.replace(q['new'],q['old'])
 assert reverse==source
 for name in ('soil_canopy20_request_t','soil_canopy20_result_t','soil_canopy22_request_t','soil_canopy22_result_t'):
  start=source.index(' type,public::'+name);end=source.index(' end type',start)+len(' end type');assert source[start:end] in text
 old_wrappers=source[source.index(' subroutine trial_soil_canopy20'):source.index(header)];assert old_wrappers in text
 assert text.count('call trial_partitioned_soil_skin20(')==1
 return text.encode(),dict(base=BASE,path=PATH,original_sha256=H(original),target_sha256=H(text.encode()),changes=changes,complete_inverse=True,old_public_types_signatures_and_wrappers_literal=True,old_numeric_statements_literal=True,one_shared_soil_skin_leaf_core=True,actual_soil_solve_calls=1,actual_final_soil_root_donor=True,canopy_inventory_rebuilt_from_owned_inputs_not_closing_residual=True,original_Rutter_application_qualified=False,whole_SWAP_energy_qualified=False)
if __name__=='__main__':
 import json
 body,inverse=render();(ROOT/PATH).write_bytes(body);(ROOT/'integration/nomacro-energy24/COUPLED_SOURCE_INVERSE_V1.json').write_text(json.dumps(inverse,indent=2)+'\n')
