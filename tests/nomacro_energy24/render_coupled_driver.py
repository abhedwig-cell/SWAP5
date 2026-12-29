"""Extend retained neutral capture/fixture code, not production physics."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tests.nomacro_energy22.render_coupled_driver import render as old_render
H=lambda b:hashlib.sha256(b).hexdigest()
def render():
 original,parent=old_render();source=original.decode();text=source;changes=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 for old,new in [('soil_canopy22','soil_canopy24'),('complete_for_declared_soil_skin_instantaneous_leaf','complete_for_declared_soil_skin_finite_water_leaf'),('complete_for_declared_instantaneous_leaf','complete_for_declared_finite_water_leaf'),('instantaneous_warm_massless_leaf_declared','finite_water_warm_leaf_declared')]:replace(old,new,text.count(old))
 replace(' do k=1,33',' do k=1,45');replace('k<=9','k<=15');replace('call fixture22(1);good=r','call fixture24(1);good=r');replace('call fixture22(k);before=','call fixture24(k);before=')
 replace('if(k==14.or.k==15.or.k==21.or.k>=26)then','if(k==20.or.k==21.or.k==27.or.(k>=32.and.k<=39).or.k>=42)then')
 replace("'COUPLED22'","'COUPLED24'")
 anchor=' type(soil_canopy24_result_t)::result,direct,retry,empty';replace(anchor,anchor+'\n type(soil_canopy22_request_t)::old_request\n type(soil_canopy22_result_t)::old_result')
 anchor="  write(*,*)'COUPLED24',k,result%status,result%produced,result%soil_trial_produced,result%leaf_trial_attempted,result%soil_status,result%leaf_status"
 replace(anchor,'''  if(k==13)then
   old_request%coupled=r%coupled;old_request%interception_in=r%interception_in
   old_request%interception_vapor=r%interception_vapor;old_request%rain_temperature=r%rain_temperature
   old_request%actual_interception_owned=.true.;old_request%rain_donor_available=.true.
   old_request%instantaneous_warm_massless_leaf_declared=.true.
   call trial_soil_canopy22(old_request,old_result)
   if(.not.old_result%produced)error stop 'OLD_ZERO_STORAGE_WET_REFUSED'
   if(any(capture_result(old_result%coupled)/=capture_result(result%coupled)))error stop 'ZERO_STORAGE_COUPLED_NOT_EXACT'
  endif
'''+anchor)
 anchor='    result%canopy%interception_mass_residual,result%canopy%intercepted_rain_energy,result%canopy%intercepted_vapor_energy';replace(anchor,anchor+', &\n    r%water0,r%water1,r%temperature0,result%canopy%storage_initial,result%canopy%storage_final,result%canopy%storage_change')
 fixture=''' subroutine fixture24(k)
  integer,intent(in)::k
  integer::original_case
  original_case=1
  if(k<=9)original_case=k
  if(k>=16.and.k<=39)original_case=k-6
  call fixture22(original_case)
  r%water0=.002d0;r%water1=.002d0;r%temperature0=18d0
  r%actual_inventory_owned=.true.;r%initial_temperature_available=.true.
  select case(k)
  case(10);r%interception_in=.0002d0;r%interception_vapor=.0001d0;r%water1=r%water0+r%interception_in-r%interception_vapor
  case(11);r%temperature0=30d0
  case(12);r%interception_in=.00005d0;r%interception_vapor=.00015d0;r%water1=r%water0+r%interception_in-r%interception_vapor
  case(13);r%water0=0;r%water1=0
  case(14);r%water0=1d0;r%water1=1d0
  case(15);r%water0=1d-12;r%interception_in=1d-12;r%interception_vapor=.5d-12; &
   r%water1=r%water0+r%interception_in-r%interception_vapor
  case(40);r%actual_inventory_owned=.false.
  case(41);r%initial_temperature_available=.false.
  case(42);r%temperature0=-1d0
  case(43);r%water0=-.002d0
  case(44);r%water1=r%water1+.01d0
  case(45);r%temperature0=ieee_value(0d0,ieee_quiet_nan)
  endselect
 end subroutine
'''
 replace(' subroutine fixture22(k)',fixture+' subroutine fixture22(k)')
 replace('bits([q%interception_in,q%interception_vapor,q%rain_temperature])','bits([q%interception_in,q%interception_vapor,q%rain_temperature,q%water0,q%water1,q%temperature0])')
 replace('merge(1,0,q%finite_water_warm_leaf_declared)],int64)','merge(1,0,q%finite_water_warm_leaf_declared),merge(1,0,q%actual_inventory_owned),merge(1,0,q%initial_temperature_available)],int64)')
 replace('q%canopy%intercepted_vapor_energy])]','q%canopy%intercepted_vapor_energy,q%canopy%storage_initial,q%canopy%storage_final,q%canopy%storage_change])]')
 reverse=text
 for q in reversed(changes):reverse=reverse.replace(q['new'],q['old'])
 assert reverse==source
 return text.encode(),dict(original_neutral_driver_sha256=H(original),parent_checked_fixture=parent,generated_sha256=H(text.encode()),complete_inverse=True,changes=changes)
if __name__=='__main__':
 body,record=render();print(json.dumps(dict(bytes=len(body),sha256=H(body),complete_inverse=record['complete_inverse'])))
