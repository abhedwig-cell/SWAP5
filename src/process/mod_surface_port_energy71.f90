! Opt-in warm surface closure with independently owned actual liquid/vapor ports.
! No persistent state, water solve, I/O, or change to the phase33 retention route.
module mod_surface_port_energy71
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_pure_water_phase31
 use mod_open_water_phase33,only:open_water33_state_t
 use mod_open_water_ports71
 use mod_surface_water_observation71
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t,query_atmosphere_heat39,AP39_OK
 implicit none
 private
 integer,parameter,public::SP71_OK=0,SP71_INPUT=7111,SP71_MATERIAL=7112,SP71_WATER=7113, &
  SP71_ATMOSPHERE=7114,SP71_RANGE=7115,SP71_NUMERIC=7116,SP71_PHASE=7117
 type,public::surface_port_energy71_result_t
  integer::status=SP71_INPUT,evaluations=0,atmosphere_queries=0,caloric_queries=0,phase_calls=0
  logical::available=.false.
  real(real64)::temperature=0,contact_into_soil=0
  real(real128)::atmosphere=0,atmosphere_parts(4)=0,heat_rounding=0,energy_residual=0,root_residual=0
  type(open_water71_result_t)::phase
 end type
 public::trial_surface_port_energy71,trial_surface_port_energy81
