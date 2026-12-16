! Immutable local ground material/energy map for a SINGLE atmospheric Newton.
! No shared-atmosphere import, native water solve, heat-profile solve or commit.
module mod_operational_b2_ground_callback
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_b2_phase_coordinate
 use mod_b2_phase_canopy
 use mod_b2_zero_end_phase_throughflow
 use mod_b2_air_condensate_export,only:decode_b2_condensate_coordinate,observe_b2_condensate_enthalpy
 use mod_pure_water_phase31,only:PW31_LIQUID_CP
 use mod_restricted_surface_evaporation
 use mod_phase_energy13,only:phase_energy13_result_t,evaluate_phase_energy13,observe_specific_enthalpy_phase_energy13,PE_OK
 implicit none
 private
 type,public::operational_ground_context_t
  private
  logical::ready=.false.
  integer::mode=0
  type(b2_phase_pool_parameters_t)::p
  type(b2_phase_pool_state_t)::base
  type(b2_phase_pool_forcing_t)::incoming
  ! Native-created immutable template for EXACT empty/zero-stream trials.
  ! The only varying recorded donor is updated and native E13 re-evaluated.
  logical::empty_template_ready=.false.
  type(b2_phase_pool_forcing_t)::empty_forcing
  type(b2_phase_pool_result_t)::empty_template
  type(boesten_evaporation_parameters_t)::boesten_parameters
  type(boesten_evaporation_state_t)::boesten_state
  real(real64)::cover=0,seconds=0,hydraulic_capacity_mm=0,soil_donor_c=0,pond_cm=0
 end type
 type,public::operational_ground_receipt_t
  logical::available=.false.,bare_soil=.false.,empty_gauge=.false.
  integer::status=1,coordinate_mode=0
  real(real64)::target_c=0,target_ice_fraction=0,condensed_specific_j_kg=0
  real(real64)::potential_vapor_mm=0,vapor_mm=0,soil_vapor_mm=0,pool_vapor_mm=0
  real(real64)::drain_mm=0,heat_j_m2=0,soil_sensible_source_j_m2=0
  type(b2_phase_pool_result_t)::phase
  type(b2_phase_pool_forcing_t)::forcing
  type(boesten_evaporation_state_t)::boesten_candidate
 end type
 public::prepare_operational_ground_context,valid_operational_ground_context
 public::operational_ground_mode,select_operational_ground_mode,preferred_operational_ground_mode
 public::operational_ground_has_material,seed_operational_ground_coordinate,decode_operational_ground_coordinate
 public::trial_operational_ground_callback,operational_ground_phase_class
 public::compare_operational_ground_receipts
