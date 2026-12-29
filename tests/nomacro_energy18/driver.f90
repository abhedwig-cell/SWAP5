program driver
 use iso_fortran_env,only:real64
 use mod_snow_process
 use mod_snow_phase_energy18
 use mod_phase_energy13,only:PE_PURE_CONDUCTION,PE_LEGACY_APPARENT
 implicit none
 type(snow_parameters_t)::p
 type(snow_state_t)::s,default_s
 type(snow_forcing_t)::f
 type(snow_caloric18_inputs_t)::c
 type(snow_phase_energy18_result_t)::out,direct,retry
 type(snow_flux_result_t)::default_f
 type(snow_diagnostics_t)::default_d
 real(real64)::t0,t1
 integer::i
 character(len=:),allocatable::before,after,baseline
 call fixture(1);call evaluate_snow_phase_energy18(p,s,f,t0,t1,c,direct)
 if(.not.direct%admissible)error stop 'VALID_DIRECT_CONTROL_FAILED'
 baseline=capture_result(direct)
 do i=1,18
   call fixture(i);before=capture_input()
   call evaluate_snow_reference_call(p,s,f,t0,t1,default_s,default_f,default_d)
   call evaluate_snow_phase_energy18(p,s,f,t0,t1,c,out)
   after=capture_input();if(before/=after)error stop 'FULL_INPUT_BYTES_CHANGED'
   if(capture_snow(default_s,default_f,default_d)/= &
      capture_snow(out%observed_state,out%observed_fluxes,out%observed_diagnostics)) &
      error stop 'NEW_QUERY_CHANGED_DEFAULT_OUTPUT'
   if(out%admissible.neqv.any(i==[1,6,7,8,9,10,11]))error stop 'UNEXPECTED_ADMISSIBILITY'
   if(out%candidate_available.neqv.out%admissible)error stop 'UNACCEPTED_CANDIDATE_PUBLISHED'
   if(out%phase_equilibrium_qualified.or.out%whole_swap_energy_qualified.or. &
      out%energy%phase_equilibrium_qualified.or.out%energy%whole_swap_energy_qualified) &
      error stop 'UNQUALIFIED_SCOPE_PROMOTED'
   if(.not.out%candidate_available)then
      if(out%candidate_state%snow_water_storage/=0d0.or.out%candidate_state%liquid_water_storage/=0d0) &
        error stop 'REFUSAL_COMMITTED_CANDIDATE'
   endif
   write(*,*)'OBS',i,out%status,out%evaluated,out%admissible,out%candidate_available,out%phase%status,out%phase%available
   write(*,'(*(es26.17e3,1x))')out%phase%ice0_cm,out%phase%ice1_cm,out%phase%liquid0_cm, &
     out%phase%liquid1_cm,out%phase%ice_melt_cm,out%phase%liquid_drainage_cm,out%phase%liquid_export_cm, &
     out%phase%sublimation_cm,out%phase%snowfall_cm,out%phase%rain_cm,out%phase%original_isothermal_temperature_c
   write(*,'(*(es26.17e3,1x))')c%kg_m2_per_cm,c%snow_donor_temperature_c,c%rain_donor_temperature_c, &
     c%external_heat_j_m2,c%conduction_j_m2,c%cp(3)
   if(out%energy%evaluated)write(*,'(*(es26.17e3,1x))')out%energy%u0,out%energy%u1,out%energy%net_energy, &
     out%energy%energy_residual,out%energy%water_column,out%energy%mass_residual
   call fixture(1);before=capture_input()
   call evaluate_snow_phase_energy18(p,s,f,t0,t1,c,retry)
   if(before/=capture_input().or.baseline/=capture_result(retry))error stop 'POST_REFUSAL_DIRECT_RETRY_CHANGED'
 enddo
 write(*,*)'CURRENT_SNOW_QUERY_CALORIC_INPUT_INVARIANCE_AND_RETRY_PASS'
