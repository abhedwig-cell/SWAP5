! Immutable wet-boundary context. No shared-surface import or accepted state.
module mod_operational_b2_wet_callback
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_b2_phase_coordinate
 use mod_b2_phase_canopy
 use mod_b2_canopy_interval
 use mod_b2_air_condensate_export,only:decode_b2_condensate_coordinate,observe_b2_condensate_enthalpy
 use mod_pure_water_phase31,only:PW31_LIQUID_CP
 implicit none
 private
 type,public::operational_wet_context_t
  private
  logical::ready=.false.
  integer::mode=0 ! Numerical coordinate: auto, physicalT, native specific h/4180.
  type(b2_phase_pool_parameters_t)::p
  type(b2_phase_pool_state_t)::base
  type(b2_phase_pool_forcing_t)::caught
  real(real64)::capacity=0
 end type
 type,public::operational_wet_receipt_t
  logical::available=.false.,empty_gauge=.false.
  integer::status=1,coordinate_mode=0
  real(real64)::heat_j_m2=0,target_c=0,target_ice_fraction=0,condensed_specific_j_kg=0
  type(b2_phase_canopy_result_t)::canopy
 end type
 public::prepare_operational_wet_context,valid_operational_wet_context
 public::operational_wet_mode,select_operational_wet_mode,preferred_operational_wet_mode
 public::operational_wet_has_material,seed_operational_wet_coordinate,decode_operational_wet_coordinate
 public::trial_operational_wet_callback,operational_wet_phase_class
