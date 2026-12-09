! New complete liquid-to-soil receiver; admitted E48 exterior/default stays literal.
! Full predicted transfer is confirmed after the caloric root; donor T is actual heated liquid.
! One combined soil-plus-phase exterior excludes this internal mass/heat transfer.
module mod_terminal_liquid_soil49
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 implicit none
 private
 integer,parameter,public::TLS49_OK=0,TLS49_INPUT=4901,TLS49_SOIL=4902,TLS49_PHASE=4903
 integer,parameter,public::TLS49_RANGE=4904,TLS49_NUMERIC=4905,TLS49_ENERGY=4906,TLS49_RECEIVER=4907,TLS49_WATER=4908
 real(real128),parameter::SCALE=10000.0_real128,LIMIT=1.e-5_real128,NUMERIC_TARGET=1.e-10_real128
 integer,parameter,public::TLS49_SOIL_TOP_LIQUID=1,TLS49_TRANSFER=4909
 type,public::phase_liquid_soil49_receiver_t
  logical::available=.false.
  integer::kind=0
  real(real64)::expected_export_kg_m2=0
  character(128)::owner=''
 end type
 type,public::terminal_liquid_soil49_result_t
  integer::status=TLS49_INPUT,initial_calls=0,soil_calls=0,phase_calls=0,scalar_iterations=0,last_initial_status=-1
  integer::last_soil_status=-1,last_phase_status=-1 ! Not attempted is not parent OK.
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  logical::interface_temperature_available=.false.,empty_phase_after=.false.,internal_receiver_validated=.false.
  real(real64)::interface_temperature_c=0
  real(real128)::water_residual_kg_m2=0,phase_source_closure_j_m2=0
  real(real128)::internal_mass_residual_kg_m2=0,internal_enthalpy_residual_j_m2=0
  real(real64)::soil_liquid_receive_energy_j_m2=0,combined_exterior_energy_j_m2=0
  real(real64)::phase_heat_used_j_m2=0
  type(soil_energy08_result_t)::soil
  type(open_water33_result_t)::phase
  real(real64)::contact_temperature_used=0,contact_into_phase_j_m2=0
  real(real64)::contact_law_residual_j_m2=0,heat_rounding_residual_j_m2=0
  real(real64)::incoming_phase_energy_j_m2=0,vapor_export_energy_j_m2=0,liquid_export_energy_j_m2=0,phase_boundary_energy_j_m2=0
  real(real64)::soil_inventory_change_j_m2=0,phase_inventory_change_j_m2=0
  real(real64)::soil_boundary_energy_j_m2=0,external_phase_heat_j_m2=0,combined_residual_j_m2=0
  real(real64)::absorbed_shortwave_j_m2=0,absorbed_longwave_j_m2=0,outgoing_longwave_j_m2=0,sensible_air_j_m2=0
  real(real64)::atmosphere_law_residual_j_m2=0,combined_temperature_law_residual_j_m2=0
 end type
 abstract interface
  subroutine terminal_liquid_soil49_observer_t(stage,request,soil,properties,prior,open_forcing,initial,phase)
   import soil_energy08_request_t,soil_energy08_result_t,pure_water31_properties_t,open_water33_state_t, &
    open_water33_forcing_t,pure_water31_result_t,open_water33_result_t
   integer,intent(in)::stage
   type(soil_energy08_request_t),intent(in)::request
   type(soil_energy08_result_t),intent(in)::soil
   type(pure_water31_properties_t),intent(in)::properties
   type(open_water33_state_t),intent(in)::prior
   type(open_water33_forcing_t),intent(in)::open_forcing
   type(pure_water31_result_t),intent(in)::initial
   type(open_water33_result_t),intent(in)::phase
  end subroutine
 end interface
 public::terminal_liquid_soil49_observer_t
 public::trial_terminal_liquid_soil49
 contains
 subroutine trial_terminal_liquid_soil49(r,properties,prior,open_forcing,forcing,k,receiver,out,observer)
  type(soil_energy08_request_t),intent(in)::r
  type(pure_water31_properties_t),intent(in)::properties
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::open_forcing
  type(atmosphere39_forcing_t),intent(in)::forcing
  real(real64),intent(in)::k
  type(phase_liquid_soil49_receiver_t),intent(in)::receiver
  type(terminal_liquid_soil49_result_t),intent(out)::out
  procedure(terminal_liquid_soil49_observer_t),optional::observer
  type(soil_energy08_request_t)::work
  type(soil_energy08_result_t)::soil,best_soil
  type(open_water33_result_t)::phase,best_phase
  type(pure_water31_result_t)::initial
  type(open_water33_forcing_t)::active_forcing
  real(real64)::lo,hi,best_x,mid,rounded_heat
  real(real128)::contact,best_contact,law,best_law,rounding,best_rounding,soil_change,phase_change,exterior,whole
  real(real128)::cw,cg,ref,t,capacity,old_stock,new_stock,atmos_used,atmos_actual,atmos_terms(4),contact_law,incoming,vapor,drain,phase_exterior
  integer::code,sign0,signlo,signhi,signmid,j,n,iteration
  logical::best_available
  real(real128)::water_residual,heat_span,temperature_span,mass_span
  real(real128)::predicted_export,transfer_mass,receive,transfer_heat,combined_exterior
  real(real64)::best_heat
  out=terminal_liquid_soil49_result_t();best_available=.false.;best_law=huge(1.0_real128)
  if(.not.receiver%available.or.receiver%kind/=TLS49_SOIL_TOP_LIQUID.or.len_trim(receiver%owner)==0)then
   out%status=TLS49_RECEIVER;return
  endif
  if(.not.allocated(r%water_face).or..not.allocated(r%temperature0).or..not.allocated(r%material))return
  if(size(r%water_face)<2.or.size(r%temperature0)<1.or.size(r%material)<1)return
  if(.not.ieee_is_finite(receiver%expected_export_kg_m2).or.receiver%expected_export_kg_m2<=0d0)return
  if(.not.ieee_is_finite(r%water_face(1)).or.r%water_face(1)<=0d0)return
  if(r%water_boundary_available(1))return ! Donor T is owned here, not by an independent receiver.
  if(.not.allocated(r%gas_face))return
  if(size(r%gas_face)/=size(r%water_face))return
  if(r%gas_face(1)/=0d0.or.r%heat_into(1)/=0d0)return
  if(any(.not.ieee_is_finite([prior%water%liquid,prior%water%ice,open_forcing%snow, &
   open_forcing%rain,open_forcing%sublimation])).or.open_forcing%retention/=0d0)return
  predicted_export=real(prior%water%liquid,real128)+real(prior%water%ice,real128) &
   +real(open_forcing%snow,real128)+real(open_forcing%rain,real128)-real(open_forcing%sublimation,real128)
  if(predicted_export<=0.or.abs(predicted_export-real(receiver%expected_export_kg_m2,real128))>1.e-12_real128.or. &
   abs(10*real(r%water_face(1),real128)-predicted_export)>1.e-12_real128)then
   out%status=TLS49_TRANSFER;return
  endif
  if(any(r%temperature0<0d0).or.any(r%temperature0>50d0))return
  if(any(r%material%reference_temperature_c/=0d0).or.any(r%material%liquid_heat_capacity_j_cm3_k/=4.18d0))return
  if(.not.valid_forcing49(forcing))return
  if(.not.ieee_is_finite(properties%tmin).or.properties%tmin<=-273.15d0)return
  if(.not.ieee_is_finite(k).or.k<0d0)return
  if(r%contact(1)/=0d0)return ! Caller cannot lose an independently owned top contact.
  if(open_forcing%heat/=0d0)return ! No second independent phase heat owner.
  if(prior%water%ice<=0d0)then
   out%status=TLS49_RECEIVER;return
  endif
  if(.not.prior%temperature_available)return
  active_forcing=open_forcing
  call trial_pure_water31(properties,prior%water,0d0,.true.,initial);out%initial_calls=out%initial_calls+1
  if(present(observer))call observer(0,r,soil,properties,prior,active_forcing,initial,phase)
  out%last_initial_status=initial%status
  if(.not.initial%candidate_available)then
   out%status=TLS49_PHASE;return
  endif
  ! Guard only the newly introduced product before invoking the unchanged parent.
  if(real(k,real128)*max(abs(real(properties%tmin,real128)),abs(real(properties%tmax,real128))) &
     >real(huge(1d0),real128)/4)then
   out%status=TLS49_NUMERIC;return
  endif
  work=r;work%contact(1)=k;work%contact_available(1)=.true.
  if(any(.not.ieee_is_finite([open_forcing%snow,open_forcing%rain,open_forcing%snow_t,open_forcing%rain_t, &
   open_forcing%sublimation,prior%water%liquid,prior%water%ice,prior%water%temperature])))return
  if(min(open_forcing%snow,open_forcing%rain,open_forcing%sublimation)<0d0)return
  if(k==0d0.and.forcing%air_contact_j_m2_K==0d0.and.forcing%emissivity==0d0)then
   ! Actual phase heat is temperature-independent in this explicitly uncoupled case.
   call atmosphere_heat49(forcing,prior%water%temperature,atmos_used)
   if(.not.ieee_is_finite(atmos_used).or.abs(atmos_used)>real(huge(1d0),real128))return
   call evaluate_heat(real(atmos_used,real64),sign0,code)
   if(code/=TLS49_OK)then
    out%status=code;return
   endif
  else
   ! Enclose heat from immutable mass/caloric ranges, not unavailable T or a residual.
   temperature_span=max(abs(real(properties%tmin,real128)),abs(real(properties%tmax,real128)), &
    abs(real(prior%water%temperature,real128)))
   if(open_forcing%snow>0d0)temperature_span=max(temperature_span,abs(real(open_forcing%snow_t,real128)))
   if(open_forcing%rain>0d0)temperature_span=max(temperature_span,abs(real(open_forcing%rain_t,real128)))
   mass_span=real(prior%water%liquid,real128)+real(prior%water%ice,real128) &
    +real(open_forcing%snow,real128)+real(open_forcing%rain,real128)
   heat_span=2*mass_span*(2501000+1819*temperature_span+333580 &
    +max(real(PW31_LIQUID_CP,real128),real(properties%ice_cp,real128))*temperature_span)
   if(.not.ieee_is_finite(heat_span).or.heat_span<=0.or.heat_span>real(huge(1d0),real128)/4)return
   call evaluate_heat(0d0,sign0,code)
   if(code/=TLS49_OK)then
    out%status=code;return
   endif
   if(sign0/=0)then
    lo=-real(heat_span,real64);hi=real(heat_span,real64)
    call evaluate_heat(lo,signlo,code)
    if(code/=TLS49_OK)then
     out%status=code;return
    endif
    call evaluate_heat(hi,signhi,code)
    if(code/=TLS49_OK)then
     out%status=code;return
    endif
    if(signlo>0.or.signhi<0)then
     out%status=TLS49_RANGE;return
    endif
    if(signlo/=0.and.signhi/=0)then
     do iteration=1,96
      mid=lo/2d0+hi/2d0
      if(mid==lo.or.mid==hi)exit
      out%scalar_iterations=iteration
      call evaluate_heat(mid,signmid,code)
      if(code/=TLS49_OK)then
       out%status=code;return
      endif
      if(signmid==0)exit
      if(signmid<0)then
       lo=mid
      else
       hi=mid
      endif
     enddo
    endif
   endif
  endif
  out%status=TLS49_NUMERIC
  if(.not.best_available)return
  if(abs(best_law)>NUMERIC_TARGET.or.abs(best_rounding)>LIMIT)return
  if(.not.best_phase%candidate_available.or..not.best_phase%export_available)then
   out%status=TLS49_RECEIVER;return
  endif
  if(best_phase%candidate%temperature_available.or.best_phase%candidate%water%liquid/=0d0.or. &
   best_phase%candidate%water%ice/=0d0.or.best_phase%candidate%water%temperature/=0d0)then
   out%status=TLS49_TRANSFER;return
  endif
  transfer_mass=10*real(r%water_face(1),real128)-real(best_phase%liquid_export,real128)
  if(.not.ieee_is_finite(transfer_mass).or.abs(transfer_mass)>1.e-12_real128)then
   out%status=TLS49_TRANSFER;return
  endif
  ! Fresh full inventories and actual exterior amounts, not parent residual sums.
  n=size(best_soil%temperature);cw=real(r%material(1)%liquid_heat_capacity_j_cm3_k,real128)
  cg=real(r%material(1)%gas_heat_capacity_j_cm3_k,real128)
  ref=real(r%material(1)%reference_temperature_c,real128)
  old_stock=0;new_stock=0
  do j=1,n
   capacity=real(r%material(j)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%water0(j),real128) &
    +cg*(real(r%material(j)%theta_sat,real128)-real(r%water0(j),real128))
   old_stock=old_stock+real(r%dz(j),real128)*capacity*(real(r%temperature0(j),real128)-ref)
   capacity=real(r%material(j)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%water1(j),real128) &
    +cg*(real(r%material(j)%theta_sat,real128)-real(r%water1(j),real128))
   new_stock=new_stock+real(r%dz(j),real128)*capacity*(real(best_soil%temperature(j),real128)-ref)
  enddo
  soil_change=SCALE*(new_stock-old_stock)
  old_stock=real(prior%water%liquid,real128)*real(PW31_LIQUID_CP,real128)*real(prior%water%temperature,real128) &
   +real(prior%water%ice,real128)*(-real(PW31_FUSION,real128)+real(properties%ice_cp,real128)*real(prior%water%temperature,real128))
  new_stock=0
  if(best_phase%candidate%temperature_available)then
  new_stock=real(best_phase%candidate%water%liquid,real128)*real(PW31_LIQUID_CP,real128)*real(best_phase%candidate%water%temperature,real128) &
   +real(best_phase%candidate%water%ice,real128)*(-real(PW31_FUSION,real128) &
    +real(properties%ice_cp,real128)*real(best_phase%candidate%water%temperature,real128))
  else
   if(best_phase%candidate%water%liquid/=0d0.or.best_phase%candidate%water%ice/=0d0.or. &
    best_phase%candidate%water%temperature/=0d0)then
    out%status=TLS49_RECEIVER;return
   endif
  endif
  phase_change=new_stock-old_stock
  exterior=real(r%heat_into(1),real128)+real(r%heat_into(2),real128)
  if(r%contact(2)>0d0)exterior=exterior+real(r%contact(2),real128)* &
   (real(r%contact_t(2),real128)-real(best_soil%temperature(n),real128))
  exterior=exterior+bottom_water49()+boundary(r%gas_face,cg,r%gas_boundary_t)
  do j=1,n
   t=real(best_soil%temperature(j),real128)-ref
   exterior=exterior-real(r%water_out(j),real128)*cw*t-real(r%gas_out(j),real128)*cg*t
   if(r%water_in(j)>0d0)exterior=exterior+real(r%water_in(j),real128)*cw*(real(r%water_source_t(j),real128)-ref)
   if(r%gas_in(j)>0d0)exterior=exterior+real(r%gas_in(j),real128)*cg*(real(r%gas_source_t(j),real128)-ref)
  enddo
  call atmosphere_heat49(forcing,best_x,atmos_used)
  call atmosphere_heat49(forcing,best_phase%heated%temperature,atmos_actual,atmos_terms)
  contact_law=SCALE*real(k,real128)*(real(best_phase%heated%temperature,real128)-real(best_x,real128))
  incoming=0
  if(open_forcing%snow>0d0)incoming=incoming+real(open_forcing%snow,real128)* &
   (-333580+real(properties%ice_cp,real128)*real(open_forcing%snow_t,real128))
  if(open_forcing%rain>0d0)incoming=incoming+real(open_forcing%rain,real128)*4180*real(open_forcing%rain_t,real128)
  vapor=real(best_phase%vapor_export,real128)*(2501000+1819*real(best_phase%vapor_export_t,real128))
  drain=real(best_phase%liquid_export,real128)*4180*real(best_phase%liquid_export_t,real128)
  phase_exterior=atmos_actual+incoming-vapor-drain
  exterior=SCALE*exterior
  receive=SCALE*cw*real(r%water_face(1),real128)*(real(best_phase%liquid_export_t,real128)-ref)
  transfer_heat=receive-drain
  out%status=TLS49_TRANSFER
  if(.not.ieee_is_finite(transfer_heat).or.abs(transfer_heat)>LIMIT)return
  combined_exterior=exterior+atmos_actual+incoming-vapor
  whole=soil_change+phase_change-combined_exterior
  out%status=TLS49_ENERGY
  if(.not.ieee_is_finite(whole).or.abs(whole)>LIMIT)return
  water_residual=10*sum(real(r%dz,real128)*(real(r%water1,real128)-real(r%water0,real128))) &
   -10*(-real(r%water_face(n+1),real128) &
    +sum(real(r%water_in,real128)-real(r%water_out,real128))) &
   +real(best_phase%candidate%water%liquid,real128)+real(best_phase%candidate%water%ice,real128) &
   -real(prior%water%liquid,real128)-real(prior%water%ice,real128) &
   -real(open_forcing%snow,real128)-real(open_forcing%rain,real128) &
   +real(best_phase%vapor_export,real128)
  if(.not.ieee_is_finite(water_residual).or.abs(water_residual)>1.e-12_real128)then
   out%status=TLS49_WATER;return
  endif
  if(abs(contact_law)>LIMIT.or.abs(atmos_actual-atmos_used)>LIMIT)return
  if(.not.representable([soil_change,phase_change,exterior,whole,best_contact,best_law,best_rounding,atmos_actual,atmos_terms,incoming,vapor,drain,phase_exterior,receive,exterior+receive,combined_exterior]))then
   out%status=TLS49_NUMERIC;return
  endif
  out%incoming_phase_energy_j_m2=real(incoming,real64);out%vapor_export_energy_j_m2=real(vapor,real64)
  out%liquid_export_energy_j_m2=real(drain,real64);out%phase_boundary_energy_j_m2=real(phase_exterior,real64)
  out%soil=best_soil;out%phase=best_phase;out%contact_temperature_used=best_x
  out%contact_into_phase_j_m2=real(best_contact,real64);out%contact_law_residual_j_m2=real(contact_law,real64)
  out%combined_temperature_law_residual_j_m2=real(contact_law-(atmos_actual-atmos_used),real64)
  out%atmosphere_law_residual_j_m2=real(atmos_actual-atmos_used,real64)
  out%heat_rounding_residual_j_m2=real(best_rounding,real64)
  out%soil_inventory_change_j_m2=real(soil_change,real64);out%phase_inventory_change_j_m2=real(phase_change,real64)
  out%soil_boundary_energy_j_m2=real(exterior+receive,real64);out%external_phase_heat_j_m2=real(atmos_actual,real64)
  out%absorbed_shortwave_j_m2=real(atmos_terms(1),real64);out%absorbed_longwave_j_m2=real(atmos_terms(2),real64)
  out%outgoing_longwave_j_m2=real(atmos_terms(3),real64);out%sensible_air_j_m2=real(atmos_terms(4),real64)
  out%water_residual_kg_m2=water_residual
  out%internal_mass_residual_kg_m2=transfer_mass;out%internal_enthalpy_residual_j_m2=transfer_heat
  out%soil_liquid_receive_energy_j_m2=real(receive,real64)
  out%combined_exterior_energy_j_m2=real(combined_exterior,real64)
  out%phase_heat_used_j_m2=best_heat;out%phase_source_closure_j_m2=best_law
  out%interface_temperature_c=best_phase%heated%temperature;out%interface_temperature_available=.true.
  out%empty_phase_after=.not.best_phase%candidate%temperature_available;out%internal_receiver_validated=.true.
  out%combined_residual_j_m2=real(whole,real64);out%produced=.true.;out%status=TLS49_OK
  contains
  subroutine evaluate_heat(value,direction,status)
   real(real64),intent(in)::value
   integer,intent(out)::direction,status
   real(real128)::atmos_actual
   ! Phase heat is the scalar coordinate. Only a genuinely available heated
   ! interface is passed to the soil; an empty final bulk T is never used.
   rounded_heat=value;rounding=0;direction=0
   soil=soil_energy08_result_t();phase=open_water33_result_t()
   active_forcing=open_forcing;active_forcing%heat=value
   out%phase_calls=out%phase_calls+1
   call trial_open_water33(properties,prior,active_forcing,phase);out%last_phase_status=phase%status
   status=TLS49_PHASE
   if(.not.phase%candidate_available)then
    ! Stage3 explicitly means phase-only: there was no soil call/candidate.
    if(present(observer))call observer(3,work,soil,properties,prior,active_forcing,initial,phase)
    if(phase%status==OW33_THERMAL.and.phase%parent_status==PW31_RANGE.and.value/=0d0)then
     direction=merge(1,-1,value>0d0);status=TLS49_OK
    endif
    if(phase%status==OW33_SUBL.and.open_forcing%sublimation>0d0.and. &
       open_forcing%sublimation<=phase%mixed%ice)then
     direction=-1;status=TLS49_OK
    endif
    return
   endif
   if(phase%heated%liquid==0d0.and.phase%heated%ice==0d0)then
    if(present(observer))call observer(3,work,soil,properties,prior,active_forcing,initial,phase)
    status=TLS49_RECEIVER;return
   endif
   if(phase%candidate%water%liquid/=0d0.or.phase%candidate%water%ice/=0d0)then
    ! Stage4 is an actual available phase parent outside the complete-drain
    ! receiver branch. No soil call or fictional liquid donor is made.
    if(present(observer))call observer(4,work,soil,properties,prior,active_forcing,initial,phase)
    direction=-1;status=TLS49_OK;return
   endif
   if(phase%liquid_export<=0d0.or..not.phase%export_available)then
    status=TLS49_TRANSFER;return
   endif
   work%water_boundary_t(1)=phase%liquid_export_t;work%water_boundary_available(1)=.true.
   work%contact_t(1)=phase%heated%temperature;out%soil_calls=out%soil_calls+1
   call trial_soil_energy08(work,soil);out%last_soil_status=soil%status
   ! Records follow both actual computations: soil packet then its phase;
   ! the actual numerical execution order is phase first.
   if(present(observer))call observer(1,work,soil,properties,prior,active_forcing,initial,phase)
   if(present(observer))call observer(2,work,soil,properties,prior,active_forcing,initial,phase)
   status=TLS49_SOIL
   if(.not.soil%produced)return
   if(any(soil%temperature<0d0).or.any(soil%temperature>50d0))then
    status=TLS49_RANGE;return
   endif
   contact=SCALE*real(k,real128)*(real(soil%temperature(1),real128)-real(phase%heated%temperature,real128))
   call atmosphere_heat49(forcing,phase%heated%temperature,atmos_actual)
   law=real(value,real128)-atmos_actual-contact
   status=TLS49_NUMERIC
   if(.not.ieee_is_finite(law))return
   if(law<0)direction=-1
   if(law>0)direction=1
   if(abs(law)<=NUMERIC_TARGET)direction=0
   if(.not.best_available.or.abs(law)<abs(best_law))then
    best_soil=soil;best_phase=phase;best_x=phase%heated%temperature;best_heat=value
    best_contact=contact;best_law=law;best_rounding=0;best_available=.true.
   endif
   status=TLS49_OK
  end subroutine
  function bottom_water49()result(value)
   real(real128)::value,bottom
   bottom=real(best_soil%temperature(n),real128)
   if(r%water_face(n+1)<0d0)bottom=real(r%water_boundary_t(2),real128)
   value=-cw*real(r%water_face(n+1),real128)*(bottom-ref)
  end function
  function boundary(volume,cp,donor)result(value)
   real(real64),intent(in)::volume(:),donor(2)
   real(real128),intent(in)::cp
   real(real128)::value,top,bottom
   top=real(best_soil%temperature(1),real128);bottom=real(best_soil%temperature(n),real128)
   if(volume(1)>0d0)top=real(donor(1),real128)
   if(volume(n+1)<0d0)bottom=real(donor(2),real128)
   value=cp*real(volume(1),real128)*(top-ref)-cp*real(volume(n+1),real128)*(bottom-ref)
  end function
 end subroutine
 logical function representable(values)result(ok)
  real(real128),intent(in)::values(:)
  integer::i
  ok=.false.
  if(any(.not.ieee_is_finite(values)).or.any(abs(values)>real(huge(1d0),real128)))return
  do i=1,size(values)
   if(abs(real(real(values(i),real64),real128)-values(i))>LIMIT/16)return
  enddo
  ok=.true.
 end function
 pure logical function valid_forcing49(f)result(ok)
  type(atmosphere39_forcing_t),intent(in)::f
  ok=.false.
  if(.not.f%forcing_available.or..not.f%properties_available.or.len_trim(f%owner)==0)return
  if(any(.not.ieee_is_finite([f%shortwave_j_m2,f%longwave_down_j_m2,f%duration_seconds, &
   f%albedo,f%emissivity,f%sigma_j_m2_s_K4,f%air_contact_j_m2_K,f%air_temperature_c])))return
  if(min(f%shortwave_j_m2,f%longwave_down_j_m2,f%air_contact_j_m2_K)<0d0)return
  if(f%duration_seconds<=0d0.or.f%sigma_j_m2_s_K4<=0d0)return
  if(min(f%albedo,f%emissivity)<0d0.or.max(f%albedo,f%emissivity)>1d0)return
  if(f%air_temperature_c<=-273.15d0)return
  ok=.true.
 end function
 pure subroutine atmosphere_heat49(f,temperature,energy,parts)
  type(atmosphere39_forcing_t),intent(in)::f
  real(real64),intent(in)::temperature
  real(real128),optional,intent(out)::parts(4)
  real(real128),intent(out)::energy
  real(real128)::terms(4),kelvin
  kelvin=real(temperature,real128)+273.15_real128
  terms(1)=(1-real(f%albedo,real128))*real(f%shortwave_j_m2,real128)
  terms(2)=real(f%emissivity,real128)*real(f%longwave_down_j_m2,real128)
  terms(3)=real(f%emissivity,real128)*real(f%sigma_j_m2_s_K4,real128)*real(f%duration_seconds,real128)*kelvin**4
  terms(4)=real(f%air_contact_j_m2_K,real128)*(real(f%air_temperature_c,real128)-real(temperature,real128))
  energy=terms(1)+terms(2)-terms(3)+terms(4)
  if(present(parts))parts=terms
 end subroutine
end module