contains
 subroutine fixture(k)
   integer,intent(in)::k
   p=snow_parameters_t();s=snow_state_t();f=snow_forcing_t();c=snow_caloric18_inputs_t();t0=0d0;t1=1d0
   p%melt_coefficient=1d0/32d0;s%snow_water_storage=2d0;s%liquid_water_storage=.125d0
   f%snowfall_input=.125d0;f%rain_on_snow_input=.125d0;f%mean_air_temperature=2d0
   f%potential_soil_evaporation=1d0/64d0;f%reduced_soil_evaporation=.1d0;f%ponding_evaporation=.2d0
   c%kg_m2_per_cm=10d0;c%cp=[4180d0,1819d0,2100d0];c%href=[0d0,2501000d0,-333580d0]
   c%tmin=-50d0;c%tmax=50d0;c%properties_available=.true.;c%depth_mass_conversion_available=.true.
   c%properties_owner='EXPLICIT_CONTROL_CP_ICE_2100_NOT_HISTORICAL_MEASUREMENT'
   c%conduction_owner='EXPLICIT_ZERO_PURE_CONDUCTION_CONTROL';c%conduction_role=PE_PURE_CONDUCTION
   c%snow_donor_known=.true.;c%rain_donor_known=.true.;c%rain_donor_temperature_c=2d0
   c%conduction_known=.true.;c%external_heat_known=.true.;c%external_heat_j_m2=651390.625d0
   select case(k)
   case(2);c%external_heat_j_m2=c%external_heat_j_m2+1d0
   case(3);c%external_heat_known=.false.
   case(4)
     s%snow_water_storage=.125d0;s%liquid_water_storage=0d0;f%snowfall_input=0d0;f%rain_on_snow_input=0d0
     f%mean_air_temperature=20d0;p%melt_coefficient=.1d0
   case(5)
     s%snow_water_storage=1d-7;s%liquid_water_storage=0d0;f%soil_surface_temperature=1d0
   case(6:11)
     s%snow_water_storage=1d0;s%liquid_water_storage=0d0;f%snowfall_input=0d0;f%rain_on_snow_input=0d0
     f%potential_soil_evaporation=0d0;c%external_heat_j_m2=208487.5d0
     if(k>=7)then
       f%mean_air_temperature=0d0;p%melt_coefficient=0d0;c%external_heat_j_m2=0d0
     endif
     if(k==7)then
       s%snow_water_storage=2d0;s%liquid_water_storage=.125d0;f%rain_on_snow_input=.125d0
       c%rain_donor_temperature_c=0d0
     endif
     if(k==8)f%snowfall_input=.125d0
     if(k==9.or.k==10)then
       f%potential_soil_evaporation=1d0/64d0
       if(k==9)c%external_heat_j_m2=442903.125d0
       if(k==10)p%suppress_sublimation=1
     endif
     if(k==11)then
       s%snow_water_storage=0d0;f%snowfall_input=.125d0;f%soil_surface_temperature=1d0
       c%external_heat_j_m2=416975d0
     endif
   case(12);c%rain_donor_known=.false.
   case(13);c%snow_donor_known=.false.
   case(14);c%conduction_role=PE_LEGACY_APPARENT
   case(15);c%cp(3)=0d0
   case(16);c%href(3)=0d0
   case(17);c%depth_mass_conversion_available=.false.
   case(18);t1=.5d0
   end select
 end subroutine
 function capture_input()result(bytes)
   character(len=:),allocatable::bytes
   integer::u,n
   open(newunit=u,status='scratch',access='stream',form='unformatted',action='readwrite')
   write(u)p%suppress_sublimation,p%melt_coefficient,s%snow_water_storage,s%liquid_water_storage
   write(u)f%snowfall_input,f%rain_on_snow_input,f%soil_surface_temperature,f%mean_air_temperature, &
     f%potential_soil_evaporation,f%reduced_soil_evaporation,f%ponding_evaporation,t0,t1
   write(u)c%kg_m2_per_cm,c%cp,c%href,c%tref,c%tmin,c%tmax,c%properties_available, &
     c%depth_mass_conversion_available,c%properties_owner,c%conduction_owner,c%conduction_role, &
     c%snow_donor_temperature_c,c%rain_donor_temperature_c,c%snow_donor_known,c%rain_donor_known, &
     c%conduction_j_m2,c%external_heat_j_m2,c%conduction_known,c%external_heat_known
   inquire(unit=u,size=n);allocate(character(len=n)::bytes);read(u,pos=1)bytes;close(u)
 end function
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
 function capture_result(r)result(bytes)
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
