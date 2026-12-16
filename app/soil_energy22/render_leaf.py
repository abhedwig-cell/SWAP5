"""One warm massless leaf core; exact old dry public types and zero-I body."""
import hashlib,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';PATH='src/process/mod_dry_canopy_energy19.f90';H=lambda b:hashlib.sha256(b).hexdigest()

TYPES=''' type,public::instantaneous_canopy22_request_t
  type(dry_canopy19_request_t)::leaf
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::instantaneous_warm_massless_leaf_declared=.false.
 end type
 type,public::instantaneous_canopy22_result_t
  integer::status=E19_INPUT
  logical::produced=.false.,complete_for_declared_instantaneous_leaf=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(dry_canopy19_result_t)::leaf
  real(real64)::interception_mass_residual=0d0,intercepted_rain_energy=0d0,intercepted_vapor_energy=0d0
 end type
 public::trial_dry_canopy19,trial_instantaneous_canopy22'''
WRAPPERS=''' pure subroutine trial_dry_canopy19(r,result)
  type(dry_canopy19_request_t),intent(in)::r
  type(dry_canopy19_result_t),intent(out)::result
  call trial_canopy22_core(r,result,r%dry_massless_warm_leaf_declared,.false.,0d0,0d0,0d0)
 end subroutine

 pure subroutine trial_instantaneous_canopy22(r,result)
  type(instantaneous_canopy22_request_t),intent(in)::r
  type(instantaneous_canopy22_result_t),intent(out)::result
  type(dry_canopy19_result_t)::leaf
  result=instantaneous_canopy22_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available)return
  result%status=E19_DOMAIN
  if(.not.r%instantaneous_warm_massless_leaf_declared.or.r%leaf%dry_massless_warm_leaf_declared)return
  call trial_canopy22_core(r%leaf,leaf,r%instantaneous_warm_massless_leaf_declared,.true., &
   r%interception_in,r%interception_vapor,r%rain_temperature)
  result%status=leaf%status
  if(.not.leaf%produced)return
  result%leaf=leaf;result%leaf%complete_for_declared_leaf=.false.
  result%interception_mass_residual=real(real(r%interception_in,real128)-real(r%interception_vapor,real128),real64)
  result%intercepted_rain_energy=real(real(4.18d0,real128)*real(r%interception_in,real128)*real(r%rain_temperature,real128),real64)
  result%intercepted_vapor_energy=real(real(r%interception_vapor,real128)*(real(2501d0,real128)+ &
   real(1.819d0,real128)*real(leaf%leaf_temperature,real128)),real64)
  result%produced=.true.;result%complete_for_declared_instantaneous_leaf=.true.
 end subroutine

 pure subroutine trial_canopy22_core(r,result,domain_declared,wet_enabled,interception_in,interception_vapor,rain_temperature)'''

def render():
    original=subprocess.check_output(['git','cat-file','blob',BASE+':'+PATH],cwd=ROOT);source=original.decode();text=source;changes=[]
    def replace(old,new,count=1):
        nonlocal text
        assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
    replace(' public::trial_dry_canopy19',TYPES)
    replace(' pure subroutine trial_dry_canopy19(r,result)',WRAPPERS)
    replace('  real(real128)::root,mass,scale,temperature,denominator,air,vapor,residual',
      '  logical,intent(in)::domain_declared,wet_enabled\n  real(real64),intent(in)::interception_in,interception_vapor,rain_temperature\n  real(real128)::root,mass,scale,temperature,denominator,air,vapor,residual,rain,interception_mass,interception_scale')
    replace('  if(.not.r%dry_massless_warm_leaf_declared.or.r%other_heat_or_storage_active)return',
      '  if(.not.domain_declared.or.r%other_heat_or_storage_active)return')
    anchor='  if(r%air_contact<0d0.or.r%transpiration<0d0)return'
    replace(anchor,anchor+'''\n  if(wet_enabled)then
   if(any(.not.ieee_is_finite([interception_in,interception_vapor,rain_temperature])))return
   if(interception_in<0d0.or.interception_vapor<0d0)return
  endif''')
    anchor='  if(abs(mass)>min(1.0e-10_real128,128*real(epsilon(1d0),real128)*max(real(tiny(1d0),real128),scale)))return'
    replace(anchor,anchor+'''\n  if(wet_enabled)then
   interception_mass=real(interception_in,real128)-real(interception_vapor,real128)
   interception_scale=real(interception_in,real128)+real(interception_vapor,real128)
   if(abs(interception_mass)>min(1.0e-10_real128,128*real(epsilon(1d0),real128)* &
     max(real(tiny(1d0),real128),interception_scale)))return
  endif''')
    anchor='  if(any(r%donor_temperature<r%temperature_range(1)).or.any(r%donor_temperature>r%temperature_range(2)))return'
    replace(anchor,anchor+'''\n  if(wet_enabled.and.interception_in>0d0)then
   if(rain_temperature<r%temperature_range(1).or.rain_temperature>r%temperature_range(2))return
  endif''')
    anchor='  denominator=real(r%air_contact,real128)+real(1.819d0,real128)*real(r%transpiration,real128)'
    replace(anchor,anchor+'\n  if(wet_enabled)denominator=denominator+real(1.819d0,real128)*real(interception_vapor,real128)')
    old='''  temperature=(real(r%radiation,real128)+real(r%air_contact,real128)*real(r%air_temperature,real128)+root- &
    real(2501d0,real128)*real(r%transpiration,real128))/denominator'''
    replace(old,'''  if(wet_enabled)then
   rain=real(4.18d0,real128)*real(interception_in,real128)*real(rain_temperature,real128)
   temperature=(real(r%radiation,real128)+real(r%air_contact,real128)*real(r%air_temperature,real128)+root+rain- &
    real(2501d0,real128)*real(r%transpiration,real128)-real(2501d0,real128)*real(interception_vapor,real128))/denominator
  else
'''+old+'''
  endif''')
    anchor='  vapor=real(r%transpiration,real128)*(real(2501d0,real128)+real(1.819d0,real128)*temperature)'
    replace(anchor,anchor+'''\n  if(wet_enabled)vapor=vapor+real(interception_vapor,real128)*(real(2501d0,real128)+real(1.819d0,real128)*temperature)''')
    anchor='  residual=real(r%radiation,real128)+air+root-vapor'
    replace(anchor,anchor+'\n  if(wet_enabled)residual=residual+rain')
    inverse=text
    for q in reversed(changes):
        assert inverse.count(q['new'])==q['count'];inverse=inverse.replace(q['new'],q['old'])
    assert inverse==source
    for name in ('dry_canopy19_request_t','dry_canopy19_result_t'):
        begin=source.index(' type,public::'+name);end=source.index(' end type',begin)+len(' end type');assert source[begin:end] in text
    return text.encode(),dict(base=BASE,path=PATH,original_sha256=H(original),target_sha256=H(text.encode()),changes=changes,complete_inverse=True,old_public_types_and_signatures_literal=True,old_zero_interception_numeric_statements_literal=True,one_shared_leaf_core=True,whole_crop_energy_qualified=False)
