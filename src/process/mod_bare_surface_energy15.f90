! Massless bare-soil skin, algebraically eliminated into the single E08 solve.
module mod_bare_surface_energy15
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t,soil_energy08_result_t,trial_soil_energy08,E08_ENERGY_LIMIT
 implicit none
 private
 integer,parameter,public::E15_OK=0,E15_INPUT=101,E15_DOMAIN=102,E15_MASS=103,E15_ENERGY=104
 real(real64),parameter::CL=4.18d0,CV=1.819d0,L0=2501d0
 type,public::bare_surface15_forcing_t
  ! All amounts/contacts integrated over the very same accepted water step.
  real(real64)::radiation=0d0,air_contact=0d0,air_temperature=0d0,soil_contact=0d0
  real(real64)::rain=0d0,rain_temperature=0d0,evaporation=0d0,runoff=0d0
  logical::forcing_available=.false.,rain_temperature_available=.false.
  logical::actual_water_fluxes=.false.,bare_massless_domain_declared=.false.
 end type
 type,public::bare_surface15_result_t
  integer::status=E15_INPUT
  logical::produced=.false.,complete_for_bare_soil_contract=.false.,full_swap_energy_complete=.false.
  type(soil_energy08_result_t)::soil
  real(real64)::surface_temperature=0d0,air_energy=0d0,rain_energy=0d0,vapor_energy=0d0,runoff_energy=0d0
  real(real64)::surface_mass_residual=0d0,surface_energy_residual=0d0,combined_energy_residual=0d0
 end type
 public::trial_bare_surface15,trial_partitioned_soil_skin20
