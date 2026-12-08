program canopy_component
 use iso_fortran_env,only:int64,real64
 use mod_dry_canopy_energy19
 implicit none
 type(dry_canopy19_request_t)::r,good
 type(dry_canopy19_result_t)::result,direct,retry
 integer::k
 integer(int64),allocatable::before(:)
 call fixture(1);good=r;call trial_dry_canopy19(good,direct)
 if(.not.direct%produced)error stop 'DIRECT_VALID_TRIAL_MISSING'
 do k=1,20
  call fixture(k);before=capture_input(r)
  call trial_dry_canopy19(r,result)
  if(any(before/=capture_input(r)))error stop 'INPUT_CHANGED'
  if(result%produced.neqv.(k<=5))error stop 'UNEXPECTED_COMPONENT_ADMISSION'
  if(result%whole_crop_energy_complete.or.result%full_swap_energy_complete)error stop 'SCOPE_PROMOTION'
  if(result%produced.neqv.result%complete_for_declared_leaf)error stop 'INCOMPLETE_COMPONENT'
  if(.not.result%produced)then
   if(any([result%leaf_temperature,result%root_energy,result%air_energy,result%vapor_energy, &
     result%mass_residual,result%energy_residual]/=0d0))error stop 'REFUSAL_PUBLISHED_RESULT'
  endif
  call trial_dry_canopy19(good,retry)
  if(any(capture_result(direct)/=capture_result(retry)))error stop 'FULL_RESULT_RETRY_CHANGED'
  write(*,*)'LEAF',k,result%status,result%produced
  write(*,'(*(es26.17e3,1x))')r%radiation,r%air_contact,r%air_temperature,r%transpiration,r%temperature_range
  if(allocated(r%root_withdrawal))then
   write(*,'(*(es26.17e3,1x))')r%root_withdrawal,r%soil_withdrawal,r%donor_temperature
  else
   write(*,'(a)')'UNALLOCATED'
  endif
  write(*,'(*(es26.17e3,1x))')result%leaf_temperature,result%root_energy,result%air_energy,result%vapor_energy, &
    result%mass_residual,result%energy_residual
 enddo
contains
 subroutine fixture(k)
  integer,intent(in)::k
  r=dry_canopy19_request_t()
  r%radiation=450d0;r%air_contact=5d0;r%air_temperature=20d0;r%transpiration=.2d0
  r%root_withdrawal=[.08d0,.12d0];r%soil_withdrawal=[.10d0,.15d0];r%donor_temperature=[10d0,30d0]
  r%forcing_available=.true.;r%actual_water_owned=.true.;r%donors_available=.true.
  r%dry_massless_warm_leaf_declared=.true.;r%temperature_range=[0d0,80d0];r%caloric_range_available=.true.
  select case(k)
  case(2);r%donor_temperature=[40d0,60d0]
  case(3);r%transpiration=0;r%root_withdrawal=0;r%radiation=50d0
  case(4);r%transpiration=0;r%root_withdrawal=0;r%radiation=-10d0
  case(5);r%air_contact=0;r%radiation=500d0
  case(6);r%forcing_available=.false.
  case(7);r%actual_water_owned=.false.
  case(8);r%donors_available=.false.
  case(9);r%dry_massless_warm_leaf_declared=.false.
  case(10);r%other_heat_or_storage_active=.true.
  case(11);r%root_withdrawal(1)=.3d0
  case(12);r%soil_withdrawal(1)=.01d0
  case(13);r%transpiration=.21d0
  case(14);r%donor_temperature(1)=-1d0
  case(15);r%air_contact=-1d0
  case(16);r%transpiration=0;r%root_withdrawal=0;r%air_contact=0
  case(17);r%radiation=-1000d0
  case(18);r%caloric_range_available=.false.
  case(19);r%radiation=10000d0
  case(20);deallocate(r%root_withdrawal)
  end select
 end subroutine
 function capture_result(q)result(v)
  type(dry_canopy19_result_t),intent(in)::q
  integer(int64)::v(11)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_declared_leaf), &
    merge(1_int64,0_int64,q%whole_crop_energy_complete),merge(1_int64,0_int64,q%full_swap_energy_complete), &
    transfer([q%leaf_temperature,q%root_energy,q%air_energy,q%vapor_energy,q%mass_residual,q%energy_residual],[0_int64],6)]
 end function
 function capture_input(q)result(v)
  type(dry_canopy19_request_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[transfer([q%radiation,q%air_contact,q%air_temperature,q%transpiration,q%temperature_range],[0_int64],6), &
   merge(1_int64,0_int64,q%forcing_available),merge(1_int64,0_int64,q%actual_water_owned), &
   merge(1_int64,0_int64,q%donors_available),merge(1_int64,0_int64,q%dry_massless_warm_leaf_declared), &
   merge(1_int64,0_int64,q%other_heat_or_storage_active),merge(1_int64,0_int64,q%caloric_range_available), &
   merge(1_int64,0_int64,allocated(q%root_withdrawal)),merge(1_int64,0_int64,allocated(q%soil_withdrawal)), &
   merge(1_int64,0_int64,allocated(q%donor_temperature))]
  if(allocated(q%root_withdrawal))v=[v,transfer(q%root_withdrawal,[0_int64],size(q%root_withdrawal))]
  if(allocated(q%soil_withdrawal))v=[v,transfer(q%soil_withdrawal,[0_int64],size(q%soil_withdrawal))]
  if(allocated(q%donor_temperature))v=[v,transfer(q%donor_temperature,[0_int64],size(q%donor_temperature))]
 end function
end program
