! Instantaneous structural-capacity event, independent of interval evaporation.
! A homogeneous fraction of the existing liquid/ice reservoir leaves at its
! ACTUAL INITIAL temperature. No phase conversion, heat, precipitation or state
! commit is supplied here. PW31 validates equilibrium; E13 owns the certificate.
module mod_b2_canopy_capacity_release
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_pure_water_phase31,only:trial_pure_water31,pure_water31_result_t,PW31_PRIOR
 use mod_b2_surface_phase_pool,only:b2_phase_pool_parameters_t,b2_phase_pool_state_t,initialize_b2_pool_caloric
 use mod_phase_energy13
 implicit none
 private
 integer,parameter,public::B2_CAPACITY_OK=0,B2_CAPACITY_INPUT=1,B2_CAPACITY_PHASE=2,B2_CAPACITY_CALORIC=3
 type,public::b2_canopy_capacity_release_t
  logical::produced=.false.,released=.false.
  integer::status=B2_CAPACITY_INPUT,native_status=0
  type(b2_phase_pool_state_t)::candidate
  real(real64)::liquid_mm=0,ice_mm=0,snow_ice_mm=0,temperature_c=0,enthalpy_out_j_m2=0
  type(phase_energy13_request_t)::caloric
  type(phase_energy13_result_t)::ledger
 end type
 public::trial_b2_canopy_capacity_release
