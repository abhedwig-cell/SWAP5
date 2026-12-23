program driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_linear_mixture_sensible_storage
 use mod_snow_process
 use mod_snow_phase_energy18
 use mod_soil_snow_energy27
 implicit none
 type(soil_snow27_request_t)::r
 type(soil_snow27_result_t)::o,direct,retry
 character(len=:),allocatable::before,baseline
 integer::k,i
 call fixture(1);call trial_soil_snow27(r,direct)
 if(.not.direct%candidate_available)error stop 'DIRECT_JOIN_FAILED'
 baseline=capture_result(direct)
 do k=1,37
  call fixture(k);before=capture_input()
  call trial_soil_snow27(r,o)
  if(capture_input()/=before)error stop 'FULL_INPUT_CHANGED'
  if(o%candidate_available.neqv.any(k==[1,30,31,32,33]))error stop 'UNEXPECTED_CANDIDATE'
  if(o%whole_swap_energy_qualified.or.o%phase_equilibrium_qualified)error stop 'GLOBAL_PROMOTION'
  if(.not.o%candidate_available)then
   if(allocated(o%candidate_temperature))error stop 'REJECTED_TEMPERATURE_PUBLISHED'
   if(o%candidate_snow%snow_water_storage/=0d0.or.o%candidate_snow%liquid_water_storage/=0d0) &
    error stop 'REJECTED_SNOW_PUBLISHED'
  endif
  write(*,*)'CASE',k,o%status,o%candidate_available,o%evaluated
  if(o%candidate_available)then
   write(*,'(a,*(1x,es26.17e3))')'ENERGY',o%soil_u0,o%soil_u1,o%snow_u0,o%snow_u1, &
    o%soil_external,o%snow_external,o%residual,o%contact_into_soil,o%contact_conversion_roundoff
   write(*,'(a,*(1x,es26.17e3))')'SNOW',r%snow_prior%snow_water_storage,r%snow_prior%liquid_water_storage, &
    o%candidate_snow%snow_water_storage,o%candidate_snow%liquid_water_storage, &
    o%observed_snow%phase%ice_melt_cm,o%observed_snow%phase%liquid_export_cm, &
    r%caloric%external_heat_j_m2,r%contact_j_cm2_k,o%observed_snow%phase%sublimation_cm, &
    o%observed_snow%phase%snowfall_cm,o%observed_snow%phase%rain_cm, &
    r%caloric%snow_donor_temperature_c,r%caloric%rain_donor_temperature_c,r%caloric%cp(3)
   do i=1,size(r%soil%material)
    write(*,'(a,1x,i0,*(1x,es26.17e3))')'SOIL',i,r%soil%dz(i), &
     r%soil%material(i)%theta_sat,r%soil%material(i)%solid_heat_capacity_j_cm3_k, &
     r%soil%material(i)%liquid_heat_capacity_j_cm3_k,r%soil%material(i)%gas_heat_capacity_j_cm3_k, &
     r%soil%water0(i),r%soil%water1(i),r%soil%temperature0(i),o%candidate_temperature(i), &
     r%soil%gas_out(i),r%soil%water_face(i),r%soil%water_face(i+1)
   enddo
   write(*,'(a,*(1x,es26.17e3))')'CONDUCTANCE',r%soil%conductance
   write(*,*)'ENDCASE'
  endif
  call fixture(1);before=capture_input()
  call trial_soil_snow27(r,retry)
  if(before/=capture_input().or.baseline/=capture_result(retry))error stop 'VALID_RETRY_CHANGED'
 enddo
 write(*,*)'SOIL_SNOW27_INPUT_INVARIANCE_AND_REAL_PRODUCTION_RETRY_PASS'