contains
 subroutine trial_surface_port_energy71(p,material,prior,water,a,conductance,dt,soil_t,rain_t,rain_known, &
   max_iterations,out)
  type(pure_water31_properties_t),intent(in)::p
  type(phase_energy13_request_t),intent(in)::material
  type(open_water33_state_t),intent(in)::prior
  type(surface_water71_t),intent(in)::water
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::conductance,soil_t,rain_t
  real(real128),intent(in)::dt
  logical,intent(in)::rain_known
  integer,intent(in)::max_iterations
  type(surface_port_energy71_result_t),intent(out)::out
  call trial_surface_port_energy71_core(p,material,prior,water,a,conductance,dt,soil_t,rain_t,rain_known, &
   max_iterations,out,.false.)
 end subroutine
 subroutine trial_surface_port_energy81(p,material,prior,water,a,conductance,dt,soil_t,rain_t,rain_known, &
   max_iterations,out)
  type(pure_water31_properties_t),intent(in)::p
  type(phase_energy13_request_t),intent(in)::material
  type(open_water33_state_t),intent(in)::prior
  type(surface_water71_t),intent(in)::water
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::conductance,soil_t,rain_t
  real(real128),intent(in)::dt
  logical,intent(in)::rain_known
  integer,intent(in)::max_iterations
  type(surface_port_energy71_result_t),intent(out)::out
  call trial_surface_port_energy71_core(p,material,prior,water,a,conductance,dt,soil_t,rain_t,rain_known, &
   max_iterations,out,.true.)
 end subroutine
 subroutine trial_surface_port_energy71_core(p,material,prior,water,a,conductance,dt,soil_t,rain_t,rain_known, &
   max_iterations,out,cold_soil81)
  type(pure_water31_properties_t),intent(in)::p
  type(phase_energy13_request_t),intent(in)::material
  type(open_water33_state_t),intent(in)::prior
  type(surface_water71_t),intent(in)::water
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::conductance,soil_t,rain_t
  real(real128),intent(in)::dt
  logical,intent(in)::rain_known
  integer,intent(in)::max_iterations
  type(surface_port_energy71_result_t),intent(out)::out
  logical,intent(in)::cold_soil81
  type(open_water71_forcing_t)::f
  type(pure_water31_result_t)::property
  real(real64)::lo,hi,mid,best,contact64
  real(real128)::u0,incoming,left,right,value,best_value,heat,parts(4),contact,hl,hv
  real(real128)::m0,m1,rain,liquid,vapor,net,limit
  integer::i,k
  out=surface_port_energy71_result_t();out%status=SP71_MATERIAL
  call trial_pure_water31(p,pure_water31_state_t(1d0,0d0,0d0),0d0,.true.,property)
  if(property%status/=PW31_OK)return
  if(.not.allocated(material%phase).or..not.allocated(material%cp).or..not.allocated(material%href))return
  if(min(size(material%phase),size(material%cp),size(material%href))<2)return
  if(any(.not.ieee_is_finite([material%cp(:2),material%href(:2),material%tref,material%tmin,material%tmax])))return
  if(any(material%phase(:2)/=[PE_LIQUID,PE_VAPOR]))return
  if(any(material%cp(:2)/=[4180d0,1819d0]).or.any(material%href(:2)/=[0d0,2501000d0]))return
  if(material%tref/=0.or.material%tmin>0.or.material%tmax<p%tmax)return
  out%status=SP71_INPUT
  if(any(.not.ieee_is_finite([conductance,soil_t])))return
  if(.not.ieee_is_finite(dt))return
  if(conductance<=0.or.dt<=0.or.soil_t>p%tmax)return
  if(cold_soil81)then
   ! Only the explicit81 entry admits a cold receiving soil temperature.
   ! The skin and every outgoing liquid donor still remain strictly positive.
   if(soil_t<material%tmin)return
  else
   if(soil_t<=0)return
  endif
  if(max_iterations<1.or.max_iterations>256)return
  if(any(.not.ieee_is_finite([prior%water%liquid,prior%water%ice,prior%water%temperature])))return
  if(prior%water%liquid<0.or.prior%water%ice/=0)return
  if(prior%water%liquid==0)then
   if(prior%temperature_available.or.prior%water%temperature/=0)return
  else
   if(.not.prior%temperature_available)return
   if(prior%water%temperature<=0.or.prior%water%temperature>p%tmax)return
  endif
  out%status=SP71_WATER
  if(.not.water%ready.or.water%nodes<2)return
  if(any(.not.ieee_is_finite([water%pond0_kg_m2,water%pond1_kg_m2,water%rain_kg_m2, &
    water%infiltration_kg_m2,water%runoff_kg_m2,water%pond_evaporation_kg_m2,water%bare_evaporation_kg_m2])))return
  if(min(water%pond0_kg_m2,water%pond1_kg_m2,water%rain_kg_m2,water%infiltration_kg_m2, &
    water%runoff_kg_m2,water%pond_evaporation_kg_m2)<0.or.water%bare_evaporation_kg_m2/=0)return
  m0=real(water%pond0_kg_m2,real128);m1=real(water%pond1_kg_m2,real128)
  rain=real(water%rain_kg_m2,real128);liquid=real(water%infiltration_kg_m2,real128)+real(water%runoff_kg_m2,real128)
  vapor=real(water%pond_evaporation_kg_m2,real128)
  if(abs(m0-real(prior%water%liquid,real128))>real(PE_MASS_LIMIT,real128))return
  if(abs(m1-m0-rain+liquid+vapor)>real(PE_MASS_LIMIT,real128))return
  ! Truly bare skins have a separate existing operator; this helper needs water.
  if(m1+liquid+vapor<=0)return
  out%status=SP71_INPUT
  if(rain>0)then
   if(.not.rain_known)return
   if(.not.ieee_is_finite(rain_t))return
   if(rain_t<=0.or.rain_t>p%tmax)return
  endif
  call enthalpy(1,prior%water%temperature,hl,k);if(k/=PE_OK)return
  u0=m0*hl;incoming=0
  if(rain>0)then
   call enthalpy(1,rain_t,hl,k);if(k/=PE_OK)return
   incoming=rain*hl
  endif
  lo=0;hi=p%tmax;best=0;best_value=huge(best_value)
  call residual(lo,left,k);if(k/=SP71_OK)return
  call residual(hi,right,k);if(k/=SP71_OK)return
  out%status=SP71_RANGE
  if(left>=0.or.right<0)return
  do i=1,max_iterations
   mid=real((real(lo,real128)+real(hi,real128))/2,real64)
   if(mid==lo.or.mid==hi)exit
   call residual(mid,value,k);if(k/=SP71_OK)return
   if(abs(value)<=real(PE_ENERGY_LIMIT,real128)/16384)exit
   if(value>0)then
    hi=mid
   else
    lo=mid
   endif
  enddo
  out%status=SP71_NUMERIC
  if(best<=0.or.abs(best_value)>real(PE_ENERGY_LIMIT,real128)/1024)return
  out%root_residual=best_value
  call query_atmosphere_heat39(a,best,.true.,heat,parts,k);out%atmosphere_queries=out%atmosphere_queries+1
  out%status=SP71_ATMOSPHERE;if(k/=AP39_OK)return
  contact=real(conductance,real128)*dt*(real(best,real128)-real(soil_t,real128))
  limit=real(huge(1d0),real128);out%status=SP71_NUMERIC
  if(.not.ieee_is_finite(contact).or.abs(contact)>limit)return
  contact64=real(contact,real64);net=heat-real(contact64,real128)
  if(.not.ieee_is_finite(net).or.abs(net)>limit)return
  f%known=.true.;f%heat_known=.true.;f%liquid1_known=.true.;f%owner=a%owner
  f%rain=water%rain_kg_m2;f%rain_temperature_known=rain_known
  if(rain>0)f%rain_temperature=rain_t
  f%heat=real(net,real64);f%liquid1=water%pond1_kg_m2
  f%liquid_export=water%infiltration_kg_m2+water%runoff_kg_m2;f%vapor_export=water%pond_evaporation_kg_m2
  call trial_open_water71(p,prior,f,out%phase);out%phase_calls=1
  out%status=SP71_PHASE
  if(out%phase%status/=OW71_OK.or..not.out%phase%candidate_available.or..not.out%phase%export_temperature_available)return
  out%temperature=out%phase%export_temperature
  ! Re-evaluate the physical laws at the actual component temperature. No heat correction.
  call residual(out%temperature,value,k);if(k/=SP71_OK)return
  call query_atmosphere_heat39(a,out%temperature,.true.,heat,parts,k);out%atmosphere_queries=out%atmosphere_queries+1
  out%status=SP71_ATMOSPHERE;if(k/=AP39_OK)return
  out%contact_into_soil=contact64;out%atmosphere=heat;out%atmosphere_parts=parts
  out%heat_rounding=real(f%heat,real128)+real(contact64,real128)-heat
  out%energy_residual=value+real(contact64,real128) &
    -real(conductance,real128)*dt*(real(out%temperature,real128)-real(soil_t,real128))
  out%status=SP71_NUMERIC
  if(max(abs(out%heat_rounding),abs(out%energy_residual),abs(value))>real(PE_ENERGY_LIMIT,real128)/1024)return
  out%status=SP71_OK;out%available=.true.
 contains
  subroutine enthalpy(phase,t,h,code)
   integer,intent(in)::phase
   real(real64),intent(in)::t
   real(real128),intent(out)::h
   integer,intent(out)::code
   call observe_specific_enthalpy_phase_energy13(material,phase,t,.true.,h,code)
   out%caloric_queries=out%caloric_queries+1
   if(code/=PE_OK)out%status=SP71_MATERIAL
  end subroutine
  subroutine residual(t,r,code)
   real(real64),intent(in)::t
   real(real128),intent(out)::r
   integer,intent(out)::code
   real(real128)::e,terms(4),l,v,q
   integer::s
   r=0;code=SP71_MATERIAL
   call enthalpy(1,t,l,s);if(s/=PE_OK)return
   call enthalpy(2,t,v,s);if(s/=PE_OK)return
   call query_atmosphere_heat39(a,t,.true.,e,terms,s);out%atmosphere_queries=out%atmosphere_queries+1
   code=SP71_ATMOSPHERE
   if(s/=AP39_OK)then
    out%status=code;return
   endif
   q=real(conductance,real128)*dt*(real(t,real128)-real(soil_t,real128))
   r=(m1+liquid)*l+vapor*v-u0-incoming-e+q
   out%evaluations=out%evaluations+1;code=SP71_NUMERIC
   if(.not.ieee_is_finite(r))then
    out%status=code;return
   endif
   if(t>0.and.abs(r)<abs(best_value))then
    best=t;best_value=r
   endif
   code=SP71_OK
  end subroutine
 end subroutine
end module
