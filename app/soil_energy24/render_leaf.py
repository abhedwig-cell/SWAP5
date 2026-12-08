"""One warm canopy core with an explicitly owned finite water inventory."""
import hashlib,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='bea0a3188afb3197395a4c1ea59acb6819438c25';PATH='src/process/mod_dry_canopy_energy19.f90';H=lambda b:hashlib.sha256(b).hexdigest()
TYPES=''' type,public::finite_canopy24_request_t
  type(dry_canopy19_request_t)::leaf
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  real(real64)::water0=0d0,water1=0d0,temperature0=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::actual_inventory_owned=.false.,initial_temperature_available=.false.
  logical::finite_water_warm_leaf_declared=.false.
 end type
 type,public::finite_canopy24_result_t
  integer::status=E19_INPUT
  logical::produced=.false.,complete_for_declared_finite_water_leaf=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(dry_canopy19_result_t)::leaf
  real(real64)::interception_mass_residual=0d0,intercepted_rain_energy=0d0,intercepted_vapor_energy=0d0
  real(real64)::storage_initial=0d0,storage_final=0d0,storage_change=0d0
 end type
 public::trial_dry_canopy19,trial_instantaneous_canopy22,trial_finite_canopy24'''
WRAPPER=''' pure subroutine trial_finite_canopy24(r,result)
  type(finite_canopy24_request_t),intent(in)::r
  type(finite_canopy24_result_t),intent(out)::result
  type(dry_canopy19_result_t)::leaf
  real(real128)::storage0,storage1
  result=finite_canopy24_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available.or. &
   .not.r%actual_inventory_owned.or..not.r%initial_temperature_available)return
  result%status=E19_DOMAIN
  if(.not.r%finite_water_warm_leaf_declared.or.r%leaf%dry_massless_warm_leaf_declared)return
  call trial_canopy22_core(r%leaf,leaf,r%finite_water_warm_leaf_declared,.true., &
   r%interception_in,r%interception_vapor,r%rain_temperature,r)
  result%status=leaf%status
  if(.not.leaf%produced)return
  result%leaf=leaf;result%leaf%complete_for_declared_leaf=.false.
  result%interception_mass_residual=real(real(r%interception_in,real128)-real(r%interception_vapor,real128)- &
   (real(r%water1,real128)-real(r%water0,real128)),real64)
  result%intercepted_rain_energy=real(real(4.18d0,real128)*real(r%interception_in,real128)*real(r%rain_temperature,real128),real64)
  result%intercepted_vapor_energy=real(real(r%interception_vapor,real128)*(real(2501d0,real128)+ &
   real(1.819d0,real128)*real(leaf%leaf_temperature,real128)),real64)
  storage0=real(4.18d0,real128)*real(r%water0,real128)*real(r%temperature0,real128)
  storage1=real(4.18d0,real128)*real(r%water1,real128)*real(leaf%leaf_temperature,real128)
  result%storage_initial=real(storage0,real64);result%storage_final=real(storage1,real64)
  result%storage_change=real(storage1-storage0,real64)
  result%produced=.true.;result%complete_for_declared_finite_water_leaf=.true.
 end subroutine

'''
def render():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':'+PATH],cwd=ROOT);source=original.decode();text=source;changes=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 replace(' public::trial_dry_canopy19,trial_instantaneous_canopy22',TYPES)
 header=' pure subroutine trial_canopy22_core(r,result,domain_declared,wet_enabled,interception_in,interception_vapor,rain_temperature)'
 replace(header,WRAPPER+header[:-1]+',finite)')
 replace('  real(real64),intent(in)::interception_in,interception_vapor,rain_temperature','  real(real64),intent(in)::interception_in,interception_vapor,rain_temperature\n  type(finite_canopy24_request_t),intent(in),optional::finite\n  real(real128)::initial_storage,storage_change')
 replace('  result=dry_canopy19_result_t()','  result=dry_canopy19_result_t()\n  initial_storage=0;storage_change=0')
 anchor='  if(any(.not.ieee_is_finite(r%temperature_range)))return'
 replace(anchor,'''  if(present(finite))then
   if(.not.wet_enabled)return
   if(any(.not.ieee_is_finite([finite%water0,finite%water1,finite%temperature0])))return
   if(finite%water0<0d0.or.finite%water1<0d0)return
  endif
'''+anchor)
 anchor='   interception_scale=real(interception_in,real128)+real(interception_vapor,real128)'
 replace(anchor,anchor+'''
   if(present(finite))then
    interception_mass=interception_mass-(real(finite%water1,real128)-real(finite%water0,real128))
    interception_scale=interception_scale+real(finite%water0,real128)+real(finite%water1,real128)
   endif''')
 anchor='  if(any(r%donor_temperature<r%temperature_range(1)).or.any(r%donor_temperature>r%temperature_range(2)))return'
 replace(anchor,anchor+'''
  if(present(finite))then
   if(finite%temperature0<r%temperature_range(1).or.finite%temperature0>r%temperature_range(2))return
  endif''')
 anchor='  if(wet_enabled)denominator=denominator+real(1.819d0,real128)*real(interception_vapor,real128)'
 replace(anchor,anchor+'''
  if(present(finite))then
   denominator=denominator+real(4.18d0,real128)*real(finite%water1,real128)
   initial_storage=real(4.18d0,real128)*real(finite%water0,real128)*real(finite%temperature0,real128)
  endif''')
 anchor='  ! Publish binary64 temperature only after checking its actual rounded ledger.'
 replace(anchor,'''  ! Prior inventory contributes through the same linear scalar denominator.
  if(present(finite))temperature=temperature+initial_storage/denominator
'''+anchor)
 anchor='  if(wet_enabled)residual=residual+rain'
 replace(anchor,anchor+'''
  if(present(finite))then
   storage_change=real(4.18d0,real128)*real(finite%water1,real128)*temperature-initial_storage
   residual=residual-storage_change
  endif''')
 reverse=text
 for q in reversed(changes):
  assert reverse.count(q['new'])==q['count'];reverse=reverse.replace(q['new'],q['old'])
 assert reverse==source
 for name in ('dry_canopy19_request_t','dry_canopy19_result_t','instantaneous_canopy22_request_t','instantaneous_canopy22_result_t'):
  start=source.index(' type,public::'+name);end=source.index(' end type',start)+len(' end type');assert source[start:end] in text
 old_wrappers=source[source.index(' pure subroutine trial_dry_canopy19'):source.index(header)];assert old_wrappers in text
 return text.encode(),dict(base=BASE,path=PATH,original_sha256=H(original),target_sha256=H(text.encode()),changes=changes,complete_inverse=True,old_public_types_signatures_and_wrappers_literal=True,old_numeric_statements_literal=True,one_shared_leaf_core=True,finite_water_inventory_explicit=True,original_Rutter_application_qualified=False,whole_crop_energy_qualified=False)
if __name__=='__main__':
 import json
 body,inverse=render();(ROOT/PATH).write_bytes(body);directory=ROOT/'integration/nomacro-energy24';directory.mkdir(exist_ok=True);(directory/'LEAF_SOURCE_INVERSE_V1.json').write_text(json.dumps(inverse,indent=2)+'\n')