contains
 subroutine prepare_operational_ground_context(p,base,incoming,cover,seconds,hydraulic_capacity_mm, &
  soil_donor_c,boesten_parameters,boesten_state,context,status,pond_cm)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::base
  type(b2_phase_pool_forcing_t),intent(in)::incoming
  real(real64),intent(in)::cover,seconds,hydraulic_capacity_mm,soil_donor_c
  type(boesten_evaporation_parameters_t),intent(in)::boesten_parameters
  type(boesten_evaporation_state_t),intent(in)::boesten_state
  type(operational_ground_context_t),intent(out)::context
  integer,intent(out)::status
  real(real64),optional,intent(in)::pond_cm
  type(b2_phase_pool_forcing_t)::zero
  type(b2_phase_pool_result_t)::probe
  type(boesten_evaporation_forcing_t)::bf
  type(boesten_evaporation_result_t)::br
  context=operational_ground_context_t();status=1
  if(present(pond_cm))context%pond_cm=pond_cm
  if(.not.ieee_is_finite(context%pond_cm).or.context%pond_cm<0)return
  if(.not.all(ieee_is_finite([cover,seconds,hydraulic_capacity_mm,soil_donor_c,incoming%rain, &
   incoming%snow,incoming%rain_c,incoming%snow_c,incoming%material_liquid_in,incoming%material_ice_in, &
   incoming%material_liquid_c,incoming%material_ice_c])))return
  if(cover<0.or.cover>1.or.seconds<=0.or.hydraulic_capacity_mm<0)return
  if(min(incoming%rain,incoming%snow,incoming%material_liquid_in,incoming%material_ice_in)<0)return
  if(any([incoming%infiltration,incoming%exfiltration,incoming%heat_j_m2,incoming%vapor_export]/=0))return
  call trial_b2_surface_phase_pool(p,base,zero,probe)
  if(.not.probe%produced)return
  call evaluate_boesten_evaporation_reduction(boesten_parameters,boesten_state,bf,seconds/86400d0,br)
  if(br%status/=BOESTEN_EVAP_AVAILABLE)return
  context%p=p;context%p%pond_capacity=0;context%base=base;context%incoming=incoming
  context%cover=cover;context%seconds=seconds;context%hydraulic_capacity_mm=hydraulic_capacity_mm
  context%soil_donor_c=soil_donor_c;context%boesten_parameters=boesten_parameters;context%boesten_state=boesten_state
  if(base%water%liquid==0.and.base%water%ice==0.and.base%snow_ice==0.and. &
   incoming%rain==0.and.incoming%snow==0.and.incoming%material_liquid_in==0.and.incoming%material_ice_in==0)then
   zero=incoming;zero%rain=(1-cover)*incoming%rain;zero%snow=(1-cover)*incoming%snow
   zero%soil_donor_c=soil_donor_c;zero%vapor_donor_c=0
   call trial_b2_surface_phase_pool(context%p,base,zero,context%empty_template)
   if(context%empty_template%produced)then
    context%empty_forcing=zero;context%empty_template_ready=.true.
   endif
  endif
  context%ready=.true.;status=0
 end subroutine
 logical function valid_operational_ground_context(context,seconds,cover,rain_mm,canopy_precip_mm, &
  hydraulic_capacity_mm,soil_donor_c,boesten_parameters,boesten_state,pond_cm)result(valid)
  type(operational_ground_context_t),intent(in)::context
  real(real64),intent(in)::seconds,cover,rain_mm,canopy_precip_mm,hydraulic_capacity_mm,soil_donor_c
  type(boesten_evaporation_parameters_t),intent(in)::boesten_parameters
  type(boesten_evaporation_state_t),intent(in)::boesten_state
  real(real64),optional,intent(in)::pond_cm
  valid=.false.
  if(.not.context%ready)return
  valid=seconds==context%seconds.and.cover==context%cover.and.rain_mm==context%incoming%rain.and. &
   canopy_precip_mm==context%cover*context%incoming%rain+context%cover*context%incoming%snow.and. &
   hydraulic_capacity_mm==context%hydraulic_capacity_mm.and.soil_donor_c==context%soil_donor_c.and. &
   boesten_parameters%cofred==context%boesten_parameters%cofred.and. &
   boesten_state%spev==context%boesten_state%spev.and.boesten_state%saev==context%boesten_state%saev
  if(present(pond_cm))then
   valid=valid.and.pond_cm==context%pond_cm
  else
   valid=valid.and.context%pond_cm==0
  endif
 end function
 integer function operational_ground_mode(context)result(mode)
  type(operational_ground_context_t),intent(in)::context
  mode=context%mode
 end function
 subroutine select_operational_ground_mode(context,mode)
  type(operational_ground_context_t),intent(inout)::context
  integer,intent(in)::mode
  context%mode=mode
  if(mode<0.or.mode>2)context%ready=.false.
 end subroutine
 integer function preferred_operational_ground_mode(context)result(mode)
  type(operational_ground_context_t),intent(in)::context
  mode=1
  if(context%base%water%temperature==0.and.min(context%base%water%liquid,context%base%water%ice)>0)mode=2
 end function
 logical function operational_ground_has_material(context)result(material)
  type(operational_ground_context_t),intent(in)::context
  material=context%base%water%liquid+context%base%water%ice+context%incoming%rain+context%incoming%snow+ &
   context%incoming%material_liquid_in+context%incoming%material_ice_in>0
 end function
 integer function operational_ground_phase_class(receipt)result(kind)
  type(operational_ground_receipt_t),intent(in)::receipt
  kind=0
  if(receipt%target_ice_fraction==1)kind=1
  if(receipt%target_ice_fraction>0.and.receipt%target_ice_fraction<1)kind=2
 end function
 subroutine seed_operational_ground_coordinate(context,coordinate,status)
  type(operational_ground_context_t),intent(in)::context
  real(real64),intent(out)::coordinate
  integer,intent(out)::status
  real(real64)::mass,chi,hc,hv
  status=1;coordinate=0
  if(.not.context%ready)return
  coordinate=context%base%water%temperature
  if(context%mode/=2)then
   status=0;return
  endif
  mass=context%base%water%liquid+context%base%water%ice;chi=merge(1d0,0d0,coordinate<0)
  if(mass>0)chi=context%base%water%ice/mass
  call observe_b2_condensate_enthalpy(context%p,coordinate,chi,hc,hv,status)
  if(status==0)coordinate=hc/PW31_LIQUID_CP
 end subroutine
 subroutine decode_operational_ground_coordinate(context,coordinate,t,chi,hc,status)
  type(operational_ground_context_t),intent(in)::context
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
 subroutine trial_operational_ground_callback(context,coordinate,canopy,potential_vapor_mm,node_c,out)
  type(operational_ground_context_t),intent(in)::context
  real(real64),intent(in)::coordinate,potential_vapor_mm,node_c
  type(b2_phase_canopy_result_t),intent(in)::canopy
  type(operational_ground_receipt_t),intent(out)::out
  type(b2_phase_pool_forcing_t)::gf
  type(b2_phase_coordinate_t)::c
  type(boesten_evaporation_forcing_t)::bf
  type(boesten_evaporation_result_t)::br
  real(real64)::temperature,chi,hc,total,capacity,ct,snow_from_canopy,non_snow_ice,liquid_from_canopy,mass
  integer::status
  logical::ok
  out=operational_ground_receipt_t()
  if(.not.context%ready)return
  if(.not.all(ieee_is_finite([potential_vapor_mm,node_c])))return
  call decode_operational_ground_coordinate(context,coordinate,temperature,chi,hc,status)
  if(status/=0)return
  gf=context%incoming;gf%rain=(1-context%cover)*gf%rain;gf%snow=(1-context%cover)*gf%snow
  snow_from_canopy=0;non_snow_ice=0;liquid_from_canopy=0;ct=0
  if(canopy%produced)then
   liquid_from_canopy=canopy%liquid_throughfall;snow_from_canopy=canopy%snow_ice_throughfall
   non_snow_ice=canopy%ice_throughfall-snow_from_canopy;ct=canopy%phase%candidate%water%temperature
  elseif(context%cover>0)then
   return
  elseif(any([canopy%liquid_throughfall,canopy%ice_throughfall,canopy%snow_ice_throughfall]/=0))then
   return
  endif
  gf%material_liquid_in=context%incoming%material_liquid_in+liquid_from_canopy
  gf%material_ice_in=context%incoming%material_ice_in+non_snow_ice
  if(gf%material_liquid_in>0)gf%material_liquid_c=(context%incoming%material_liquid_in* &
   context%incoming%material_liquid_c+liquid_from_canopy*ct)/gf%material_liquid_in
  if(gf%material_ice_in>0)gf%material_ice_c=(context%incoming%material_ice_in* &
   context%incoming%material_ice_c+non_snow_ice*ct)/gf%material_ice_in
  if(gf%snow+snow_from_canopy>0)gf%snow_c=(gf%snow*context%incoming%snow_c+snow_from_canopy*ct)/(gf%snow+snow_from_canopy)
  gf%snow=gf%snow+snow_from_canopy;gf%soil_donor_c=context%soil_donor_c;gf%vapor_donor_c=node_c
  total=gf%rain+gf%snow+gf%material_liquid_in+gf%material_ice_in
  out%bare_soil=context%base%water%liquid+context%base%water%ice==0.and.gf%snow+gf%material_ice_in==0
  if(temperature<0.and.gf%rain+gf%material_liquid_in>0)out%bare_soil=.false.
  if(temperature<0.and.potential_vapor_mm<0)out%bare_soil=.false.
  if(temperature==0.and.chi>0.and.(total>0.or.potential_vapor_mm<0))out%bare_soil=.false.
  ! At a completely liquid endpoint all retained old snow/ice must first be
  ! melted and exported at its ACTUAL native material heat. Soil vapor then
  ! has its own native supply; it is not capped to a vanishing old snow mass.
  if(temperature>=0.and.chi==0)out%bare_soil=.true.
  out%target_c=temperature;out%target_ice_fraction=chi;out%condensed_specific_j_kg=hc
  out%potential_vapor_mm=potential_vapor_mm;out%coordinate_mode=context%mode
  if(out%bare_soil)then
   mass=context%base%water%liquid+context%base%water%ice+total
   out%empty_gauge=mass==0
   if(out%empty_gauge.and.context%mode==2.and.temperature==0)return
   if(context%pond_cm>BOESTEN_EVAP_PONDING_CLASSIFICATION_CM.and.temperature<0)then
    out%status=5;return ! Native pond has no PW31 ice/enthalpy owner in this seam.
   endif
   if(mass>0)then
    if(temperature<0.or.chi/=0)return
    c%temperature=temperature;c%temperature_mode=.true.
    call materialize_b2_phase_coordinate(context%p,context%base,gf,c,out%heat_j_m2,ok)
    if(.not.ok)return
    gf%heat_j_m2=out%heat_j_m2;gf%infiltration=mass
    call trial_b2_surface_phase_pool(context%p,context%base,gf,out%phase)
    if(.not.out%phase%produced)return
    if(out%phase%candidate%water%liquid/=0.or.out%phase%candidate%water%ice/=0.or. &
     out%phase%candidate%snow_ice/=0.or.out%phase%pond_liquid/=0)return
    ! Native PW31 groups liquid sources before adding snow. A rounded-down
    ! infiltration request may leave a represented liquid remainder, which
    ! pond_capacity=0 exports through its runoff port. BOTH native ports feed
    ! the same internal top boundary below; neither is exterior runoff here.
    ! Preserve the real receipt/amount rather than erase it or refuse a valid
    ! empty endpoint. Native E13 still owns all mass/energy admission limits.
   else
    call trial_empty_ground_phase(context,gf,out%phase)
    if(.not.out%phase%produced)return
   endif
   out%drain_mm=out%phase%infiltration+out%phase%runoff
   bf%wetting_rate=out%drain_mm*8640d0/context%seconds
   bf%potential_bare_soil_evaporation=max(0d0,potential_vapor_mm)*8640d0/context%seconds
   bf%surface_is_ponded=context%pond_cm>BOESTEN_EVAP_PONDING_CLASSIFICATION_CM
   call evaluate_boesten_evaporation_reduction(context%boesten_parameters,context%boesten_state,bf, &
    context%seconds/86400d0,br)
   if(br%status/=BOESTEN_EVAP_AVAILABLE)return
   out%vapor_mm=min(potential_vapor_mm,context%hydraulic_capacity_mm, &
    br%empirical_bare_soil_evaporation_demand*context%seconds/8640d0)
   out%soil_vapor_mm=out%vapor_mm
   out%soil_sensible_source_j_m2=out%vapor_mm*PW31_LIQUID_CP*temperature
   if(out%vapor_mm>0)out%soil_sensible_source_j_m2=out%vapor_mm*PW31_LIQUID_CP*context%soil_donor_c
   if(bf%surface_is_ponded)out%soil_sensible_source_j_m2=out%vapor_mm*PW31_LIQUID_CP*temperature
  else
   capacity=context%base%water%liquid+context%base%water%ice+total
   out%vapor_mm=min(potential_vapor_mm,capacity);out%pool_vapor_mm=out%vapor_mm
   gf%vapor_export=out%vapor_mm
   c%temperature=temperature;c%ice_fraction=chi;c%temperature_mode=temperature/=0.or.context%mode/=2
   call materialize_b2_phase_coordinate(context%p,context%base,gf,c,out%heat_j_m2,ok)
   if(.not.ok)return
   gf%heat_j_m2=out%heat_j_m2
   call trial_b2_surface_phase_pool(context%p,context%base,gf,out%phase)
   if(.not.out%phase%produced)return
   if(abs(out%phase%candidate%water%temperature-temperature)>1d-8)return
   out%drain_mm=out%phase%infiltration+out%phase%runoff
   bf%wetting_rate=out%drain_mm*8640d0/context%seconds
   bf%surface_is_ponded=context%pond_cm>BOESTEN_EVAP_PONDING_CLASSIFICATION_CM
   call evaluate_boesten_evaporation_reduction(context%boesten_parameters,context%boesten_state,bf, &
    context%seconds/86400d0,br)
   if(br%status/=BOESTEN_EVAP_AVAILABLE)return
  endif
  out%forcing=gf;out%boesten_candidate=br%candidate_state;out%available=.true.;out%status=0
 end subroutine

 subroutine trial_empty_ground_phase(context,forcing,phase)
  type(operational_ground_context_t),intent(in)::context
  type(b2_phase_pool_forcing_t),intent(in)::forcing
  type(b2_phase_pool_result_t),intent(out)::phase
  real(real64)::key(13),reference(13)
  key=forcing_key(forcing);reference=forcing_key(context%empty_forcing)
  if(context%empty_template_ready.and. &
   all(transfer(key,[0_int64],13)==transfer(reference,[0_int64],13)).and. &
   ieee_is_finite(forcing%vapor_donor_c))then
   if(forcing%vapor_donor_c>=context%p%phase%tmin.and.forcing%vapor_donor_c<=context%p%phase%tmax)then
    phase=context%empty_template
    phase%caloric%source_t(2,1)=forcing%vapor_donor_c
    call evaluate_phase_energy13(phase%caloric,phase%ledger)
    phase%produced=phase%ledger%admissible
    if(.not.phase%produced)phase%status=B2_POOL_ENERGY
    return
   endif
  endif
  call trial_b2_surface_phase_pool(context%p,context%base,forcing,phase)
 contains
  function forcing_key(f)result(values)
   type(b2_phase_pool_forcing_t),intent(in)::f
   real(real64)::values(13)
   values=[f%rain,f%snow,f%rain_c,f%snow_c,f%material_liquid_in,f%material_ice_in, &
    f%material_liquid_c,f%material_ice_c,f%infiltration,f%exfiltration,f%soil_donor_c,f%vapor_export,f%heat_j_m2]
  end function
 end subroutine

 subroutine compare_operational_ground_receipts(previous,current,mass_error_mm,energy_error_j_m2,available)
  type(operational_ground_receipt_t),intent(in)::previous,current
  real(real64),intent(out)::mass_error_mm,energy_error_j_m2
  logical,intent(out)::available
  type(phase_energy13_result_t)::lp,lc
  real(real128)::hp0(3),hc0(3),hp1(3),hc1(3),hps(3),hcs(3),dp,dc,energy_error
  integer::i,j,status
  available=.false.;mass_error_mm=huge(1d0);energy_error_j_m2=huge(1d0)
  if(.not.previous%available.or..not.current%available)return
  if(previous%bare_soil.neqv.current%bare_soil)return
  if(.not.previous%phase%produced.or..not.current%phase%produced)return
  ! Re-evaluate the ACTUAL native ledgers, not a copied cached admissible bit.
  call evaluate_phase_energy13(previous%phase%caloric,lp)
  call evaluate_phase_energy13(current%phase%caloric,lc)
  if(.not.lp%admissible.or..not.lc%admissible)return
  if(size(previous%phase%caloric%phase)/=3.or.size(current%phase%caloric%phase)/=3)return
  if(any(previous%phase%caloric%phase/=[1,2,3]).or.any(current%phase%caloric%phase/=[1,2,3]))return
  if(any(shape(previous%phase%caloric%m0)/=[3,1]).or.any(shape(current%phase%caloric%m0)/=[3,1]))return
  if(any(previous%phase%caloric%cp/=current%phase%caloric%cp))return
  if(any(previous%phase%caloric%href/=current%phase%caloric%href))return
  if(previous%phase%caloric%tref/=current%phase%caloric%tref)return
  mass_error_mm=maxval(abs(masses(previous)-masses(current)))
  mass_error_mm=max(mass_error_mm,maxval(abs(previous%phase%caloric%m0-current%phase%caloric%m0)), &
   maxval(abs(previous%phase%caloric%m1-current%phase%caloric%m1)), &
   maxval(abs(previous%phase%caloric%source_in-current%phase%caloric%source_in)), &
   maxval(abs(previous%phase%caloric%source_out-current%phase%caloric%source_out)), &
   maxval(abs(previous%phase%caloric%face-current%phase%caloric%face)), &
   maxval(abs(previous%phase%caloric%transfer-current%phase%caloric%transfer)))
  energy_error=max(abs(real(previous%heat_j_m2,real128)-current%heat_j_m2), &
   abs(real(previous%soil_sensible_source_j_m2,real128)-current%soil_sensible_source_j_m2), &
   maxval(abs(real(previous%phase%caloric%heat,real128)-current%phase%caloric%heat)), &
   maxval(abs(real(previous%phase%caloric%conduction,real128)-current%phase%caloric%conduction)), &
   maxval(abs(real(lp%phase_energy_face,real128)-lc%phase_energy_face)))
  do i=1,3
   call observe_specific_enthalpy_phase_energy13(previous%phase%caloric,i,previous%phase%caloric%t0(1),.true.,hp0(i),status)
   if(status/=PE_OK)return
   call observe_specific_enthalpy_phase_energy13(current%phase%caloric,i,current%phase%caloric%t0(1),.true.,hc0(i),status)
   if(status/=PE_OK)return
   call observe_specific_enthalpy_phase_energy13(previous%phase%caloric,i,previous%phase%caloric%t1(1),.true.,hp1(i),status)
   if(status/=PE_OK)return
   call observe_specific_enthalpy_phase_energy13(current%phase%caloric,i,current%phase%caloric%t1(1),.true.,hc1(i),status)
   if(status/=PE_OK)return
   call observe_specific_enthalpy_phase_energy13(previous%phase%caloric,i,previous%phase%caloric%source_t(i,1),.true.,hps(i),status)
   if(status/=PE_OK)return
   call observe_specific_enthalpy_phase_energy13(current%phase%caloric,i,current%phase%caloric%source_t(i,1),.true.,hcs(i),status)
   if(status/=PE_OK)return
   ! Preserve each gross phase stock/source/transfer ENERGY channel. Equal
   ! net residuals cannot hide a compensating source or phase substitution.
   dp=real(previous%phase%caloric%m0(i,1),real128)*hp0(i)
   dc=real(current%phase%caloric%m0(i,1),real128)*hc0(i);energy_error=max(energy_error,abs(dp-dc))
   dp=real(previous%phase%caloric%m1(i,1),real128)*hp1(i)
   dc=real(current%phase%caloric%m1(i,1),real128)*hc1(i);energy_error=max(energy_error,abs(dp-dc))
   dp=real(previous%phase%caloric%source_in(i,1),real128)*hps(i)
   dc=real(current%phase%caloric%source_in(i,1),real128)*hcs(i);energy_error=max(energy_error,abs(dp-dc))
   dp=real(previous%phase%caloric%source_out(i,1),real128)*hp1(i)
   dc=real(current%phase%caloric%source_out(i,1),real128)*hc1(i);energy_error=max(energy_error,abs(dp-dc))
  enddo
  do i=1,3
   do j=1,3
    dp=real(previous%phase%caloric%transfer(i,j,1),real128)*(hp1(j)-hp1(i))
    dc=real(current%phase%caloric%transfer(i,j,1),real128)*(hc1(j)-hc1(i))
    energy_error=max(energy_error,abs(dp-dc))
   enddo
  enddo
  energy_error_j_m2=real(energy_error,real64)
  if(.not.all(ieee_is_finite([mass_error_mm,energy_error_j_m2])))return
  available=.true.
 contains
  function masses(o)result(v)
   type(operational_ground_receipt_t),intent(in)::o
   real(real64)::v(24)
   v=[o%soil_vapor_mm,o%pool_vapor_mm,o%vapor_mm,o%drain_mm,o%phase%candidate%water%liquid, &
    o%phase%candidate%water%ice,o%phase%candidate%snow_ice,o%phase%infiltration,o%phase%runoff, &
    o%phase%pond_liquid,o%phase%swe,o%phase%ice_vapor_export,o%forcing%rain,o%forcing%snow, &
    o%forcing%material_liquid_in,o%forcing%material_ice_in,o%forcing%infiltration,o%forcing%exfiltration, &
    o%forcing%vapor_export,o%boesten_candidate%spev*10,o%boesten_candidate%saev*10, &
    o%phase%caloric%source_in(:,1)]
  end function
 end subroutine
end module
