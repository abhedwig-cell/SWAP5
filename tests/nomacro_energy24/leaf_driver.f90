program finite_water_leaf24
 use iso_fortran_env,only:int64,real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_dry_canopy_energy19
 implicit none
 type(finite_canopy24_request_t)::r,good
 type(finite_canopy24_result_t)::result,direct,retry,empty
 type(instantaneous_canopy22_request_t)::old_request
 type(instantaneous_canopy22_result_t)::old_result
 integer(int64),allocatable::before(:)
 integer::k
 call fixture(1);good=r;call trial_finite_canopy24(good,direct)
 if(.not.direct%produced)error stop 'VALID_FINITE_WATER_BASELINE_REFUSED'
 do k=1,36
  call fixture(k);before=input_bits(r);call trial_finite_canopy24(r,result)
  if(any(before/=input_bits(r)))error stop 'FINITE_INPUT_MUTATION'
  if(result%produced.neqv.(k<=12))error stop 'FINITE_SCOPE_CHANGED'
  if(result%produced.neqv.result%complete_for_declared_finite_water_leaf)error stop 'INCOMPLETE_FINITE_LEAF'
  if(result%whole_crop_energy_complete.or.result%full_swap_energy_complete.or. &
   result%leaf%whole_crop_energy_complete.or.result%leaf%full_swap_energy_complete)error stop 'GLOBAL_PROMOTION'
  if(result%leaf%complete_for_declared_leaf)error stop 'FINITE_ENTRY_PROMOTED_OLD_DRY_SCOPE'
  if(.not.result%produced)then
   empty=finite_canopy24_result_t();empty%status=result%status
   if(any(result_bits(empty)/=result_bits(result)))error stop 'REFUSAL_PUBLISHED_A_PHYSICAL_CANDIDATE'
  endif
  call trial_finite_canopy24(good,retry)
  if(any(result_bits(retry)/=result_bits(direct)))error stop 'FAILED_CALL_CHANGED_EXACT_VALID_RETRY'
  if(k==5)then
   old_request%leaf=r%leaf;old_request%interception_in=r%interception_in
   old_request%interception_vapor=r%interception_vapor;old_request%rain_temperature=r%rain_temperature
   old_request%actual_interception_owned=.true.;old_request%rain_donor_available=.true.
   old_request%instantaneous_warm_massless_leaf_declared=.true.
   call trial_instantaneous_canopy22(old_request,old_result)
   if(.not.old_result%produced)error stop 'OLD_ZERO_STORAGE_WET_REFUSED'
   if(any(leaf_bits(old_result%leaf)/=leaf_bits(result%leaf)))error stop 'ZERO_STORAGE_LEAF_NOT_EXACT'
  endif
  write(*,'(a,2(1x,i0),1x,l1)')'FINITE24',k,result%status,result%produced
  if(result%produced)then
   write(*,'(*(es26.17e3,1x))')r%leaf%radiation,r%leaf%air_contact,r%leaf%air_temperature, &
    r%leaf%transpiration,r%interception_in,r%interception_vapor,r%rain_temperature,r%water0,r%water1,r%temperature0, &
    r%leaf%temperature_range,r%leaf%root_withdrawal,r%leaf%soil_withdrawal,r%leaf%donor_temperature
   write(*,'(*(es26.17e3,1x))')result%leaf%leaf_temperature,result%leaf%root_energy,result%leaf%air_energy, &
    result%leaf%vapor_energy,result%leaf%mass_residual,result%leaf%energy_residual, &
    result%interception_mass_residual,result%intercepted_rain_energy,result%intercepted_vapor_energy, &
    result%storage_initial,result%storage_final,result%storage_change
  endif
 enddo
