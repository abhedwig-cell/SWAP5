program instantaneous_leaf22
 use iso_fortran_env,only:int64,real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_dry_canopy_energy19
 implicit none
 type(instantaneous_canopy22_request_t)::r,good
 type(instantaneous_canopy22_result_t)::result,direct,retry,empty
 integer(int64),allocatable::before(:)
 integer::k
 call fixture(1);good=r;call trial_instantaneous_canopy22(good,direct)
 if(.not.direct%produced)error stop 'VALID_INSTANTANEOUS_BASELINE_REFUSED'
 do k=1,24
  call fixture(k);before=input_bits(r);call trial_instantaneous_canopy22(r,result)
  if(any(before/=input_bits(r)))error stop 'INSTANTANEOUS_INPUT_MUTATION'
  if(result%produced.neqv.(k<=8))error stop 'INSTANTANEOUS_SCOPE_CHANGED'
  if(result%produced.neqv.result%complete_for_declared_instantaneous_leaf)error stop 'INCOMPLETE_INSTANTANEOUS_LEAF'
  if(result%full_swap_energy_complete.or.result%whole_crop_energy_complete.or. &
   result%leaf%whole_crop_energy_complete.or.result%leaf%full_swap_energy_complete)error stop 'GLOBAL_PROMOTION'
  if(result%leaf%complete_for_declared_leaf)error stop 'WET_ENTRY_PROMOTED_OLD_DRY_SCOPE'
  if(.not.result%produced)then
   empty=instantaneous_canopy22_result_t();empty%status=result%status
   if(any(result_bits(empty)/=result_bits(result)))error stop 'REFUSAL_PUBLISHED_A_PHYSICAL_CANDIDATE'
  endif
  call trial_instantaneous_canopy22(good,retry)
  if(any(result_bits(retry)/=result_bits(direct)))error stop 'FAILED_CALL_CHANGED_EXACT_VALID_RETRY'
  write(*,'(a,2(1x,i0),1x,l1)')'WET22',k,result%status,result%produced
  if(result%produced)then
   write(*,'(*(es26.17e3,1x))')r%leaf%radiation,r%leaf%air_contact,r%leaf%air_temperature, &
    r%leaf%transpiration,r%interception_in,r%interception_vapor,r%rain_temperature,r%leaf%temperature_range, &
    r%leaf%root_withdrawal,r%leaf%soil_withdrawal,r%leaf%donor_temperature
   write(*,'(*(es26.17e3,1x))')result%leaf%leaf_temperature,result%leaf%root_energy,result%leaf%air_energy, &
    result%leaf%vapor_energy,result%leaf%mass_residual,result%leaf%energy_residual, &
    result%interception_mass_residual,result%intercepted_rain_energy,result%intercepted_vapor_energy
  endif
 enddo
contains
 subroutine fixture(k)
  integer,intent(in)::k
  r=instantaneous_canopy22_request_t()
  r%leaf%radiation=1.5d0;r%leaf%air_contact=.1d0;r%leaf%air_temperature=20d0;r%leaf%transpiration=.0002d0
  r%leaf%root_withdrawal=[.00008d0,.00012d0];r%leaf%soil_withdrawal=[.0002d0,.0003d0];r%leaf%donor_temperature=[15d0,25d0]
  r%leaf%temperature_range=[0d0,80d0]
  r%leaf%forcing_available=.true.;r%leaf%actual_water_owned=.true.;r%leaf%donors_available=.true.;r%leaf%caloric_range_available=.true.
  r%interception_in=.0001d0;r%interception_vapor=.0001d0;r%rain_temperature=20d0
  r%actual_interception_owned=.true.;r%rain_donor_available=.true.;r%instantaneous_warm_massless_leaf_declared=.true.
  select case(k)
  case(2);r%interception_in=.0002d0;r%interception_vapor=.0002d0
  case(3);r%rain_temperature=30d0
  case(4);r%interception_in=0d0;r%interception_vapor=0d0
  case(5);r%leaf%root_withdrawal=0;r%leaf%transpiration=0
  case(6);r%leaf%air_contact=0;r%leaf%radiation=.75d0
  case(7);r%leaf%air_contact=0;r%leaf%root_withdrawal=0;r%leaf%transpiration=0;r%leaf%radiation=.25d0
  case(8);r%leaf%root_withdrawal=0;r%leaf%transpiration=0;r%interception_in=0;r%interception_vapor=0
  case(9);r%actual_interception_owned=.false.
  case(10);r%rain_donor_available=.false.
  case(11);r%instantaneous_warm_massless_leaf_declared=.false.
  case(12);r%leaf%dry_massless_warm_leaf_declared=.true.
  case(13);r%interception_in=-.0001d0
  case(14);r%interception_vapor=-.0001d0
  case(15);r%interception_vapor=.0002d0
  case(16);r%rain_temperature=ieee_value(0d0,ieee_quiet_nan)
  case(17);r%rain_temperature=-1d0
  case(18);r%rain_temperature=81d0
  case(19);r%leaf%root_withdrawal(1)=2*r%leaf%root_withdrawal(1)
  case(20);r%leaf%actual_water_owned=.false.
  case(21);r%leaf%other_heat_or_storage_active=.true.
  case(22);r%leaf%donor_temperature(1)=81d0
  case(23);r%leaf%air_contact=0;r%leaf%transpiration=0;r%leaf%root_withdrawal=0; &
   r%leaf%radiation=0;r%interception_in=0;r%interception_vapor=0
  case(24);r%interception_in=.1d0;r%interception_vapor=.1d0
  end select
 end subroutine
 function input_bits(q)result(v)
  type(instantaneous_canopy22_request_t),intent(in)::q
  integer(int64),allocatable::v(:)
  real(real64)::a(15)
  a=[q%leaf%radiation,q%leaf%air_contact,q%leaf%air_temperature,q%leaf%transpiration,q%leaf%temperature_range, &
    q%leaf%root_withdrawal,q%leaf%soil_withdrawal,q%leaf%donor_temperature,q%interception_in,q%interception_vapor,q%rain_temperature]
  v=[transfer(a,[0_int64],size(a)),int([merge(1,0,q%leaf%forcing_available),merge(1,0,q%leaf%actual_water_owned), &
   merge(1,0,q%leaf%donors_available),merge(1,0,q%leaf%caloric_range_available),merge(1,0,q%leaf%dry_massless_warm_leaf_declared), &
   merge(1,0,q%leaf%other_heat_or_storage_active),merge(1,0,q%actual_interception_owned), &
   merge(1,0,q%rain_donor_available),merge(1,0,q%instantaneous_warm_massless_leaf_declared)],int64)]
 end function
 function result_bits(q)result(v)
  type(instantaneous_canopy22_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  real(real64)::a(9)
  a=[q%leaf%leaf_temperature,q%leaf%root_energy,q%leaf%air_energy,q%leaf%vapor_energy,q%leaf%mass_residual,q%leaf%energy_residual, &
    q%interception_mass_residual,q%intercepted_rain_energy,q%intercepted_vapor_energy]
  v=[transfer(a,[0_int64],size(a)),int([q%status,q%leaf%status,merge(1,0,q%produced), &
    merge(1,0,q%complete_for_declared_instantaneous_leaf),merge(1,0,q%whole_crop_energy_complete),merge(1,0,q%full_swap_energy_complete), &
    merge(1,0,q%leaf%produced),merge(1,0,q%leaf%complete_for_declared_leaf),merge(1,0,q%leaf%whole_crop_energy_complete), &
    merge(1,0,q%leaf%full_swap_energy_complete)],int64)]
 end function
end program
