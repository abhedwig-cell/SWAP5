! Opt-in E52 explicit previous-temperature contact, not a correction of original B1.
module mod_terminal_explicit_soil52
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 implicit none
 private
 integer,parameter,public::TE52_OK=0,TE52_INPUT=5201,TE52_DOMAIN=5202,TE52_PHASE=5203
 integer,parameter,public::TE52_RECEIVER=5204,TE52_SOIL=5205,TE52_ENERGY=5206,TE52_MASS=5207
 real(real128),parameter::SCALE=10000._real128,ELIMIT=1.e-5_real128,MLIMIT=1.e-12_real128
 type,public::terminal_explicit52_proposal_t
  private
  integer::status=TE52_INPUT
  integer::phase_calls=0
  real(real64)::prior_soil_t=0,ice_cp=0
  real(real128)::contact=0,atmosphere=0
  type(open_water33_state_t)::prior
  type(open_water33_forcing_t)::active
  type(open_water33_result_t)::phase
 end type
 abstract interface
  subroutine terminal52_soil_observer_t(request,result)
   import soil_energy08_request_t,soil_energy08_result_t
   type(soil_energy08_request_t),intent(in)::request
   type(soil_energy08_result_t),intent(in)::result
  end subroutine
 end interface
 type,public::terminal_explicit52_result_t
  integer::status=TE52_INPUT
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  type(soil_energy08_request_t)::request
  type(soil_energy08_result_t)::soil
  type(open_water33_result_t)::phase
  real(real128)::soil_change=0,phase_change=0,exterior=0,residual=0,mass_residual=0
  real(real128)::contact=0,atmosphere=0,internal_mass=0,internal_enthalpy=0,heat_rounding=0
 end type
 public::propose_terminal_explicit52,inspect_terminal_explicit52,complete_terminal_explicit_soil52,terminal52_soil_observer_t
 contains
 subroutine propose_terminal_explicit52(properties,prior,open_forcing,forcing,k_step,prior_soil_t,proposal)
  type(pure_water31_properties_t),intent(in)::properties
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::open_forcing
  type(atmosphere39_forcing_t),intent(in)::forcing
  real(real64),intent(in)::k_step,prior_soil_t
  type(terminal_explicit52_proposal_t),intent(out)::proposal
  real(real128)::heat
  proposal=terminal_explicit52_proposal_t()
  if(.not.valid_atmosphere(forcing))return
  if(any(.not.ieee_is_finite([k_step,prior_soil_t,prior%water%temperature,prior%water%liquid,prior%water%ice])))return
  if(.not.ieee_is_finite(open_forcing%heat))return
  if(k_step<0d0.or.prior_soil_t<0d0.or.prior_soil_t>50d0.or.open_forcing%heat/=0d0)return
  proposal%status=TE52_DOMAIN
  if(.not.prior%temperature_available.or.prior%water%temperature/=0d0)return
  if(min(prior%water%liquid,prior%water%ice)<=0d0)return
  proposal%prior=prior;proposal%ice_cp=properties%ice_cp;proposal%prior_soil_t=prior_soil_t
  proposal%contact=SCALE*real(k_step,real128)*real(prior_soil_t,real128)
  proposal%atmosphere=(1-real(forcing%albedo,real128))*real(forcing%shortwave_j_m2,real128) &
   +real(forcing%emissivity,real128)*real(forcing%longwave_down_j_m2,real128) &
   -real(forcing%emissivity,real128)*real(forcing%sigma_j_m2_s_K4,real128)*real(forcing%duration_seconds,real128)*273.15_real128**4 &
   +real(forcing%air_contact_j_m2_K,real128)*real(forcing%air_temperature_c,real128)
  heat=proposal%contact+proposal%atmosphere
  proposal%status=TE52_INPUT
  if(.not.ieee_is_finite(heat).or.abs(heat)>real(huge(1d0),real128))return
  if(abs(real(real(heat,real64),real128)-heat)>ELIMIT/16)return
  proposal%active=open_forcing;proposal%active%heat=real(heat,real64)
  proposal%phase_calls=1
  call trial_open_water33(properties,prior,proposal%active,proposal%phase)
  proposal%status=TE52_PHASE
  if(.not.proposal%phase%candidate_available.or..not.proposal%phase%export_available)return
  proposal%status=TE52_DOMAIN
  ! Complete terminal export only; the empty control volume has no temperature.
  if(proposal%phase%candidate%temperature_available)return
  if(any([proposal%phase%candidate%water%liquid,proposal%phase%candidate%water%ice, &
   proposal%phase%candidate%water%temperature]/=0d0))return
  if(.not.ieee_is_finite(proposal%phase%liquid_export_t))return
  if(proposal%phase%liquid_export<=0d0.or.proposal%phase%liquid_export_t<0d0.or. &
   proposal%phase%liquid_export_t>50d0)return
  proposal%status=TE52_OK
 end subroutine
 subroutine inspect_terminal_explicit52(proposal,status,phase,active,contact,atmosphere,phase_calls)
  type(terminal_explicit52_proposal_t),intent(in)::proposal
  integer,intent(out)::status
  type(open_water33_result_t),intent(out)::phase
  type(open_water33_forcing_t),intent(out)::active
  real(real128),intent(out)::contact,atmosphere
  integer,optional,intent(out)::phase_calls
  status=proposal%status;phase=proposal%phase;active=proposal%active
  contact=proposal%contact;atmosphere=proposal%atmosphere
  if(present(phase_calls))phase_calls=proposal%phase_calls
 end subroutine
 subroutine complete_terminal_explicit_soil52(proposal,r,out,observer)
  type(terminal_explicit52_proposal_t),intent(in)::proposal
  type(soil_energy08_request_t),intent(in)::r
  type(terminal_explicit52_result_t),intent(out)::out
  procedure(terminal52_soil_observer_t),optional::observer
  type(soil_energy08_request_t)::work
  type(soil_energy08_result_t)::soil
  real(real128)::cw,cg,ref,sd,pd,external_soil,incoming,vapor,drain,receive,exterior,whole,wm,tm,rounding
  real(real128)::top,bottom,t
  integer::j,n
  out=terminal_explicit52_result_t();out%status=proposal%status
  if(proposal%status/=TE52_OK)return
  out%status=TE52_RECEIVER
  if(.not.allocated(r%temperature0).or..not.allocated(r%water_face).or..not.allocated(r%material))return
  if(min(size(r%temperature0),size(r%material))<1.or.size(r%water_face)<2)return
  if(.not.ieee_is_finite(r%water_face(1)))return
  if(r%temperature0(1)/=proposal%prior_soil_t)return
  if(any(.not.ieee_is_finite(r%temperature0)).or.any(r%temperature0<0d0).or.any(r%temperature0>50d0))return
  if(r%contact(1)/=0d0.or.r%heat_into(1)/=0d0.or.r%water_boundary_available(1))return
  if(any(r%material%reference_temperature_c/=0d0).or.any(r%material%liquid_heat_capacity_j_cm3_k/=4.18d0))return
  tm=10*real(r%water_face(1),real128)-real(proposal%phase%liquid_export,real128)
  if(abs(tm)>MLIMIT)return
  work=r;work%water_boundary_t(1)=proposal%phase%liquid_export_t;work%water_boundary_available(1)=.true.
  work%heat_into(1)=real(-proposal%contact/SCALE,real64);work%heat_available(1)=.true.
  rounding=SCALE*real(work%heat_into(1),real128)+proposal%contact
  out%status=TE52_ENERGY
  if(abs(rounding)>ELIMIT/16)return
  call trial_soil_energy08(work,soil)
  if(present(observer))call observer(work,soil)
  out%status=TE52_SOIL
  if(.not.soil%produced)return
  if(any(soil%temperature<0d0).or.any(soil%temperature>50d0))return
  n=size(soil%temperature);cw=real(r%material(1)%liquid_heat_capacity_j_cm3_k,real128)
  cg=real(r%material(1)%gas_heat_capacity_j_cm3_k,real128);ref=real(r%material(1)%reference_temperature_c,real128)
  sd=SCALE*(stock(work,work%water1,soil%temperature)-stock(work,work%water0,work%temperature0))
  pd=phase_stock(proposal%phase%candidate%water,proposal%ice_cp)-phase_stock(proposal%prior%water,proposal%ice_cp)
  ! All external soil ports, excluding the internal top heat and liquid transfer.
  external_soil=real(work%heat_into(2),real128)
  if(work%contact(2)>0d0)external_soil=external_soil+real(work%contact(2),real128)* &
   (real(work%contact_t(2),real128)-real(soil%temperature(n),real128))
  bottom=real(soil%temperature(n),real128)
  if(work%water_face(n+1)<0d0)bottom=real(work%water_boundary_t(2),real128)
  external_soil=external_soil-cw*real(work%water_face(n+1),real128)*(bottom-ref)
  top=real(soil%temperature(1),real128);bottom=real(soil%temperature(n),real128)
  if(work%gas_face(1)>0d0)top=real(work%gas_boundary_t(1),real128)
  if(work%gas_face(n+1)<0d0)bottom=real(work%gas_boundary_t(2),real128)
  external_soil=external_soil+cg*(real(work%gas_face(1),real128)*(top-ref)-real(work%gas_face(n+1),real128)*(bottom-ref))
  do j=1,n
   t=real(soil%temperature(j),real128)-ref
   external_soil=external_soil-real(work%water_out(j),real128)*cw*t-real(work%gas_out(j),real128)*cg*t
   if(work%water_in(j)>0d0)external_soil=external_soil+real(work%water_in(j),real128)*cw*(real(work%water_source_t(j),real128)-ref)
   if(work%gas_in(j)>0d0)external_soil=external_soil+real(work%gas_in(j),real128)*cg*(real(work%gas_source_t(j),real128)-ref)
  enddo
  external_soil=SCALE*external_soil
  incoming=0
  if(proposal%active%snow>0d0)incoming=incoming+real(proposal%active%snow,real128)* &
   (-333580+real(proposal%ice_cp,real128)*real(proposal%active%snow_t,real128))
  if(proposal%active%rain>0d0)incoming=incoming+real(proposal%active%rain,real128)*4180*real(proposal%active%rain_t,real128)
  vapor=real(proposal%phase%vapor_export,real128)*(2501000+1819*real(proposal%phase%vapor_export_t,real128))
  drain=real(proposal%phase%liquid_export,real128)*4180*real(proposal%phase%liquid_export_t,real128)
  receive=SCALE*cw*real(work%water_face(1),real128)*(real(work%water_boundary_t(1),real128)-ref)
  exterior=external_soil+proposal%atmosphere+incoming-vapor
  whole=sd+pd-exterior
  out%status=TE52_ENERGY
  if(.not.ieee_is_finite(whole).or.abs(whole)>ELIMIT.or.abs(receive-drain)>ELIMIT)return
  wm=10*sum(real(work%dz,real128)*(real(work%water1,real128)-real(work%water0,real128))) &
   -10*(-real(work%water_face(n+1),real128)+sum(real(work%water_in,real128)-real(work%water_out,real128))) &
   +real(proposal%phase%candidate%water%liquid,real128)+real(proposal%phase%candidate%water%ice,real128) &
   -real(proposal%prior%water%liquid,real128)-real(proposal%prior%water%ice,real128) &
   -real(proposal%active%snow,real128)-real(proposal%active%rain,real128)+real(proposal%phase%vapor_export,real128)
  out%status=TE52_MASS
  if(.not.ieee_is_finite(wm).or.abs(wm)>MLIMIT)return
  out%request=work;out%soil=soil;out%phase=proposal%phase;out%produced=.true.;out%status=TE52_OK
  out%soil_change=sd;out%phase_change=pd;out%exterior=exterior;out%residual=whole;out%mass_residual=wm
  out%contact=proposal%contact;out%atmosphere=proposal%atmosphere;out%internal_mass=tm
  out%internal_enthalpy=receive-drain;out%heat_rounding=rounding
 end subroutine
 pure function stock(r,water,temperature)result(u)
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::water(:),temperature(:)
  real(real128)::u,capacity
  integer::i
  u=0
  do i=1,size(water)
   capacity=real(r%material(i)%solid_heat_capacity_j_cm3_k,real128) &
    +real(r%material(i)%liquid_heat_capacity_j_cm3_k,real128)*real(water(i),real128) &
    +real(r%material(i)%gas_heat_capacity_j_cm3_k,real128)*(real(r%material(i)%theta_sat,real128)-real(water(i),real128))
   u=u+real(r%dz(i),real128)*capacity*(real(temperature(i),real128)-real(r%material(i)%reference_temperature_c,real128))
  enddo
 end function
 pure function phase_stock(s,cp)result(u)
  type(pure_water31_state_t),intent(in)::s
  real(real64),intent(in)::cp
  real(real128)::u
  u=real(s%liquid,real128)*4180*real(s%temperature,real128) &
   +real(s%ice,real128)*(-333580+real(cp,real128)*real(s%temperature,real128))
 end function
 pure logical function valid_atmosphere(f)result(ok)
  type(atmosphere39_forcing_t),intent(in)::f
  ok=.false.
  if(.not.f%forcing_available.or..not.f%properties_available.or.len_trim(f%owner)==0)return
  if(any(.not.ieee_is_finite([f%shortwave_j_m2,f%longwave_down_j_m2,f%duration_seconds,f%albedo,f%emissivity, &
   f%sigma_j_m2_s_K4,f%air_contact_j_m2_K,f%air_temperature_c])))return
  if(min(f%shortwave_j_m2,f%longwave_down_j_m2,f%air_contact_j_m2_K)<0d0)return
  if(f%duration_seconds<=0d0.or.f%sigma_j_m2_s_K4<=0d0.or.f%air_temperature_c<=-273.15d0)return
  if(min(f%albedo,f%emissivity)<0d0.or.max(f%albedo,f%emissivity)>1d0)return
  ok=.true.
 end function
end module
