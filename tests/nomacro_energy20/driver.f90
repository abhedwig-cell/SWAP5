program coupled_canopy
 use iso_fortran_env,only:int64,real64
 use mod_soil_canopy_energy20
 use mod_dry_canopy_energy19,only:dry_canopy19_result_t
 use mod_soil_energy08,only:soil_energy08_result_t
 use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t
 use fixture_energy20
 implicit none
 type(soil_canopy20_request_t)::r,good
 type(soil_canopy20_result_t)::result,direct,retry,empty
 integer::k
 integer(int64),allocatable::before(:)
 call fixture(1);good=r;call trial_soil_canopy20(good,direct)
 if(.not.direct%produced)then
  write(*,*)'BASELINE_FAILURE',direct%status,direct%soil_status,direct%leaf_status
  error stop 'VALID_ACTUAL_COUPLED_BASELINE_REFUSED'
 endif
 do k=1,20
  call fixture(k);before=capture_input(r);call trial_soil_canopy20(r,result)
  if(any(before/=capture_input(r)))error stop 'COUPLED_INPUT_MUTATION'
  if(result%produced.neqv.(k<=8))then
   write(*,*)'UNEXPECTED_CASE',k,result%status,result%soil_status,result%leaf_status
   error stop 'COUPLED_ADMISSION_CHANGED'
  endif
  if(result%full_swap_energy_complete.or.result%soil%full_swap_energy_complete.or.result%leaf%full_swap_energy_complete)error stop 'GLOBAL_SCOPE_PROMOTED'
  if(result%produced.neqv.result%complete_for_declared_soil_skin_leaf)error stop 'INCOMPLETE_COMPONENT'
  if(k==13.or.k==14.or.k==20)then
   if(.not.result%soil_trial_produced.or..not.result%leaf_trial_attempted)error stop 'LATE_REFUSAL_NOT_AFTER_ACTUAL_SOIL'
  endif
  if(.not.result%produced)then
   if(allocated(result%soil%temperature).or.result%leaf%produced.or.result%leaf%leaf_temperature/=0d0.or. &
      result%skin_temperature/=0d0.or.any(result%net/=0d0).or.result%combined_residual/=0d0)error stop 'REFUSAL_PUBLISHED_CANDIDATE'
   empty=soil_canopy20_result_t();empty%status=result%status;empty%soil_status=result%soil_status;empty%leaf_status=result%leaf_status
   empty%soil_trial_produced=result%soil_trial_produced;empty%leaf_trial_attempted=result%leaf_trial_attempted
   if(any(capture_result(empty)/=capture_result(result)))error stop 'REFUSAL_CHANGED_OTHER_CANDIDATE_FIELDS'
  endif
  call trial_soil_canopy20(good,retry)
  if(any(capture_result(direct)/=capture_result(retry)))error stop 'COMPLETE_COUPLED_RETRY_CHANGED'
  write(*,*)'COUPLED',k,result%status,result%produced,result%soil_trial_produced,result%leaf_trial_attempted,result%soil_status,result%leaf_status
  if(result%produced)then
   write(*,'(*(es26.17e3,1x))')r%soil%material%theta_sat,r%soil%material%solid_heat_capacity_j_cm3_k, &
    r%soil%material%liquid_heat_capacity_j_cm3_k,r%soil%material%gas_heat_capacity_j_cm3_k,r%soil%material%reference_temperature_c
   write(*,'(*(es26.17e3,1x))')r%soil%dz,r%soil%water0,r%soil%water1,r%soil%temperature0,r%soil%conductance
   write(*,'(*(es26.17e3,1x))')r%soil%water_face,r%soil%gas_face,r%soil%water_in,r%soil%water_out, &
    r%soil%gas_in,r%soil%gas_out,r%soil%water_source_t,r%soil%gas_source_t
   write(*,'(*(es26.17e3,1x))')r%soil%water_boundary_t,r%soil%gas_boundary_t,r%soil%heat_into,r%soil%contact,r%soil%contact_t
   write(*,'(*(es26.17e3,1x))')r%duration_days,r%transpiration,r%root_withdrawal,r%temperature_range,r%skin%soil_contact, &
    r%skin%rain,r%skin%rain_temperature,r%skin%evaporation,r%skin%runoff
   write(*,'(*(es26.17e3,1x))')result%raw_net,result%net,result%contact,result%air_temperature
   write(*,'(*(es26.17e3,1x))')result%skin_temperature,result%leaf%leaf_temperature,result%soil%temperature
   write(*,'(*(es26.17e3,1x))')result%soil_storage_change,result%external_except_root,result%root_internal_energy, &
    result%skin_air_energy,result%skin_vapor_energy,result%rain_energy,result%runoff_energy,result%combined_residual
   write(*,'(*(es26.17e3,1x))')result%leaf%root_energy,result%leaf%air_energy,result%leaf%vapor_energy,result%leaf%mass_residual,result%leaf%energy_residual
   write(*,'(*(es26.17e3,1x))')result%soil%conductive_energy,result%soil%water_energy,result%soil%gas_energy, &
    result%soil%cell_storage_change,result%soil%cell_external_energy,result%soil%cell_residual
  endif
 enddo
