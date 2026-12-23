! Explicit atmosphere boundary and two storage volumes. Original components remain literal.
module mod_atmosphere_phase_soil39
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08
 use mod_pure_water_phase31
 implicit none
 private
 integer,parameter,public::AP39_OK=0,AP39_INPUT=3901,AP39_SOIL=3902,AP39_PHASE=3903
 integer,parameter,public::AP39_RANGE=3904,AP39_NUMERIC=3905,AP39_ENERGY=3906
 real(real128),parameter::SCALE=10000.0_real128,LIMIT=1.e-5_real128
 type,public::atmosphere39_forcing_t
  real(real64)::shortwave_j_m2=0,longwave_down_j_m2=0,duration_seconds=0
  real(real64)::albedo=0,emissivity=0,sigma_j_m2_s_K4=0
  real(real64)::air_contact_j_m2_K=0,air_temperature_c=0
  logical::forcing_available=.false.,properties_available=.false.
  character(128)::owner=''
 end type
 type,public::atmosphere_phase_soil39_result_t
  integer::status=AP39_INPUT,soil_calls=0,phase_calls=0,scalar_iterations=0
  integer::last_soil_status=-1,last_phase_status=-1 ! Not attempted is not parent OK.
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  type(soil_energy08_result_t)::soil
  type(pure_water31_result_t)::phase
  real(real64)::contact_temperature_used=0,contact_into_phase_j_m2=0
  real(real64)::contact_law_residual_j_m2=0,heat_rounding_residual_j_m2=0
  real(real64)::soil_inventory_change_j_m2=0,phase_inventory_change_j_m2=0
  real(real64)::external_soil_energy_j_m2=0,external_phase_heat_j_m2=0,combined_residual_j_m2=0
  real(real64)::absorbed_shortwave_j_m2=0,absorbed_longwave_j_m2=0,outgoing_longwave_j_m2=0,sensible_air_j_m2=0
  real(real64)::atmosphere_law_residual_j_m2=0,combined_temperature_law_residual_j_m2=0
 end type
 abstract interface
  subroutine atmosphere_phase_soil39_observer_t(stage,request,soil,properties,prior,heat,phase)
   import real64,soil_energy08_request_t,soil_energy08_result_t,pure_water31_properties_t
   import pure_water31_state_t,pure_water31_result_t
   integer,intent(in)::stage
   type(soil_energy08_request_t),intent(in)::request
   type(soil_energy08_result_t),intent(in)::soil
   type(pure_water31_properties_t),intent(in)::properties
   type(pure_water31_state_t),intent(in)::prior
   real(real64),intent(in)::heat
   type(pure_water31_result_t),intent(in)::phase
  end subroutine
 end interface
 public::atmosphere_phase_soil39_observer_t
 public::trial_atmosphere_phase_soil39
 public::query_atmosphere_heat39
 contains
 subroutine trial_atmosphere_phase_soil39(r,properties,prior,forcing,k,out,observer)
  type(soil_energy08_request_t),intent(in)::r
  type(pure_water31_properties_t),intent(in)::properties
  type(pure_water31_state_t),intent(in)::prior
  type(atmosphere39_forcing_t),intent(in)::forcing
  real(real64),intent(in)::k
  type(atmosphere_phase_soil39_result_t),intent(out)::out
  procedure(atmosphere_phase_soil39_observer_t),optional::observer
  type(soil_energy08_request_t)::work
  type(soil_energy08_result_t)::soil,best_soil
  type(pure_water31_result_t)::phase,best_phase,initial
  real(real64)::lo,hi,best_x,mid,rounded_heat
  real(real128)::contact,best_contact,law,best_law,rounding,best_rounding,soil_change,phase_change,exterior,whole
  real(real128)::cw,cg,ref,t,capacity,old_stock,new_stock,atmos_used,atmos_actual,atmos_terms(4),contact_law
  integer::code,sign0,signlo,signhi,signmid,j,n,iteration
  logical::best_available
  out=atmosphere_phase_soil39_result_t();best_available=.false.;best_law=huge(1.0_real128)
  if(.not.valid_forcing39(forcing))return
  if(.not.ieee_is_finite(properties%tmin).or.properties%tmin<=-273.15d0)return
  if(.not.ieee_is_finite(k).or.k<0d0)return
  if(r%contact(1)/=0d0)return ! Caller cannot lose an independently owned top contact.
  call trial_pure_water31(properties,prior,0d0,.true.,initial);out%phase_calls=out%phase_calls+1
  if(present(observer))call observer(0,r,soil,properties,prior,0d0,initial)
  out%last_phase_status=initial%status
  if(.not.initial%candidate_available)then
   out%status=AP39_PHASE;return
  endif
  ! Guard only the newly introduced product before invoking the unchanged parent.
  if(real(k,real128)*max(abs(real(properties%tmin,real128)),abs(real(properties%tmax,real128))) &
     >real(huge(1d0),real128)/4)then
   out%status=AP39_NUMERIC;return
  endif
  work=r;work%contact(1)=k;work%contact_available(1)=.true.
  if(k==0d0.and.forcing%air_contact_j_m2_K==0d0.and.forcing%emissivity==0d0)then
   call evaluate(prior%temperature,sign0,code)
   if(code/=AP39_OK)then
    out%status=code;return
   endif
   if(.not.best_available)then
    out%status=AP39_PHASE;return
   endif
  else
   ! An exact zero-C coexistence root needs no fictitious temperature iteration.
   call evaluate(0d0,sign0,code)
   if(code/=AP39_OK)then
    out%status=code;return
   endif
   if(sign0/=0)then
    lo=properties%tmin;hi=properties%tmax
    call evaluate(lo,signlo,code)
    if(code/=AP39_OK)then
     out%status=code;return
    endif
    call evaluate(hi,signhi,code)
    if(code/=AP39_OK)then
     out%status=code;return
    endif
    if(signlo<0.or.signhi>0)then
     out%status=AP39_RANGE;return
    endif
    if(signlo/=0.and.signhi/=0)then
     do iteration=1,96
      mid=lo/2d0+hi/2d0
      if(mid==lo.or.mid==hi)exit
      out%scalar_iterations=iteration
      call evaluate(mid,signmid,code)
      if(code/=AP39_OK)then
       out%status=code;return
      endif
      if(signmid==0)exit
      if(signmid>0)then
       lo=mid
      else
       hi=mid
      endif
     enddo
    endif
   endif
  endif
  out%status=AP39_NUMERIC
  if(.not.best_available)return
  if(abs(best_law)>LIMIT.or.abs(best_rounding)>LIMIT)return
  ! Fresh full inventories and real exterior amounts, not parent residual sums.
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
  old_stock=real(prior%liquid,real128)*real(PW31_LIQUID_CP,real128)*real(prior%temperature,real128) &
   +real(prior%ice,real128)*(-real(PW31_FUSION,real128)+real(properties%ice_cp,real128)*real(prior%temperature,real128))
  new_stock=real(best_phase%candidate%liquid,real128)*real(PW31_LIQUID_CP,real128)*real(best_phase%candidate%temperature,real128) &
   +real(best_phase%candidate%ice,real128)*(-real(PW31_FUSION,real128) &
    +real(properties%ice_cp,real128)*real(best_phase%candidate%temperature,real128))
  phase_change=new_stock-old_stock
  exterior=real(r%heat_into(1),real128)+real(r%heat_into(2),real128)
  if(r%contact(2)>0d0)exterior=exterior+real(r%contact(2),real128)* &
   (real(r%contact_t(2),real128)-real(best_soil%temperature(n),real128))
  exterior=exterior+boundary(r%water_face,cw,r%water_boundary_t)+boundary(r%gas_face,cg,r%gas_boundary_t)
  do j=1,n
   t=real(best_soil%temperature(j),real128)-ref
   exterior=exterior-real(r%water_out(j),real128)*cw*t-real(r%gas_out(j),real128)*cg*t
   if(r%water_in(j)>0d0)exterior=exterior+real(r%water_in(j),real128)*cw*(real(r%water_source_t(j),real128)-ref)
   if(r%gas_in(j)>0d0)exterior=exterior+real(r%gas_in(j),real128)*cg*(real(r%gas_source_t(j),real128)-ref)
  enddo
  call atmosphere_heat39(forcing,best_x,atmos_used)
  call atmosphere_heat39(forcing,best_phase%candidate%temperature,atmos_actual,atmos_terms)
  contact_law=SCALE*real(k,real128)*(real(best_phase%candidate%temperature,real128)-real(best_x,real128))
  exterior=SCALE*exterior;whole=soil_change+phase_change-exterior-atmos_actual
  out%status=AP39_ENERGY
  if(.not.ieee_is_finite(whole).or.abs(whole)>LIMIT)return
  if(abs(contact_law)>LIMIT.or.abs(atmos_actual-atmos_used)>LIMIT)return
  if(.not.representable([soil_change,phase_change,exterior,whole,best_contact,best_law,best_rounding,atmos_actual,atmos_terms]))then
   out%status=AP39_NUMERIC;return
  endif
  out%soil=best_soil;out%phase=best_phase;out%contact_temperature_used=best_x
  out%contact_into_phase_j_m2=real(best_contact,real64);out%contact_law_residual_j_m2=real(contact_law,real64)
  out%combined_temperature_law_residual_j_m2=real(best_law,real64)
  out%atmosphere_law_residual_j_m2=real(atmos_actual-atmos_used,real64)
  out%heat_rounding_residual_j_m2=real(best_rounding,real64)
  out%soil_inventory_change_j_m2=real(soil_change,real64);out%phase_inventory_change_j_m2=real(phase_change,real64)
  out%external_soil_energy_j_m2=real(exterior,real64);out%external_phase_heat_j_m2=real(atmos_actual,real64)
  out%absorbed_shortwave_j_m2=real(atmos_terms(1),real64);out%absorbed_longwave_j_m2=real(atmos_terms(2),real64)
  out%outgoing_longwave_j_m2=real(atmos_terms(3),real64);out%sensible_air_j_m2=real(atmos_terms(4),real64)
  out%combined_residual_j_m2=real(whole,real64);out%produced=.true.;out%status=AP39_OK
  contains
  subroutine evaluate(value,direction,status)
   real(real64),intent(in)::value
   integer,intent(out)::direction,status
   real(real128)::total,atmos0,atmos1
   work%contact_t(1)=value;out%soil_calls=out%soil_calls+1
   call trial_soil_energy08(work,soil);out%last_soil_status=soil%status
   phase=pure_water31_result_t()
   ! Optional caller-owned read-only observer. Stage1 has no active phase heat.
   if(present(observer))call observer(1,work,soil,properties,prior,0d0,phase)
   status=AP39_SOIL;direction=0
   if(.not.soil%produced)return
   contact=SCALE*real(k,real128)*(real(soil%temperature(1),real128)-real(value,real128))
   call atmosphere_heat39(forcing,value,atmos0)
   total=atmos0+contact;status=AP39_NUMERIC
   if(.not.ieee_is_finite(total).or.abs(total)>real(huge(1d0),real128))return
   rounded_heat=real(total,real64);rounding=real(rounded_heat,real128)-total
   out%phase_calls=out%phase_calls+1
   call trial_pure_water31(properties,prior,rounded_heat,.true.,phase);out%last_phase_status=phase%status
   if(present(observer))call observer(2,work,soil,properties,prior,rounded_heat,phase)
   status=AP39_PHASE
   if(.not.phase%candidate_available)then
    ! A stable typed domain refusal brackets by monotone heat direction only.
    ! Its unavailable candidate is never read, accepted or substituted.
    if(phase%status==PW31_RANGE.and.rounded_heat/=0d0)then
     direction=merge(1,-1,rounded_heat>0d0);status=AP39_OK
    endif
    return
   endif
   call atmosphere_heat39(forcing,phase%candidate%temperature,atmos1)
   law=SCALE*real(k,real128)*(real(phase%candidate%temperature,real128)-real(value,real128))-(atmos1-atmos0)
   direction=0
   if(phase%candidate%temperature>value)direction=1
   if(phase%candidate%temperature<value)direction=-1
   if(.not.best_available.or.abs(law)<abs(best_law))then
    best_soil=soil;best_phase=phase;best_x=value;best_contact=contact;best_law=law;best_rounding=rounding
    best_available=.true.
   endif
   status=AP39_OK
  end subroutine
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
 pure logical function valid_forcing39(f)result(ok)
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
 pure subroutine atmosphere_heat39(f,temperature,energy,parts)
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
 subroutine query_atmosphere_heat39(forcing,temperature,temperature_known,energy,parts,status)
  type(atmosphere39_forcing_t),intent(in)::forcing
  real(real64),intent(in)::temperature
  logical,intent(in)::temperature_known
  real(real128),intent(out)::energy,parts(4)
  integer,intent(out)::status
  real(real128)::value,terms(4)
  energy=0;parts=0;status=AP39_INPUT
  if(.not.valid_forcing39(forcing).or..not.temperature_known)return
  if(.not.ieee_is_finite(temperature).or.temperature<=-273.15d0)return
  call atmosphere_heat39(forcing,temperature,value,terms)
  status=AP39_NUMERIC
  if(any(.not.ieee_is_finite([value,terms])))return
  energy=value;parts=terms;status=AP39_OK
 end subroutine
end module