contains
 recursive subroutine fixture(k)
  integer,intent(in)::k
  r=finite_canopy24_request_t()
  r%leaf%radiation=1.5d0;r%leaf%air_contact=.1d0;r%leaf%air_temperature=20d0;r%leaf%transpiration=.0002d0
  r%leaf%root_withdrawal=[.00008d0,.00012d0];r%leaf%soil_withdrawal=[.0002d0,.0003d0];r%leaf%donor_temperature=[15d0,25d0]
  r%leaf%temperature_range=[0d0,80d0]
  r%leaf%forcing_available=.true.;r%leaf%actual_water_owned=.true.;r%leaf%donors_available=.true.;r%leaf%caloric_range_available=.true.
  r%interception_in=.0002d0;r%interception_vapor=.0001d0;r%rain_temperature=20d0
  r%water0=.002d0;r%water1=r%water0+r%interception_in-r%interception_vapor;r%temperature0=18d0
  r%actual_interception_owned=.true.;r%rain_donor_available=.true.;r%actual_inventory_owned=.true.
  r%initial_temperature_available=.true.;r%finite_water_warm_leaf_declared=.true.
  select case(k)
  case(2);r%temperature0=30d0
  case(3);r%water0=.01d0;r%water1=r%water0+r%interception_in-r%interception_vapor
  case(4);r%interception_in=.00005d0;r%interception_vapor=.00015d0;r%water1=r%water0+r%interception_in-r%interception_vapor
  case(5);r%water0=0;r%water1=0;r%interception_in=.0001d0;r%interception_vapor=.0001d0
  case(6);r%leaf%radiation=0;r%leaf%air_contact=0;r%leaf%transpiration=0;r%leaf%root_withdrawal=0; &
   r%interception_in=0;r%interception_vapor=0;r%water1=r%water0
  case(7);r%leaf%radiation=0;r%leaf%air_contact=0;r%leaf%transpiration=0;r%leaf%root_withdrawal=0; &
   r%interception_in=.001d0;r%interception_vapor=0;r%water0=0;r%water1=.001d0;r%rain_temperature=15d0
  case(8);r%leaf%radiation=3d0;r%leaf%transpiration=0;r%leaf%root_withdrawal=0; &
   r%interception_in=0;r%interception_vapor=.001d0;r%water0=.001d0;r%water1=0
  case(9);r%interception_in=0;r%interception_vapor=0;r%water1=r%water0
  case(10);r%water0=1d-12;r%interception_in=1d-12;r%interception_vapor=.5d-12; &
   r%water1=r%water0+r%interception_in-r%interception_vapor
  case(11);r%rain_temperature=30d0
  case(12);r%water0=1d0;r%water1=r%water0+r%interception_in-r%interception_vapor
  case(13);r%actual_inventory_owned=.false.
  case(14);r%initial_temperature_available=.false.
  case(15);r%finite_water_warm_leaf_declared=.false.
  case(16);r%leaf%dry_massless_warm_leaf_declared=.true.
  case(17);r%actual_interception_owned=.false.
  case(18);r%rain_donor_available=.false.
  case(19);r%leaf%actual_water_owned=.false.
  case(20);r%leaf%other_heat_or_storage_active=.true.
  case(21);r%leaf%donor_temperature(1)=81d0
  case(22);r%rain_temperature=-1d0
  case(23);r%temperature0=-1d0
  case(24);r%temperature0=81d0
  case(25);r%water0=-.001d0
  case(26);r%water1=-.001d0
  case(27);r%water0=ieee_value(0d0,ieee_quiet_nan)
  case(28);r%temperature0=ieee_value(0d0,ieee_quiet_nan)
  case(29);r%interception_in=-.001d0
  case(30);r%interception_vapor=-.001d0
  case(31);r%water1=r%water1+1d-6
  case(32);call fixture(10);r%water1=r%water1+1d-24
  case(33);r%leaf%root_withdrawal(1)=2*r%leaf%root_withdrawal(1)
  case(34);r%leaf%soil_withdrawal(1)=.00001d0
  case(35);r%leaf%radiation=0;r%leaf%air_contact=0;r%leaf%transpiration=0;r%leaf%root_withdrawal=0; &
   r%interception_in=0;r%interception_vapor=0;r%water0=0;r%water1=0
  case(36);r%interception_in=0;r%interception_vapor=.1d0;r%water0=.1d0;r%water1=0
  end select
 end subroutine
 function input_bits(q)result(v)
  type(finite_canopy24_request_t),intent(in)::q
  integer(int64),allocatable::v(:)
  real(real64)::a(18)
  a=[q%leaf%radiation,q%leaf%air_contact,q%leaf%air_temperature,q%leaf%transpiration, &
   q%interception_in,q%interception_vapor,q%rain_temperature,q%water0,q%water1,q%temperature0, &
   q%leaf%temperature_range,q%leaf%root_withdrawal,q%leaf%soil_withdrawal,q%leaf%donor_temperature]
  v=[transfer(a,[0_int64],size(a)),int([merge(1,0,q%leaf%forcing_available),merge(1,0,q%leaf%actual_water_owned), &
   merge(1,0,q%leaf%donors_available),merge(1,0,q%leaf%caloric_range_available),merge(1,0,q%leaf%dry_massless_warm_leaf_declared), &
   merge(1,0,q%leaf%other_heat_or_storage_active),merge(1,0,q%actual_interception_owned),merge(1,0,q%rain_donor_available), &
   merge(1,0,q%actual_inventory_owned),merge(1,0,q%initial_temperature_available),merge(1,0,q%finite_water_warm_leaf_declared)],int64)]
 end function
 function leaf_bits(q)result(v)
  type(dry_canopy19_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  real(real64)::a(6)
  a=[q%leaf_temperature,q%root_energy,q%air_energy,q%vapor_energy,q%mass_residual,q%energy_residual]
  v=[transfer(a,[0_int64],size(a)),int([q%status,merge(1,0,q%produced),merge(1,0,q%complete_for_declared_leaf), &
   merge(1,0,q%whole_crop_energy_complete),merge(1,0,q%full_swap_energy_complete)],int64)]
 end function
 function result_bits(q)result(v)
  type(finite_canopy24_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  real(real64)::a(6)
  a=[q%interception_mass_residual,q%intercepted_rain_energy,q%intercepted_vapor_energy, &
   q%storage_initial,q%storage_final,q%storage_change]
  v=[leaf_bits(q%leaf),transfer(a,[0_int64],size(a)),int([q%status,merge(1,0,q%produced), &
   merge(1,0,q%complete_for_declared_finite_water_leaf),merge(1,0,q%whole_crop_energy_complete),merge(1,0,q%full_swap_energy_complete)],int64)]
 end function
end program