contains
 subroutine fixture(k)
  integer,intent(in)::k
  real(real64)::roots(2)
  r=soil_canopy20_request_t();call soil_fixture(k,r%soil,r%skin,roots,r%transpiration);r%root_withdrawal=roots
  r%weather=pmdirect_swetr0_weather_t(150,18d6,10d0,22d0,1.4d0,2d0,0d0)
  r%site=pmdirect_swetr0_site_t(52d0,7d0,2d0,2d0,.25d0,.5d0,1d0,100d0)
  r%canopy=pmdirect_swetr0_canopy_t(.true.,2d0,.4d0,0d0,.23d0,70d0,0d0,1d0,.false.,0d0)
  r%duration_days=.01d0;r%temperature_range=[0d0,80d0]
  r%actual_root_water_owned=.true.;r%caloric_range_available=.true.;r%dry_massless_domain_declared=.true.
  select case(k)
  case(4);r%canopy%vegetation_cover_fraction=.15d0
  case(5);r%canopy%vegetation_cover_fraction=.85d0
  case(9);r%actual_root_water_owned=.false.
  case(10);r%other_canopy_heat_or_storage_active=.true.
  case(11);r%skin%bare_massless_domain_declared=.true.
  case(12);r%root_withdrawal(1)=.01d0
  case(13);r%transpiration=.00025d0
  case(14);r%temperature_range=[0d0,5d0]
  case(15);r%caloric_range_available=.false.
  case(16);r%weather%day_of_year=0
  case(17);r%skin%rain=.001d0
  case(18);r%root_withdrawal(1)=-.00001d0
  case(19);r%soil%water1(1)=r%soil%water1(1)+.01d0
  end select
 end subroutine
 function bits(x)result(v)
  real(real64),intent(in)::x(:)
  integer(int64),allocatable::v(:)
  v=transfer(x,[0_int64],size(x))
 end function
 subroutine append(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),allocatable,intent(in)::x(:)
  if(allocated(x))then
   v=[v,1_int64,int(size(x),int64),bits(x)]
  else
   v=[v,0_int64]
  endif
 end subroutine
 function capture_soil(q)result(v)
  type(soil_energy08_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_soil_contract), &
   merge(1_int64,0_int64,q%full_swap_energy_complete),merge(1_int64,0_int64,q%top_temperature_constrained), &
   bits([q%top_reaction_energy,q%storage_change,q%external_energy,q%residual])]
  call append(v,q%temperature);call append(v,q%conductive_energy);call append(v,q%water_energy);call append(v,q%gas_energy)
  call append(v,q%cell_storage_change);call append(v,q%cell_external_energy);call append(v,q%cell_residual)
 end function
 function capture_result(q)result(v)
  type(soil_canopy20_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),int(q%soil_status,int64),int(q%leaf_status,int64),merge(1_int64,0_int64,q%produced), &
   merge(1_int64,0_int64,q%complete_for_declared_soil_skin_leaf),merge(1_int64,0_int64,q%full_swap_energy_complete), &
   merge(1_int64,0_int64,q%soil_trial_produced),merge(1_int64,0_int64,q%leaf_trial_attempted),capture_soil(q%soil), &
   int(q%leaf%status,int64),merge(1_int64,0_int64,q%leaf%produced),merge(1_int64,0_int64,q%leaf%complete_for_declared_leaf), &
   merge(1_int64,0_int64,q%leaf%whole_crop_energy_complete),merge(1_int64,0_int64,q%leaf%full_swap_energy_complete), &
   bits([q%leaf%leaf_temperature,q%leaf%root_energy,q%leaf%air_energy,q%leaf%vapor_energy,q%leaf%mass_residual,q%leaf%energy_residual]), &
   bits([q%skin_temperature,q%raw_net,q%net,q%contact,q%air_temperature,q%soil_storage_change,q%external_except_root, &
    q%root_internal_energy,q%skin_air_energy,q%skin_vapor_energy,q%rain_energy,q%runoff_energy,q%combined_residual])]
 end function
 function capture_input(q)result(v)
  type(soil_canopy20_request_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[bits([q%soil%material%theta_sat,q%soil%material%solid_heat_capacity_j_cm3_k,q%soil%material%liquid_heat_capacity_j_cm3_k, &
    q%soil%material%gas_heat_capacity_j_cm3_k,q%soil%material%reference_temperature_c]), &
   merge(1_int64,0_int64,q%soil%material%initialized),bits([q%soil%water_boundary_t,q%soil%gas_boundary_t, &
    q%soil%heat_into,q%soil%contact,q%soil%contact_t]),merge(1_int64,0_int64,q%soil%water_boundary_available), &
   merge(1_int64,0_int64,q%soil%gas_boundary_available),merge(1_int64,0_int64,q%soil%heat_available), &
   merge(1_int64,0_int64,q%soil%contact_available),merge(1_int64,0_int64,q%soil%phase_change_active), &
   merge(1_int64,0_int64,q%soil%vapor_active),merge(1_int64,0_int64,q%soil%snow_active), &
   merge(1_int64,0_int64,q%soil%macro_active),merge(1_int64,0_int64,q%soil%mechanical_active), &
   merge(1_int64,0_int64,q%soil%water_source_available),merge(1_int64,0_int64,q%soil%gas_source_available), &
   bits([q%skin%radiation,q%skin%air_contact,q%skin%air_temperature,q%skin%soil_contact,q%skin%rain,q%skin%rain_temperature,q%skin%evaporation,q%skin%runoff]), &
   merge(1_int64,0_int64,q%skin%forcing_available),merge(1_int64,0_int64,q%skin%rain_temperature_available), &
   merge(1_int64,0_int64,q%skin%actual_water_fluxes),merge(1_int64,0_int64,q%skin%bare_massless_domain_declared), &
   transfer(q%weather,[0_int64],storage_size(q%weather)/64),transfer(q%site,[0_int64],storage_size(q%site)/64), &
   transfer(q%canopy,[0_int64],storage_size(q%canopy)/64),bits([q%transpiration,q%duration_days,q%temperature_range]), &
   merge(1_int64,0_int64,q%actual_root_water_owned),merge(1_int64,0_int64,q%caloric_range_available), &
   merge(1_int64,0_int64,q%dry_massless_domain_declared),merge(1_int64,0_int64,q%other_canopy_heat_or_storage_active)]
  call append(v,q%soil%dz);call append(v,q%soil%water0);call append(v,q%soil%water1);call append(v,q%soil%temperature0)
  call append(v,q%soil%conductance);call append(v,q%soil%water_face);call append(v,q%soil%gas_face)
  call append(v,q%soil%water_in);call append(v,q%soil%water_out);call append(v,q%soil%gas_in);call append(v,q%soil%gas_out)
  call append(v,q%soil%water_source_t);call append(v,q%soil%gas_source_t);call append(v,q%root_withdrawal)
 end function
end program