contains
 subroutine trial_bare_surface15(r,f,result)
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  type(bare_surface15_result_t),intent(out)::result
  call trial_massless_skin20_core(r,f,result,f%bare_massless_domain_declared)
 end subroutine
 subroutine trial_partitioned_soil_skin20(r,f,under_canopy_domain_declared,result)
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  logical,intent(in)::under_canopy_domain_declared
  type(bare_surface15_result_t),intent(out)::result
  result=bare_surface15_result_t()
  if(f%bare_massless_domain_declared)then
   result%status=E15_DOMAIN;return
  endif
  call trial_massless_skin20_core(r,f,result,under_canopy_domain_declared)
  ! The active-canopy entry never publishes bare-soil or whole-SWAP completeness.
  result%complete_for_bare_soil_contract=.false.
 end subroutine
 subroutine trial_massless_skin20_core(r,f,result,domain_declared)
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  type(bare_surface15_result_t),intent(out)::result
  logical,intent(in)::domain_declared
  type(soil_energy08_request_t)::q
  type(soil_energy08_result_t)::soil
  real(real64)::down,up,a,b,offset,feedback,ts
  real(real128)::mass,air,rain,vapor,runoff,skin,combined,scale,storage,external,cw,cg,c0,c1,ref
  integer::i,n
  result=bare_surface15_result_t()
  if(.not.f%forcing_available.or..not.f%actual_water_fluxes.or..not.domain_declared)return
  if(any(.not.ieee_is_finite([f%radiation,f%air_contact,f%air_temperature,f%soil_contact, &
   f%rain,f%rain_temperature,f%evaporation,f%runoff])))return
  if(any([f%air_contact,f%soil_contact,f%rain,f%evaporation,f%runoff]<0d0))return
  if(f%rain>0d0.and..not.f%rain_temperature_available)return
  if(.not.allocated(r%material).or..not.allocated(r%water_face).or..not.allocated(r%gas_face))return
  if(size(r%material)<1.or.size(r%water_face)<2.or.size(r%gas_face)<2)return
  if(.not.ieee_is_finite(r%water_face(1)))return
  result%status=E15_DOMAIN
  if(r%phase_change_active.or.r%vapor_active.or.r%snow_active.or.r%macro_active.or.r%mechanical_active)return
  ! Fixed E13 liquid/vapor caloric datum; a different datum needs a full catalog.
  if(any(r%material%reference_temperature_c/=0d0).or.any(r%material%liquid_heat_capacity_j_cm3_k/=CL))return
  if(r%heat_into(1)/=0d0.or.r%contact(1)/=0d0.or.r%gas_face(1)/=0d0)return
  if(f%rain>0d0.and.f%rain_temperature<0d0)return
  down=max(r%water_face(1),0d0);up=max(-r%water_face(1),0d0)
  mass=real(f%rain,real128)+real(up,real128)-real(down,real128)-real(f%evaporation,real128)-real(f%runoff,real128)
  scale=max(tiny(1d0),real(f%rain,real128)+real(up,real128)+real(down,real128)+real(f%evaporation,real128)+real(f%runoff,real128))
  result%status=E15_MASS
  if(abs(mass)>min(1.0e-10_real128,128*real(epsilon(1d0),real128)*scale))return
  a=f%air_contact+f%soil_contact+CL*(down+f%runoff)+CV*f%evaporation
  b=f%soil_contact+CL*up
  result%status=E15_INPUT
  if(.not.ieee_is_finite(a).or..not.ieee_is_finite(b).or.a<=0d0)return
  offset=(f%radiation+f%air_contact*f%air_temperature+CL*f%rain*f%rain_temperature-L0*f%evaporation)/a
  feedback=b/a
  if(.not.ieee_is_finite(offset).or..not.ieee_is_finite(feedback))return
  q=r
  q%contact(1)=f%soil_contact;q%contact_t(1)=offset;q%contact_available(1)=.true.
  q%water_boundary_t(1)=offset;q%water_boundary_available(1)=.true.
  call trial_soil_energy08(q,soil,top_surface_feedback=feedback)
  result%status=soil%status
  if(.not.soil%produced)return
  ts=offset+feedback*soil%temperature(1)
  ! Recompute actual external enthalpies, not a compensating energy remainder.
  air=real(f%air_contact,real128)*(real(f%air_temperature,real128)-real(ts,real128))
  rain=real(CL,real128)*real(f%rain,real128)*real(f%rain_temperature,real128)
  vapor=real(f%evaporation,real128)*(real(L0,real128)+real(CV,real128)*real(ts,real128))
  runoff=real(CL,real128)*real(f%runoff,real128)*real(ts,real128)
  skin=real(f%radiation,real128)+air+rain-vapor-runoff- &
   real(soil%conductive_energy(1),real128)-real(soil%water_energy(1),real128)
  ! Full external inventory, without using the solver's closing residual.
  storage=0;external=0;n=size(r%material)
  cw=real(CL,real128);cg=real(r%material(1)%gas_heat_capacity_j_cm3_k,real128);ref=0
  do i=1,n
   c0=real(r%material(i)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%water0(i),real128)+ &
    cg*(real(r%material(i)%theta_sat,real128)-real(r%water0(i),real128))
   c1=real(r%material(i)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%water1(i),real128)+ &
    cg*(real(r%material(i)%theta_sat,real128)-real(r%water1(i),real128))
   storage=storage+real(r%dz(i),real128)*(c1*real(soil%temperature(i),real128)-c0*real(r%temperature0(i),real128))
   if(r%water_in(i)>0d0)external=external+cw*real(r%water_in(i),real128)*real(r%water_source_t(i),real128)
   if(r%gas_in(i)>0d0)external=external+cg*real(r%gas_in(i),real128)*real(r%gas_source_t(i),real128)
   external=external-(cw*real(r%water_out(i),real128)+cg*real(r%gas_out(i),real128))*real(soil%temperature(i),real128)
  end do
  external=external+real(r%heat_into(2),real128)
  if(r%contact(2)>0d0)external=external+real(r%contact(2),real128)*(real(r%contact_t(2),real128)-real(soil%temperature(n),real128))
  if(r%water_face(n+1)<0d0)then
   external=external-cw*real(r%water_face(n+1),real128)*real(r%water_boundary_t(2),real128)
  else
   external=external-cw*real(r%water_face(n+1),real128)*real(soil%temperature(n),real128)
  end if
  if(r%gas_face(n+1)<0d0)then
   external=external-cg*real(r%gas_face(n+1),real128)*real(r%gas_boundary_t(2),real128)
  else
   external=external-cg*real(r%gas_face(n+1),real128)*real(soil%temperature(n),real128)
  end if
  combined=storage-external-real(f%radiation,real128)-air-rain+vapor+runoff
  result%status=E15_ENERGY
  if(.not.ieee_is_finite(skin).or..not.ieee_is_finite(combined))return
  if(abs(skin)>real(E08_ENERGY_LIMIT,real128).or.abs(combined)>real(E08_ENERGY_LIMIT,real128))return
  result%soil=soil;result%surface_temperature=ts
  result%air_energy=real(air,real64);result%rain_energy=real(rain,real64)
  result%vapor_energy=real(vapor,real64);result%runoff_energy=real(runoff,real64)
  result%surface_mass_residual=real(mass,real64);result%surface_energy_residual=real(skin,real64)
  result%combined_energy_residual=real(combined,real64)
  result%status=E15_OK;result%produced=.true.;result%complete_for_bare_soil_contract=.true.
 end subroutine
end module
