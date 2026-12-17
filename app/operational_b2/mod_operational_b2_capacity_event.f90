! Instantaneous APP composition only. No time, atmosphere, soil solve or commit.
module mod_operational_b2_capacity_event
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_canopy_capacity_release
 use mod_b2_surface_phase_pool
 use mod_pure_water_phase31,only:trial_pure_water31,pure_water31_result_t,PW31_PRIOR
 use mod_phase_energy13,only:observe_specific_enthalpy_phase_energy13, &
   PE_OK,PE_MASS_LIMIT,PE_ENERGY_LIMIT,phase_energy13_request_t
 implicit none
 private
 type,public::operational_capacity_event_t
  logical::produced=.false.,changed=.false.
  integer::status=1
  type(b2_canopy_capacity_release_t)::release
  type(b2_phase_pool_result_t)::ground
  type(b2_phase_pool_forcing_t)::ground_forcing
  real(real64)::Pond_add_mm=0,mass_defect_mm=0,energy_defect_j_m2=0
 end type
 public::trial_operational_capacity_event
contains
 subroutine trial_operational_capacity_event(p,canopy_base,ground_base,new_capacity_mm,result)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::canopy_base,ground_base
  real(real64),intent(in)::new_capacity_mm
  type(operational_capacity_event_t),intent(out)::result
  type(operational_capacity_event_t)::v
  type(b2_phase_pool_parameters_t)::local_p
  type(pure_water31_result_t)::check
  type(phase_energy13_request_t)::caloric
  real(real128)::m0,m1,e0,e1,hl
  integer::status
  result=operational_capacity_event_t()
  call trial_b2_canopy_capacity_release(p,canopy_base,new_capacity_mm,v%release)
  if(.not.v%release%produced)return
  if(.not.all(ieee_is_finite([ground_base%water%liquid,ground_base%water%ice, &
    ground_base%water%temperature,ground_base%snow_ice])))return
  if(min(ground_base%water%liquid,ground_base%water%ice,ground_base%snow_ice)<0)return
  if(ground_base%snow_ice>ground_base%water%ice)return
  if(ground_base%water%temperature<p%phase%tmin.or.ground_base%water%temperature>p%phase%tmax)return
  if(ground_base%water%temperature<0.and.ground_base%water%liquid/=0)return
  if(ground_base%water%temperature>0.and.ground_base%water%ice/=0)return
  call trial_pure_water31(p%phase,ground_base%water,0d0,.true.,check)
  if(ground_base%water%liquid+ground_base%water%ice>0)then
   if(.not.check%candidate_available)return
  else
   if(check%status/=PW31_PRIOR)return
  endif
  v%ground%candidate=ground_base
  if(.not.v%release%released)then
   ! Validation never substitutes a PW31 equilibrium candidate on a no-op.
   ! No fresh ground ledger is claimed: only the top-level no-op is produced.
   v%status=0;v%produced=.true.;result=v;return
  endif
  v%ground_forcing%material_liquid_in=v%release%liquid_mm
  v%ground_forcing%material_ice_in=v%release%ice_mm-v%release%snow_ice_mm
  v%ground_forcing%snow=v%release%snow_ice_mm
  v%ground_forcing%material_liquid_c=v%release%temperature_c
  v%ground_forcing%material_ice_c=v%release%temperature_c
  v%ground_forcing%snow_c=v%release%temperature_c
  local_p=p;local_p%pond_capacity=0
  call trial_b2_surface_phase_pool(local_p,ground_base,v%ground_forcing,v%ground)
  result%status=2
  if(.not.v%ground%produced)return
  v%Pond_add_mm=v%ground%runoff ! Internal transfer to legacy pond, NOT exterior runoff.
  m0=mass(canopy_base)+mass(ground_base)
  m1=mass(v%release%candidate)+mass(v%ground%candidate)+real(v%Pond_add_mm,real128)
  call initialize_b2_pool_caloric(caloric,p)
  e0=energy(canopy_base,status)
  if(status/=PE_OK)return
  e0=e0+energy(ground_base,status)
  if(status/=PE_OK)return
  e1=energy(v%release%candidate,status)
  if(status/=PE_OK)return
  e1=e1+energy(v%ground%candidate,status)
  if(status/=PE_OK)return
  call observe_specific_enthalpy_phase_energy13(caloric,1,v%ground%candidate%water%temperature,.true.,hl,status)
  if(status/=PE_OK)return
  e1=e1+real(v%Pond_add_mm,real128)*hl
  v%mass_defect_mm=real(m1-m0,real64);v%energy_defect_j_m2=real(e1-e0,real64)
  result%status=3
  if(.not.all(ieee_is_finite([v%mass_defect_mm,v%energy_defect_j_m2])))return
  if(abs(m1-m0)>real(PE_MASS_LIMIT,real128).or.abs(e1-e0)>real(PE_ENERGY_LIMIT,real128))return
  v%status=0;v%changed=.true.;v%produced=.true.;result=v
 contains
  real(real128) function mass(s)
   type(b2_phase_pool_state_t),intent(in)::s
   mass=real(s%water%liquid,real128)+real(s%water%ice,real128)
  end function
  real(real128) function energy(s,status)result(e)
   type(b2_phase_pool_state_t),intent(in)::s
   integer,intent(out)::status
   real(real128)::hliq,hice
   e=0
   call observe_specific_enthalpy_phase_energy13(caloric,1,s%water%temperature,.true.,hliq,status)
   if(status/=PE_OK)return
   call observe_specific_enthalpy_phase_energy13(caloric,3,s%water%temperature,.true.,hice,status)
   if(status/=PE_OK)return
   e=real(s%water%liquid,real128)*hliq+real(s%water%ice,real128)*hice
  end function
 end subroutine
end module
