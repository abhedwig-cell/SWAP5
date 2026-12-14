program finite_tissue_component117
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_dry_canopy_energy19
 use mod_finite_canopy_tissue117
 implicit none
 type(finite_tissue117_request_t)::r,good
 type(finite_tissue117_result_t)::out,direct,retry
 type(finite_canopy24_result_t)::old
 character(:),allocatable::before
 character(64)::capture_name
 integer::k
 real(real64)::accepted_temperature
 call fixture(1);good=r;call trial_finite_tissue117(good,direct)
 if(.not.direct%produced)error stop 'No direct finite tissue result'
 write(*,*)'FORMAT117',storage_size(0d0),storage_size(.true.)
 do k=1,36
  call fixture(k);before=capture(r)
  write(capture_name,'(a,i0,a)')'REQUEST117_',k,'_BEFORE.bin';call bytes_file(trim(capture_name),before)
  call trial_finite_tissue117(r,out)
  write(capture_name,'(a,i0,a)')'REQUEST117_',k,'_AFTER.bin';call bytes_file(trim(capture_name),capture(r))
  if(before/=capture(r))error stop 'Input ownership violated'
  if(out%produced.neqv.(k<=10))error stop 'Wrong trial disposition'
  if(out%produced.neqv.out%complete_for_declared_sensible_inventory)error stop 'Incomplete result'
  if(out%whole_crop_energy_complete.or.out%full_swap_energy_complete)error stop 'Scope promoted'
  if(.not.out%produced.and.any(physical(out)/=0d0))error stop 'Rejected trial published physical values'
  call trial_finite_tissue117(good,retry)
  if(any(transfer(physical(direct),[0_int64],17)/=transfer(physical(retry),[0_int64],17)))error stop 'Direct retry differs'
  if(k==10.or.k==11)then
   call trial_finite_canopy24(r%water,old)
   if(out%status/=old%status.or.(out%produced.neqv.old%produced))error stop 'Zero limit refusal changed'
   if(k==10)then
    if(any(transfer([out%temperature_C,out%root_energy,out%air_energy,out%rain_energy,out%vapor_energy, &
      out%water_storage0,out%water_storage1,out%water_storage_change,out%energy_residual],[0_int64],9)/=transfer( &
      [old%leaf%leaf_temperature,old%leaf%root_energy,old%leaf%air_energy,old%intercepted_rain_energy,old%leaf%vapor_energy, &
      old%storage_initial,old%storage_final,old%storage_change,old%leaf%energy_residual],[0_int64],9)))error stop 'Exact old zero limit changed'
   endif
  endif
  write(*,*)'CASE117',k,out%status,out%parent_status,out%produced,out%zero_material_limit_reused
  write(*,'(*(es26.17e3,1x))')inputs(r)
  write(*,'(*(es26.17e3,1x))')physical(out)
 enddo
 ! Actual repeated finite thermal state: accepted caller state changes only on acceptance.
 accepted_temperature=10d0
 do k=1,16
  call fixture(1);r%temperature0_C=accepted_temperature;r%water%leaf%radiation=.03125d0
  before=capture(r);call trial_finite_tissue117(r,out)
  if(.not.out%produced.or.before/=capture(r))error stop 'Thermal prefix failed'
  accepted_temperature=out%temperature_C
  write(*,*)'PREFIX117',k
  write(*,'(*(es26.17e3,1x))')inputs(r)
  write(*,'(*(es26.17e3,1x))')physical(out)
 enddo
 if(accepted_temperature/=10.5d0)error stop 'Isolated thermal prefix drift'