contains
 subroutine trial_b2_canopy_capacity_release(parameters,base,new_capacity_mm,out)
  type(b2_phase_pool_parameters_t),intent(in)::parameters
  type(b2_phase_pool_state_t),intent(in)::base
  real(real64),intent(in)::new_capacity_mm
  type(b2_canopy_capacity_release_t),intent(out)::out
  type(b2_canopy_capacity_release_t)::trial
  type(pure_water31_result_t)::validation
  real(real128)::mass,exterior,proportional
  real(real64)::retained_ice,retained_liquid,retained_snow,lower,upper
  integer::status
  out=b2_canopy_capacity_release_t()
  if(.not.all(ieee_is_finite([new_capacity_mm,base%water%liquid,base%water%ice, &
   base%water%temperature,base%snow_ice])))return
  if(min(new_capacity_mm,base%water%liquid,base%water%ice,base%snow_ice)<0)return
  if(base%snow_ice>base%water%ice)return
  mass=real(base%water%liquid,real128)+real(base%water%ice,real128)
  if(mass>real(huge(1d0),real128))return
  call trial_pure_water31(parameters%phase,base%water,0d0,.true.,validation)
  out%native_status=validation%status;out%status=B2_CAPACITY_PHASE
  if(mass>0)then
   if(.not.validation%candidate_available)return
  else
   ! PW31 rejects an empty volume at its prior-mass gate, after validating
   ! properties. Empty states need no fictitious material for validation.
   if(validation%status/=PW31_PRIOR)return
  endif
  trial%candidate=base;trial%temperature_c=base%water%temperature
  trial%native_status=validation%status
  ! Capacity is the same represented water-equivalent sum consumed by the
  ! native interval allocator. Do not invent a release from sub-ULP differences
  ! between that representation and a wider-precision phase sum.
  if(base%water%liquid+base%water%ice>new_capacity_mm)then
   if(new_capacity_mm==0)then
    retained_ice=0;retained_liquid=0;retained_snow=0
   elseif(base%water%ice==0)then
    retained_ice=0;retained_liquid=new_capacity_mm;retained_snow=0
   elseif(base%water%liquid==0)then
    retained_ice=new_capacity_mm;retained_liquid=0
   elseif(base%water%liquid<base%water%ice)then
    ! Preserve the represented minor phase, including subnormal inventories;
    ! form the major phase as the capacity remainder rather than erasing the
    ! minor phase through subtraction of two nearly equal major amounts.
    proportional=real(base%water%liquid,real128)*real(new_capacity_mm,real128)/mass
    lower=max(0d0,new_capacity_mm-base%water%ice)
    upper=min(new_capacity_mm,base%water%liquid)
    retained_liquid=min(upper,max(lower,real(proportional,real64)))
    retained_ice=new_capacity_mm-retained_liquid
    if(retained_ice>base%water%ice)then
     retained_liquid=nearest(retained_liquid,1d0)
     retained_ice=new_capacity_mm-retained_liquid
    endif
   else
    proportional=real(base%water%ice,real128)*real(new_capacity_mm,real128)/mass
    ! Represent the prescribed capacity exactly with two nonnegative phases.
    ! Projection is onto exact inventory constraints, never a mass floor.
    lower=max(0d0,new_capacity_mm-base%water%liquid)
    upper=min(new_capacity_mm,base%water%ice)
    retained_ice=min(upper,max(lower,real(proportional,real64)))
    retained_liquid=new_capacity_mm-retained_ice
    if(retained_liquid>base%water%liquid)then
     retained_ice=nearest(retained_ice,1d0)
     retained_liquid=new_capacity_mm-retained_ice
    endif
   endif
   ! A rounded two-phase addition can lie one ULP above C even when the
   ! major phase was formed as C-minor. Enforce the EXACT upper constraint
   ! by moving the major retained phase to its adjacent representable value;
   ! that amount remains explicitly present in the released material stream.
   do while(retained_liquid+retained_ice>new_capacity_mm)
    if(retained_liquid>=retained_ice)then
     retained_liquid=nearest(retained_liquid,-1d0)
    else
     retained_ice=nearest(retained_ice,-1d0)
    endif
   enddo
   if(min(retained_liquid,retained_ice)<0)return
   if(retained_liquid>base%water%liquid.or.retained_ice>base%water%ice)return
   trial%liquid_mm=base%water%liquid-retained_liquid
   trial%ice_mm=base%water%ice-retained_ice
   if(base%water%ice>0)then
    if(base%snow_ice==base%water%ice)then
     retained_snow=retained_ice;trial%snow_ice_mm=trial%ice_mm
    elseif(base%snow_ice==0.or.retained_ice==0)then
     retained_snow=0;trial%snow_ice_mm=base%snow_ice
    else
     proportional=real(base%snow_ice,real128)*real(retained_ice,real128)/real(base%water%ice,real128)
     lower=max(0d0,base%snow_ice-trial%ice_mm);upper=min(base%snow_ice,retained_ice)
     retained_snow=min(upper,max(lower,real(proportional,real64)))
     trial%snow_ice_mm=base%snow_ice-retained_snow
     if(trial%snow_ice_mm>trial%ice_mm)then
      retained_snow=nearest(retained_snow,1d0)
      trial%snow_ice_mm=base%snow_ice-retained_snow
     endif
    endif
   else
    retained_snow=0
   endif
   if(retained_snow<0.or.retained_snow>retained_ice)return
   if(trial%snow_ice_mm<0.or.trial%snow_ice_mm>trial%ice_mm)return
   trial%candidate%water%liquid=retained_liquid;trial%candidate%water%ice=retained_ice
   trial%candidate%snow_ice=retained_snow;trial%released=.true.
  endif
  ! Preserve the exact prior T/phase representation, including empty hints;
  ! the zero-heat PW31 candidate above is validation, not a replacement state.
  call initialize_b2_pool_caloric(trial%caloric,parameters)
  trial%caloric%t0=[base%water%temperature];trial%caloric%t1=[base%water%temperature]
  trial%caloric%m0(:,1)=[base%water%liquid,0d0,base%water%ice]
  trial%caloric%m1(:,1)=[trial%candidate%water%liquid,0d0,trial%candidate%water%ice]
  trial%caloric%source_out(:,1)=[trial%liquid_mm,0d0,trial%ice_mm]
  call evaluate_phase_energy13(trial%caloric,trial%ledger)
  out%status=B2_CAPACITY_CALORIC
  if(.not.trial%ledger%admissible)return
  call observe_exterior_phase_energy13(trial%caloric,exterior,status)
  if(status/=PE_OK)return
  trial%enthalpy_out_j_m2=-real(exterior,real64)
  if(.not.ieee_is_finite(trial%enthalpy_out_j_m2))return
  trial%status=B2_CAPACITY_OK;trial%produced=.true.;out=trial
 end subroutine
end module