contains
 integer function operational_wet_phase_class(receipt)result(kind)
  type(operational_wet_receipt_t),intent(in)::receipt
  kind=0
  if(receipt%target_ice_fraction==1)kind=1
  if(receipt%target_ice_fraction>0.and.receipt%target_ice_fraction<1)kind=2
 end function
 subroutine prepare_operational_wet_context(p,base,capacity,caught,context,status)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::base
  real(real64),intent(in)::capacity
  type(b2_phase_pool_forcing_t),intent(in)::caught
  type(operational_wet_context_t),intent(out)::context
  integer,intent(out)::status
  type(b2_canopy_interval_result_t)::allocation
  type(b2_phase_canopy_result_t)::probe
  context=operational_wet_context_t();status=1
  if(any(.not.ieee_is_finite([capacity,caught%rain,caught%snow,caught%rain_c,caught%snow_c])))return
  if(capacity<=0.or.min(caught%rain,caught%snow)<0)return
  if(any([caught%infiltration,caught%exfiltration,caught%vapor_export,caught%heat_j_m2, &
   caught%material_liquid_in,caught%material_ice_in]/=0))return
  call trial_b2_canopy_signed_interval(base%water%liquid+base%water%ice,caught%rain+caught%snow, &
   0d0,0d0,capacity,allocation)
  if(allocation%status/=B2_CANOPY_OK)return
  ! Full native phase/input validation, not a second phase-property formula.
  call trial_b2_phase_canopy(p,base,capacity,caught%rain,caught%snow,caught%rain_c,caught%snow_c, &
   base%water%temperature,0d0,0d0,probe,0d0,0d0,0d0,0d0)
  if(.not.probe%produced)return
  context%p=p;context%base=base;context%capacity=capacity;context%caught=caught
  context%ready=.true.;status=0
 end subroutine
 logical function valid_operational_wet_context(context,storage,capacity,precipitation)result(valid)
  type(operational_wet_context_t),intent(in)::context
  real(real64),intent(in)::storage,capacity,precipitation
  valid=.false.
  if(.not.context%ready)return
  valid=storage==context%base%water%liquid+context%base%water%ice.and.capacity==context%capacity.and. &
   precipitation==context%caught%rain+context%caught%snow
 end function
 integer function operational_wet_mode(context)result(mode)
  type(operational_wet_context_t),intent(in)::context
  mode=context%mode
 end function
 subroutine select_operational_wet_mode(context,mode)
  type(operational_wet_context_t),intent(inout)::context
  integer,intent(in)::mode
  context%mode=mode
  if(mode<0.or.mode>2)context%ready=.false.
 end subroutine
 integer function preferred_operational_wet_mode(context)result(mode)
  type(operational_wet_context_t),intent(in)::context
  mode=1
  if(context%base%water%temperature==0.and.min(context%base%water%liquid,context%base%water%ice)>0)mode=2
 end function
 logical function operational_wet_has_material(context)result(material)
  type(operational_wet_context_t),intent(in)::context
  material=context%base%water%liquid+context%base%water%ice+context%caught%rain+context%caught%snow>0
 end function
 subroutine seed_operational_wet_coordinate(context,coordinate,status)
  type(operational_wet_context_t),intent(in)::context
  real(real64),intent(out)::coordinate
  integer,intent(out)::status
  real(real64)::m,chi,hc,hv
  status=1;coordinate=0
  if(.not.context%ready)return
  coordinate=context%base%water%temperature
  if(context%mode/=2)then
   status=0;return
  endif
  m=context%base%water%liquid+context%base%water%ice
  chi=merge(1d0,0d0,coordinate<0)
  if(m>0)chi=context%base%water%ice/m
  call observe_b2_condensate_enthalpy(context%p,coordinate,chi,hc,hv,status)
  if(status==0)coordinate=hc/PW31_LIQUID_CP
 end subroutine
 subroutine decode_operational_wet_coordinate(context,coordinate,t,chi,hc,status)
  type(operational_wet_context_t),intent(in)::context
  real(real64),intent(in)::coordinate
  real(real64),intent(out)::t,chi,hc
  integer,intent(out)::status
  real(real64)::hv
  t=0;chi=0;hc=0;status=1
  if(.not.context%ready.or..not.ieee_is_finite(coordinate))return
  if(context%mode==2)then
   call decode_b2_condensate_coordinate(context%p,coordinate,t,chi,hc,status)
  else
   t=coordinate;chi=merge(1d0,0d0,t<0)
   if(t<context%p%phase%tmin.or.t>context%p%phase%tmax)return
   call observe_b2_condensate_enthalpy(context%p,t,chi,hc,hv,status)
  endif
 end subroutine
 subroutine trial_operational_wet_callback(context,coordinate,wet_demand,dry_demand, &
  dry_liquid,dry_ice,dry_c,node_c,out)
  type(operational_wet_context_t),intent(in)::context
  real(real64),intent(in)::coordinate,wet_demand,dry_demand,dry_liquid,dry_ice,dry_c,node_c
  type(operational_wet_receipt_t),intent(out)::out
  type(b2_phase_pool_forcing_t)::forcing
  type(b2_phase_coordinate_t)::phase_coordinate
  type(b2_canopy_interval_result_t)::allocation
  logical::available
  integer::status
  out=operational_wet_receipt_t()
  if(.not.context%ready)return
  call decode_operational_wet_coordinate(context,coordinate,out%target_c,out%target_ice_fraction, &
   out%condensed_specific_j_kg,status)
  if(status/=0)return
  call trial_b2_canopy_signed_interval(context%base%water%liquid+context%base%water%ice, &
   context%caught%rain+context%caught%snow,wet_demand,min(0d0,dry_demand),context%capacity,allocation)
  if(allocation%status/=B2_CANOPY_OK)return
  forcing=context%caught
  forcing%vapor_export=allocation%wet_vapor_mm;forcing%vapor_donor_c=node_c
  forcing%material_liquid_in=dry_liquid;forcing%material_ice_in=dry_ice
  forcing%material_liquid_c=dry_c;forcing%material_ice_c=dry_c
  phase_coordinate%temperature=out%target_c;phase_coordinate%ice_fraction=out%target_ice_fraction
  phase_coordinate%temperature_mode=out%target_c/=0.or.context%mode/=2
  call materialize_b2_phase_coordinate(context%p,context%base,forcing,phase_coordinate,out%heat_j_m2,available)
  if(.not.available)return
  call trial_b2_phase_canopy(context%p,context%base,context%capacity,forcing%rain,forcing%snow, &
   forcing%rain_c,forcing%snow_c,node_c,wet_demand,out%heat_j_m2,out%canopy,min(0d0,dry_demand), &
   dry_liquid,dry_ice,dry_c)
  out%status=out%canopy%status
  if(.not.out%canopy%produced)return
  out%empty_gauge=context%base%water%liquid+context%base%water%ice+forcing%rain+forcing%snow+ &
   dry_liquid+dry_ice==0.and.allocation%wet_vapor_mm==0
  if(out%empty_gauge.and.context%mode==2)return ! Empty mixed coordinate is not identifiable.
  if(out%canopy%phase%candidate%water%liquid+out%canopy%phase%candidate%water%ice==0) &
   out%canopy%phase%candidate%water%temperature=out%target_c
  out%coordinate_mode=context%mode;out%available=.true.;out%status=0
 end subroutine
end module