contains
 subroutine bytes_file(name,body)
  character(*),intent(in)::name,body
  integer::unit
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted');write(unit)body;close(unit)
 end subroutine
 subroutine fixture(k)
  integer,intent(in)::k
  r=finite_tissue117_request_t()
  r%finite_tissue_domain_declared=.true.;r%material_inventory_owned=.true.;r%material_ports_owned=.true.
  r%caloric_properties_available=.true.;r%caloric_identity='8b145bbc97f0ab362b5358c7b7c04a25e448416a73a6d884778a2a4cbfb8563d'
  r%inventory_caloric_identity=r%caloric_identity;r%port_caloric_identity=r%caloric_identity
  r%heat_capacity_J_g_K=2d0;r%mass0_g_cm2=.5d0;r%mass1_g_cm2=.5d0;r%temperature0_C=10d0;r%in_temperature_C=30d0
  r%water%finite_water_warm_leaf_declared=.true.;r%water%actual_interception_owned=.true.;r%water%rain_donor_available=.true.
  r%water%actual_inventory_owned=.true.;r%water%initial_temperature_available=.true.
  r%water%leaf%forcing_available=.true.;r%water%leaf%actual_water_owned=.true.;r%water%leaf%donors_available=.true.
  r%water%leaf%caloric_range_available=.true.;r%water%leaf%temperature_range=[0d0,80d0]
  r%water%leaf%root_withdrawal=[0d0,0d0];r%water%leaf%soil_withdrawal=[0d0,0d0]
  r%water%leaf%donor_temperature=[20d0,20d0];r%water%leaf%air_temperature=20d0
  r%water%temperature0=10d0;r%water%rain_temperature=30d0;r%water%leaf%radiation=1d0
  select case(k)
  case(2);r%water%leaf%radiation=-1d0
  case(3);r%water%leaf%radiation=0d0
  case(4);r%water%leaf%radiation=0d0;r%mass1_g_cm2=.25d0;r%out_g_cm2=.25d0
  case(5);r%water%leaf%radiation=0d0;r%mass1_g_cm2=0d0;r%out_g_cm2=.5d0
  case(6);r%water%leaf%radiation=0d0;r%mass1_g_cm2=1d0;r%in_g_cm2=.5d0;r%temperature0_C=30d0;r%in_temperature_C=10d0
  case(7);r%water%leaf%radiation=0d0;r%in_g_cm2=.25d0;r%out_g_cm2=.25d0
  case(8);r%water%leaf%radiation=0d0;r%water%water0=.25d0;r%water%water1=.25d0;r%temperature0_C=30d0
  case(9,10)
   r%water%leaf%root_withdrawal=[.125d0,.125d0];r%water%leaf%soil_withdrawal=[.25d0,.25d0]
   r%water%leaf%donor_temperature=[10d0,30d0];r%water%leaf%transpiration=.25d0
   r%water%interception_in=.25d0;r%water%interception_vapor=.125d0;r%water%water0=.25d0;r%water%water1=.375d0
   r%water%leaf%air_contact=2d0;r%water%leaf%air_temperature=25d0;r%water%leaf%radiation=1000d0
   if(k==10)then;r%mass0_g_cm2=0d0;r%mass1_g_cm2=0d0;r%caloric_properties_available=.false.;endif
  case(11);r%mass0_g_cm2=0d0;r%mass1_g_cm2=0d0;r%water%leaf%radiation=0d0
  case(12);r%water%leaf%radiation=-11d0
  case(13);r%inventory_caloric_identity=repeat('b',64)
  case(14);r%port_caloric_identity=repeat('b',64)
  case(15);r%caloric_identity=''
  case(16);r%caloric_identity=repeat('z',64);r%inventory_caloric_identity=r%caloric_identity;r%port_caloric_identity=r%caloric_identity
  case(17);r%heat_capacity_J_g_K=0d0
  case(18);r%heat_capacity_J_g_K=-1d0
  case(19);r%heat_capacity_J_g_K=ieee_value(0d0,ieee_quiet_nan)
  case(20);r%mass1_g_cm2=.75d0
  case(21);r%water%water1=.25d0
  case(22);r%water%leaf%transpiration=.25d0
  case(23);r%water%leaf%root_withdrawal=[.125d0,0d0];r%water%leaf%transpiration=.125d0
  case(24);r%material_inventory_owned=.false.
  case(25);r%material_ports_owned=.false.
  case(26);r%caloric_properties_available=.false.
  case(27);r%chemical_energy_active=.true.
  case(28);r%other_heat_or_storage_active=.true.
  case(29);deallocate(r%water%leaf%root_withdrawal)
  case(30);r%temperature0_C=-1d0
  case(31);r%in_g_cm2=.25d0;r%mass1_g_cm2=.75d0;r%in_temperature_C=-1d0
  case(32);r%out_g_cm2=-.25d0
  case(33);r%finite_tissue_domain_declared=.false.
  case(34);r%water%leaf%forcing_available=.false.
  case(35);r%mass0_g_cm2=1d16;r%mass1_g_cm2=1d16
  case(36);r%mass0_g_cm2=1d308;r%mass1_g_cm2=1d308;r%heat_capacity_J_g_K=1d308;r%water%leaf%radiation=0d0
  end select
 end subroutine
 function inputs(r)result(v)
  type(finite_tissue117_request_t),intent(in)::r
  real(real64)::v(25)
  v=[r%heat_capacity_J_g_K,r%mass0_g_cm2,r%mass1_g_cm2,r%in_g_cm2,r%out_g_cm2,r%temperature0_C,r%in_temperature_C, &
   r%water%leaf%radiation,r%water%leaf%air_contact,r%water%leaf%air_temperature,r%water%leaf%transpiration, &
   r%water%interception_in,r%water%interception_vapor,r%water%rain_temperature,r%water%water0,r%water%water1,r%water%temperature0, &
   r%water%leaf%temperature_range,0d0,0d0,0d0,0d0,0d0,0d0]
  if(allocated(r%water%leaf%root_withdrawal))v(20:21)=r%water%leaf%root_withdrawal
  if(allocated(r%water%leaf%soil_withdrawal))v(22:23)=r%water%leaf%soil_withdrawal
  v(24:25)=r%water%leaf%donor_temperature
 end function
 function physical(o)result(v)
  type(finite_tissue117_result_t),intent(in)::o
  real(real64)::v(17)
  v=[o%temperature_C,o%root_energy,o%air_energy,o%rain_energy,o%vapor_energy,o%water_storage0,o%water_storage1, &
   o%water_storage_change,o%material_storage0,o%material_storage1,o%material_storage_change,o%material_in_energy, &
   o%material_out_energy,o%root_mass_residual,o%water_mass_residual,o%material_mass_residual,o%energy_residual]
 end function
 function capture(r)result(s)
  type(finite_tissue117_request_t),intent(in)::r
  character(:),allocatable::s
  s=transfer(inputs(r),repeat(' ',8*25))//r%caloric_identity//r%inventory_caloric_identity//r%port_caloric_identity
  s=s//transfer([r%finite_tissue_domain_declared,r%material_inventory_owned,r%material_ports_owned,r%caloric_properties_available, &
   r%chemical_energy_active,r%other_heat_or_storage_active,r%water%finite_water_warm_leaf_declared,r%water%actual_interception_owned, &
   r%water%rain_donor_available,r%water%actual_inventory_owned,r%water%initial_temperature_available,r%water%leaf%forcing_available, &
   r%water%leaf%actual_water_owned,r%water%leaf%donors_available,r%water%leaf%caloric_range_available, &
   r%water%leaf%dry_massless_warm_leaf_declared,r%water%leaf%other_heat_or_storage_active],repeat(' ',17*storage_size(.true.)/8))
  if(allocated(r%water%leaf%root_withdrawal))s=s//transfer(r%water%leaf%root_withdrawal,repeat(' ',8*size(r%water%leaf%root_withdrawal)))
  if(allocated(r%water%leaf%soil_withdrawal))s=s//transfer(r%water%leaf%soil_withdrawal,repeat(' ',8*size(r%water%leaf%soil_withdrawal)))
  if(allocated(r%water%leaf%donor_temperature))s=s//transfer(r%water%leaf%donor_temperature,repeat(' ',8*size(r%water%leaf%donor_temperature)))
 end function
end program