contains
 subroutine fixture(k)
  integer,intent(in)::k
  integer::i,status,n
  type(snow_state_t)::snow_state
  type(snow_flux_result_t)::snow_flux
  type(snow_diagnostics_t)::snow_diag
  type(snow_phase_observation18_t)::snow_phase
  real(real64)::g,c0,c1,net
  r=soil_snow27_request_t();n=1;if(k==30.or.k==33)n=2
  allocate(r%soil%material(n),r%soil%dz(n),r%soil%water0(n),r%soil%water1(n), &
   r%soil%temperature0(n),r%soil%conductance(n-1),r%soil%water_face(n+1),r%soil%gas_face(n+1), &
   r%soil%water_in(n),r%soil%water_out(n),r%soil%gas_in(n),r%soil%gas_out(n), &
   r%soil%water_source_t(n),r%soil%gas_source_t(n),r%soil%water_source_available(n),r%soil%gas_source_available(n))
  do i=1,n
   call initialize_linear_mixture_sensible_storage_parameters(.5d0,1d0,4.18d0,.001212d0,0d0,r%soil%material(i),status)
   if(status/=0)error stop 'BAD_MATERIAL_FIXTURE'
  enddo
  r%soil%dz=1d0;r%soil%water0=.25d0;r%soil%water1=.3125d0
  r%soil%conductance=.25d0;r%soil%water_face=0d0;r%soil%water_face(1)=.0625d0
  r%soil%gas_face=0d0;r%soil%water_in=0d0;r%soil%water_out=0d0
  r%soil%gas_in=0d0;r%soil%gas_out=.0625d0
  r%soil%water_source_t=0d0;r%soil%gas_source_t=0d0
  r%soil%water_source_available=.false.;r%soil%gas_source_available=.false.
  r%soil%water_boundary_available=.true.;r%soil%gas_boundary_available=.true.
  r%soil%heat_available=.true.
  ! Manufactured analytical control: atmospheric heat is fixed to zero first.
  ! Initial soil stock supplies a prescribed 20.84875 J/cm2 melting demand.
  ! Neither fixture nor production takes a heat source from a computed residual.
  g=20.84875d0;c0=1d0+4.18d0*.25d0+.001212d0*.25d0
  c1=1d0+4.18d0*.3125d0+.001212d0*.1875d0
  r%soil%temperature0=(c1+.001212d0*.0625d0+g)/c0
  r%contact_j_cm2_k=g;r%contact_known=.true.;r%contact_owner='MANUFACTURED_ANALYTICAL_CONTACT_NOT_FIELD_DATA'
  r%atmospheric_heat_owner='EXPLICIT_CONTROL_ATMOSPHERIC_HEAT_NOT_MEASURED_OR_RESIDUAL_DERIVED'
  r%t0=0d0;r%t1=1d0
  r%snow_parameters%melt_coefficient=1d0/32d0
  r%snow_prior%snow_water_storage=1d0;r%snow_forcing%mean_air_temperature=2d0
  r%caloric%kg_m2_per_cm=10d0;r%caloric%cp=[4180d0,1819d0,2100d0]
  r%caloric%href=[0d0,2501000d0,-333580d0];r%caloric%tmin=-50d0;r%caloric%tmax=50d0
  r%caloric%properties_available=.true.;r%caloric%depth_mass_conversion_available=.true.
  r%caloric%properties_owner='SUPPLIED_CONTROL_CP_ICE_2100_NOT_HISTORICAL'
  r%caloric%external_heat_known=.true.;r%caloric%external_heat_j_m2=0d0
  select case(k)
  case(2);r%caloric%external_heat_j_m2=1d0
  case(3);r%caloric%external_heat_known=.false.
  case(4);r%contact_known=.false.
  case(5);r%soil%heat_into(1)=1d0
  case(6);r%soil%contact(1)=1d0
  case(7);r%caloric%conduction_known(2)=.true.
  case(8);r%soil%water_face(1)=0d0
  case(9);r%soil%gas_face(1)=1d0
  case(10);r%soil%water1=.3d0
  case(11);r%soil%gas_out=0d0
  case(12);r%snow_parameters%melt_coefficient=2d0
  case(13)
   r%snow_prior%snow_water_storage=1d-7;r%snow_forcing%snowfall_input=.125d0
   r%snow_forcing%soil_surface_temperature=1d0
  case(14);r%t1=.5d0
  case(15);r%snow_prior%liquid_water_storage=2d0
  case(16);r%caloric%cp(3)=0d0
  case(17);r%soil%vapor_active=.true.
  case(18);r%soil%material(1)%reference_temperature_c=1d0
  case(19);r%soil%water_boundary_available(1)=.false.
  case(20);r%soil%water_boundary_t(1)=1d0
  case(21);r%contact_j_cm2_k=-1d0
  case(22);r%contact_j_cm2_k=ieee_value(0d0,ieee_quiet_nan)
  case(23);deallocate(r%soil%water_face)
  case(24);deallocate(r%soil%water_face);allocate(r%soil%water_face(1));r%soil%water_face=0d0
  case(25);r%soil%heat_available(1)=.false.
  case(26);r%caloric%external_heat_j_m2=ieee_value(0d0,ieee_quiet_nan)
  case(27);r%soil%snow_active=.true.
  case(28);r%caloric%conduction_role=1
  case(29);r%caloric%kg_m2_per_cm=1d0
  case(30)
   r%soil%water1=r%soil%water0;r%soil%water_face=0d0;r%soil%gas_out=0d0
   r%soil%temperature0=1d0;r%contact_j_cm2_k=0d0;r%snow_parameters%melt_coefficient=0d0
  case(31,32,34:36)
   ! Literal supplied E18 caloric control heat, not recomputed from trial outputs.
   r%snow_prior%snow_water_storage=2d0;r%snow_prior%liquid_water_storage=.125d0
   r%snow_forcing%snowfall_input=.125d0;r%snow_forcing%rain_on_snow_input=.125d0
   r%snow_forcing%potential_soil_evaporation=1d0/64d0
   r%caloric%snow_donor_known=.true.;r%caloric%rain_donor_known=.true.
   r%caloric%rain_donor_temperature_c=2d0;r%caloric%external_heat_j_m2=651390.625d0
   r%contact_j_cm2_k=0d0;r%soil%temperature0=0d0
   if(k==32)then
    r%snow_forcing%snowfall_input=0d0;r%snow_forcing%mean_air_temperature=0d0
    r%snow_parameters%melt_coefficient=0d0;r%snow_forcing%potential_soil_evaporation=0d0
    r%caloric%rain_donor_temperature_c=0d0;r%caloric%external_heat_j_m2=0d0
   endif
   call evaluate_snow_phase_reference_call(r%snow_parameters,r%snow_prior,r%snow_forcing,r%t0,r%t1, &
    snow_state,snow_flux,snow_diag,snow_phase)
   if(.not.snow_phase%available)error stop 'INVALID_SOURCE_WATER_PACKET_FIXTURE'
   r%soil%water_face(1)=snow_phase%liquid_export_cm
   r%soil%water1=r%soil%water0+snow_phase%liquid_export_cm
   r%soil%gas_out=snow_phase%liquid_export_cm
   if(k==34)r%caloric%rain_donor_known=.false.
   if(k==35)r%caloric%snow_donor_known=.false.
   if(k==36)r%caloric%external_heat_j_m2=0d0
  case(33)
   ! Two heterogeneous layers, internal up-conduction and down-water transport.
   call initialize_linear_mixture_sensible_storage_parameters(.6d0,2d0,4.18d0,.001212d0,0d0,r%soil%material(2),status)
   if(status/=0)error stop 'BAD_SECOND_MATERIAL'
   r%soil%water_face=[.0625d0,.03125d0,.015625d0]
   r%soil%water1=[.28125d0,.265625d0];r%soil%gas_out=[.03125d0,.015625d0]
   c1=1d0+4.18d0*.28125d0+.001212d0*(.5d0-.28125d0)
   net=-g+.25d0-4.18d0*.03125d0-.001212d0*.03125d0
   r%soil%temperature0(1)=(c1-net)/c0
   c0=2d0+4.18d0*.25d0+.001212d0*(.6d0-.25d0)
   c1=2d0+4.18d0*.265625d0+.001212d0*(.6d0-.265625d0)
   net=-.25d0+4.18d0*.03125d0-4.18d0*.015625d0*2d0-.001212d0*.015625d0*2d0
   r%soil%temperature0(2)=(c1*2d0-net)/c0
  case(37);r%atmospheric_heat_owner=''
  end select
 end subroutine

 function capture_input()result(bytes)
  character(len=:),allocatable::bytes
  integer::u,n,i
  open(newunit=u,status='scratch',access='stream',form='unformatted',action='readwrite')
  write(u)r%snow_parameters,r%snow_prior,r%snow_forcing,r%caloric,r%t0,r%t1, &
   r%contact_j_cm2_k,r%contact_known,r%contact_owner,r%atmospheric_heat_owner
  write(u)allocated(r%soil%material)
  if(allocated(r%soil%material))then
   write(u)size(r%soil%material)
   do i=1,size(r%soil%material)
    write(u)r%soil%material(i)%theta_sat,r%soil%material(i)%solid_heat_capacity_j_cm3_k, &
     r%soil%material(i)%liquid_heat_capacity_j_cm3_k,r%soil%material(i)%gas_heat_capacity_j_cm3_k, &
     r%soil%material(i)%reference_temperature_c,r%soil%material(i)%initialized
   enddo
  endif
  call ar(u,r%soil%dz);call ar(u,r%soil%water0);call ar(u,r%soil%water1);call ar(u,r%soil%temperature0)
  call ar(u,r%soil%conductance);call ar(u,r%soil%water_face);call ar(u,r%soil%gas_face)
  call ar(u,r%soil%water_in);call ar(u,r%soil%water_out);call ar(u,r%soil%gas_in);call ar(u,r%soil%gas_out)
  call ar(u,r%soil%water_source_t);call ar(u,r%soil%gas_source_t)
  call al(u,r%soil%water_source_available);call al(u,r%soil%gas_source_available)
  write(u)r%soil%water_boundary_t,r%soil%gas_boundary_t,r%soil%water_boundary_available, &
   r%soil%gas_boundary_available,r%soil%heat_into,r%soil%contact,r%soil%contact_t, &
   r%soil%heat_available,r%soil%contact_available,r%soil%phase_change_active,r%soil%vapor_active, &
   r%soil%snow_active,r%soil%macro_active,r%soil%mechanical_active
  inquire(unit=u,size=n);allocate(character(len=n)::bytes);read(u,pos=1)bytes;close(u)
 end function
 subroutine ar(u,a)
  integer,intent(in)::u
  real(real64),allocatable,intent(in)::a(:)
  write(u)allocated(a)
  if(allocated(a))write(u)size(a),a
 end subroutine
 subroutine al(u,a)
  integer,intent(in)::u
  logical,allocatable,intent(in)::a(:)
  write(u)allocated(a)
  if(allocated(a))write(u)size(a),a
 end subroutine
 function capture_result(o)result(bytes)
  type(soil_snow27_result_t),intent(in)::o
  character(len=:),allocatable::bytes
  integer::u,n
  if(.not.o%candidate_available)error stop 'INVALID_RETRY'
  open(newunit=u,status='scratch',access='stream',form='unformatted',action='readwrite')
  write(u)o%status,o%candidate_available,o%evaluated,o%whole_swap_energy_qualified,o%phase_equilibrium_qualified
  write(u)o%candidate_snow,o%soil_u0,o%soil_u1,o%snow_u0,o%snow_u1,o%soil_external,o%snow_external, &
   o%residual,o%contact_into_soil,o%contact_conversion_roundoff
  call ar(u,o%candidate_temperature)
  write(u)o%observed_soil%status,o%observed_soil%produced,o%observed_soil%complete_for_soil_contract, &
   o%observed_soil%full_swap_energy_complete,o%observed_soil%top_temperature_constrained, &
   o%observed_soil%top_reaction_energy,o%observed_soil%storage_change,o%observed_soil%external_energy,o%observed_soil%residual
  call ar(u,o%observed_soil%temperature);call ar(u,o%observed_soil%conductive_energy)
  call ar(u,o%observed_soil%water_energy);call ar(u,o%observed_soil%gas_energy)
  call ar(u,o%observed_soil%cell_storage_change);call ar(u,o%observed_soil%cell_external_energy)
  call ar(u,o%observed_soil%cell_residual)
  write(u)snow_capture_result(o%observed_snow)
  inquire(unit=u,size=n);allocate(character(len=n)::bytes);read(u,pos=1)bytes;close(u)
 end function
 ! The following two semantic serializers are literal E18 qualification helpers,
 ! except that capture_result is named snow_capture_result to avoid collision.
 ! Their source is checked independently by run.py before compilation.
 function capture_snow(state,flux,diag)result(bytes)
   type(snow_state_t),intent(in)::state
   type(snow_flux_result_t),intent(in)::flux
   type(snow_diagnostics_t),intent(in)::diag
   character(len=:),allocatable::bytes
   integer::u,n
   open(newunit=u,status='scratch',access='stream',form='unformatted',action='readwrite')
   write(u)state%snow_water_storage,state%liquid_water_storage,flux%melt,flux%sublimation, &
     flux%potential_soil_evaporation,flux%reduced_soil_evaporation,flux%ponding_evaporation
   write(u)diag%status,diag%snow_deficit_clamped,diag%mass%available,diag%mass%storage_start, &
     diag%mass%storage_end,diag%mass%storage_change,diag%mass%snowfall_external_in,diag%mass%rain_external_in, &
     diag%mass%sublimation_external_out,diag%mass%melt_internal_transfer,diag%mass%unrounded_residual
   inquire(unit=u,size=n);allocate(character(len=n)::bytes);read(u,pos=1)bytes;close(u)
 end function
 function snow_capture_result(r)result(bytes)
   type(snow_phase_energy18_result_t),intent(in)::r
   character(len=:),allocatable::bytes
   integer::u,n
   if(.not.r%admissible.or..not.r%energy%evaluated)error stop 'INVALID_RETRY_RESULT'
   open(newunit=u,status='scratch',access='stream',form='unformatted',action='readwrite')
   write(u)r%status,r%evaluated,r%admissible,r%candidate_available,r%phase_equilibrium_qualified, &
     r%whole_swap_energy_qualified,r%phase%status,r%phase%available,r%phase%deficit_clipped,r%phase%warm_soil_bypass
   write(u)r%candidate_state%snow_water_storage,r%candidate_state%liquid_water_storage
   write(u)capture_snow(r%observed_state,r%observed_fluxes,r%observed_diagnostics)
   write(u)r%phase%total0_cm,r%phase%total1_cm,r%phase%liquid0_cm,r%phase%liquid1_cm, &
     r%phase%ice0_cm,r%phase%ice1_cm,r%phase%ice_melt_cm,r%phase%liquid_drainage_cm, &
     r%phase%liquid_export_cm,r%phase%sublimation_cm,r%phase%snowfall_cm,r%phase%rain_cm, &
     r%phase%degree_day_potential_melt_cm,r%phase%rain_potential_melt_cm,r%phase%original_isothermal_temperature_c, &
     r%phase%ice_mass_residual_cm,r%phase%liquid_mass_residual_cm
   write(u)r%energy%status,r%energy%evaluated,r%energy%admissible,r%energy%phase_equilibrium_qualified, &
     r%energy%whole_swap_energy_qualified,shape(r%energy%mass_residual),shape(r%energy%phase_energy_face), &
     size(r%energy%phase_column),size(r%energy%energy_residual),size(r%energy%u0),size(r%energy%u1),size(r%energy%net_energy)
   write(u)r%energy%mass_residual,r%energy%phase_column,r%energy%energy_residual, &
     r%energy%u0,r%energy%u1,r%energy%phase_energy_face,r%energy%net_energy,r%energy%water_column, &
     r%energy%dry_gas_column,r%energy%energy_column
   inquire(unit=u,size=n);allocate(character(len=n)::bytes);read(u,pos=1)bytes;close(u)
 end function
end program
