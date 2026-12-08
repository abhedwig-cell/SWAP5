"""Reuse literal E20 manufactured fixtures/captures, observe new typed wet entry."""
import hashlib,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';H=lambda b:hashlib.sha256(b).hexdigest()

def render():
    original=subprocess.check_output(['git','cat-file','blob',BASE+':tests/nomacro_energy20/driver.f90'],cwd=ROOT).decode()
    helpers=original.split('\ncontains\n',1)[1].rsplit('end program',1)[0];old_helpers=helpers
    helpers=helpers.replace(' subroutine fixture(k)',' subroutine fixture20(k,r)',1)
    helpers=helpers.replace('  integer,intent(in)::k','  integer,intent(in)::k\n  type(soil_canopy20_request_t),intent(out)::r',1)
    assert helpers.replace(' subroutine fixture20(k,r)',' subroutine fixture(k)',1).replace('  integer,intent(in)::k\n  type(soil_canopy20_request_t),intent(out)::r','  integer,intent(in)::k',1)==old_helpers
    imports=''' use iso_fortran_env,only:int64,real64
 use mod_soil_canopy_energy20
 use mod_dry_canopy_energy19,only:dry_canopy19_result_t
 use mod_soil_energy08,only:soil_energy08_result_t
 use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t
 use fixture_energy20
'''
    module='module fixture_capture22\n'+imports+' implicit none\ncontains\n'+helpers+'end module\n'
    trace=original.split('  if(result%produced)then\n',1)[1].split('  endif\n enddo\ncontains',1)[0]
    trace=re.sub(r'\br%','r%coupled%',trace);trace=re.sub(r'\bresult%','result%coupled%',trace)
    main='''program coupled_instantaneous22
 use fixture_capture22
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 implicit none
 type(soil_canopy22_request_t)::r,good
 type(soil_canopy22_result_t)::result,direct,retry,empty
 integer(int64),allocatable::before(:)
 integer::k
 call fixture22(1);good=r;call trial_soil_canopy22(good,direct)
 if(.not.direct%produced)then
  write(*,*)'WET_BASELINE_FAILURE',direct%status,direct%soil_status,direct%leaf_status
  error stop 'VALID_WET_COUPLED_BASELINE_REFUSED'
 endif
 do k=1,33
  call fixture22(k);before=input22(r);call trial_soil_canopy22(r,result)
  if(any(before/=input22(r)))error stop 'WET_COUPLED_INPUT_MUTATION'
  if(result%produced.neqv.(k<=9))then
   write(*,*)'UNEXPECTED_WET_CASE',k,result%status,result%soil_status,result%leaf_status
   error stop 'WET_COUPLED_SCOPE_CHANGED'
  endif
  if(result%produced.neqv.result%complete_for_declared_soil_skin_instantaneous_leaf)error stop 'INCOMPLETE_WET_COMPONENT'
  if(result%coupled%complete_for_declared_soil_skin_leaf.or.result%coupled%leaf%complete_for_declared_leaf)error stop 'WET_PROMOTED_OLD_DRY_SCOPE'
  if(result%full_swap_energy_complete.or.result%whole_crop_energy_complete.or.result%coupled%full_swap_energy_complete.or. &
    result%coupled%soil%full_swap_energy_complete.or.result%canopy%full_swap_energy_complete)error stop 'GLOBAL_PROMOTION'
  if(k==14.or.k==15.or.k==21.or.k>=26)then
   if(.not.result%soil_trial_produced.or..not.result%leaf_trial_attempted)error stop 'WET_LATE_REFUSAL_NOT_AFTER_SOIL'
  endif
  if(.not.result%produced)then
   empty=soil_canopy22_result_t();empty%status=result%status;empty%soil_status=result%soil_status;empty%leaf_status=result%leaf_status
   empty%soil_trial_produced=result%soil_trial_produced;empty%leaf_trial_attempted=result%leaf_trial_attempted
   if(any(output22(empty)/=output22(result)))error stop 'REFUSED_WET_TRIAL_PUBLISHED_PHYSICAL_FIELDS'
  endif
  call trial_soil_canopy22(good,retry)
  if(any(output22(retry)/=output22(direct)))error stop 'WET_COMPLETE_RETRY_DIFFERS'
  write(*,*)'COUPLED22',k,result%status,result%produced,result%soil_trial_produced,result%leaf_trial_attempted,result%soil_status,result%leaf_status
  if(result%produced)then
'''+trace+'''
   write(*,'(*(es26.17e3,1x))')r%interception_in,r%interception_vapor,r%rain_temperature, &
    result%canopy%interception_mass_residual,result%canopy%intercepted_rain_energy,result%canopy%intercepted_vapor_energy
  endif
 enddo
contains
 subroutine fixture22(k)
  integer,intent(in)::k
  integer::base_case
  base_case=1
  if(k<=8)base_case=k
  if(k>=10.and.k<=21)base_case=k-1
  r=soil_canopy22_request_t();call fixture20(base_case,r%coupled)
  r%coupled%dry_massless_domain_declared=.false.
  r%interception_in=.0001d0;r%interception_vapor=.0001d0;r%rain_temperature=20d0
  r%actual_interception_owned=.true.;r%rain_donor_available=.true.;r%instantaneous_warm_massless_leaf_declared=.true.
  select case(k)
  case(9);r%interception_in=0;r%interception_vapor=0
  case(22);r%actual_interception_owned=.false.
  case(23);r%rain_donor_available=.false.
  case(24);r%instantaneous_warm_massless_leaf_declared=.false.
  case(25);r%coupled%dry_massless_domain_declared=.true.
  case(26);r%interception_in=-.0001d0
  case(27);r%interception_vapor=-.0001d0
  case(28);r%interception_vapor=.0002d0
  case(29);r%rain_temperature=-1d0
  case(30);r%rain_temperature=81d0
  case(31);r%rain_temperature=ieee_value(0d0,ieee_quiet_nan)
  case(32);r%interception_in=.1d0;r%interception_vapor=.1d0
  case(33);r%interception_vapor=r%interception_in+1d-12
  endselect
 end subroutine
 function input22(q)result(v)
  type(soil_canopy22_request_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[capture_input(q%coupled),bits([q%interception_in,q%interception_vapor,q%rain_temperature]), &
   int([merge(1,0,q%actual_interception_owned),merge(1,0,q%rain_donor_available),merge(1,0,q%instantaneous_warm_massless_leaf_declared)],int64)]
 end function
 function output22(q)result(v)
  type(soil_canopy22_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int([q%status,q%soil_status,q%leaf_status,merge(1,0,q%produced),merge(1,0,q%complete_for_declared_soil_skin_instantaneous_leaf), &
   merge(1,0,q%soil_trial_produced),merge(1,0,q%leaf_trial_attempted),merge(1,0,q%full_swap_energy_complete),merge(1,0,q%whole_crop_energy_complete)],int64), &
   capture_result(q%coupled),int([q%canopy%status,merge(1,0,q%canopy%produced),merge(1,0,q%canopy%complete_for_declared_instantaneous_leaf), &
   merge(1,0,q%canopy%whole_crop_energy_complete),merge(1,0,q%canopy%full_swap_energy_complete),q%canopy%leaf%status, &
   merge(1,0,q%canopy%leaf%produced),merge(1,0,q%canopy%leaf%complete_for_declared_leaf),merge(1,0,q%canopy%leaf%whole_crop_energy_complete), &
   merge(1,0,q%canopy%leaf%full_swap_energy_complete)],int64),bits([q%canopy%leaf%leaf_temperature,q%canopy%leaf%root_energy, &
   q%canopy%leaf%air_energy,q%canopy%leaf%vapor_energy,q%canopy%leaf%mass_residual,q%canopy%leaf%energy_residual, &
   q%canopy%interception_mass_residual,q%canopy%intercepted_rain_energy,q%canopy%intercepted_vapor_energy])]
 end function
end program
'''
    return (module+main).encode(),dict(original_fixture_capture_source=BASE,original_file_sha256=H(original.encode()),literal_old_fixture_and_capture_body_sha256=H(old_helpers.encode()),helper_argument_inverse=True,generated_sha256=H((module+main).encode()),role='New declared wet coupled trial controls; unchanged manufactured old fixtures/captures only, no copied production solver or old project period')
