! Finite well-mixed liquid surface storage, eliminated into the same E08 solve.
module mod_pond_surface_energy17
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t,soil_energy08_result_t,trial_soil_energy08,E08_ENERGY_LIMIT
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t,trial_bare_surface15
 implicit none
 private
 integer,parameter,public::E17_OK=0,E17_INPUT=171,E17_DOMAIN=172,E17_MASS=173,E17_ENERGY=174
 real(real64),parameter::CL=4.18d0,CV=1.819d0,L0=2501d0
 type,public::pond_surface17_forcing_t
  real(real64)::radiation=0d0,air_contact=0d0,air_temperature=0d0,soil_contact=0d0
  real(real64)::rain=0d0,rain_temperature=0d0,evaporation=0d0,runoff=0d0
  real(real64)::pond0=0d0,pond1=0d0,pond_temperature0=0d0
  logical::forcing_available=.false.,rain_temperature_available=.false.,actual_water_fluxes=.false.
  logical::pond_inventory_available=.false.,initial_temperature_available=.false.
  logical::well_mixed_liquid_domain_declared=.false.
 end type
 type,public::pond_surface17_result_t
  integer::status=E17_INPUT
  logical::produced=.false.,complete_for_pond_contract=.false.,full_swap_energy_complete=.false.
  type(soil_energy08_result_t)::soil
  real(real64)::surface_temperature=0d0,pond_storage_change=0d0
  real(real64)::air_energy=0d0,rain_energy=0d0,vapor_energy=0d0,runoff_energy=0d0
  real(real64)::surface_mass_residual=0d0,surface_energy_residual=0d0,combined_energy_residual=0d0
 end type
 public::trial_pond_surface17
contains
 subroutine trial_pond_surface17(r,f,result)
  type(soil_energy08_request_t),intent(in)::r
  type(pond_surface17_forcing_t),intent(in)::f
  type(pond_surface17_result_t),intent(out)::result
  type(soil_energy08_request_t)::q
  type(soil_energy08_result_t)::soil
  type(bare_surface15_forcing_t)::bare
  type(bare_surface15_result_t)::old
  real(real64)::down,up,a,b,offset,feedback,ts
  real(real128)::mass,scale,air,rain,vapor,runoff,pond_change,skin,combined
  real(real128)::storage,external,c0,c1,cw,cg
  integer::i,n
  result=pond_surface17_result_t()
  if(.not.f%forcing_available.or..not.f%actual_water_fluxes.or..not.f%pond_inventory_available.or. &
   .not.f%well_mixed_liquid_domain_declared)return
  if(any(.not.ieee_is_finite([f%radiation,f%air_contact,f%air_temperature,f%soil_contact, &
   f%rain,f%rain_temperature,f%evaporation,f%runoff,f%pond0,f%pond1,f%pond_temperature0])))return
  if(any([f%air_contact,f%soil_contact,f%rain,f%evaporation,f%runoff,f%pond0,f%pond1]<0d0))return
  if(f%pond0>0d0.and..not.f%initial_temperature_available)return
  if(f%rain>0d0.and..not.f%rain_temperature_available)return
  result%status=E17_DOMAIN
  if(f%pond0>0d0.and.f%pond_temperature0<0d0)return
  if(f%rain>0d0.and.f%rain_temperature<0d0)return
  ! Exact historical massless entry; no alternate zero-storage arithmetic.
  if(f%pond0==0d0.and.f%pond1==0d0)then
   bare%radiation=f%radiation;bare%air_contact=f%air_contact;bare%air_temperature=f%air_temperature
   bare%soil_contact=f%soil_contact;bare%rain=f%rain;bare%rain_temperature=f%rain_temperature
   bare%evaporation=f%evaporation;bare%runoff=f%runoff
   bare%forcing_available=f%forcing_available;bare%rain_temperature_available=f%rain_temperature_available
   bare%actual_water_fluxes=f%actual_water_fluxes;bare%bare_massless_domain_declared=.true.
   call trial_bare_surface15(r,bare,old);result%status=old%status
   if(.not.old%produced)return
   result%soil=old%soil;result%surface_temperature=old%surface_temperature
   result%air_energy=old%air_energy;result%rain_energy=old%rain_energy
   result%vapor_energy=old%vapor_energy;result%runoff_energy=old%runoff_energy
   result%surface_mass_residual=old%surface_mass_residual
   result%surface_energy_residual=old%surface_energy_residual;result%combined_energy_residual=old%combined_energy_residual
   result%produced=.true.;result%complete_for_pond_contract=.true.;return
  end if
  result%status=E17_INPUT
  if(.not.allocated(r%material).or..not.allocated(r%water_face).or..not.allocated(r%gas_face))return
  if(size(r%material)<1.or.size(r%water_face)<2.or.size(r%gas_face)<2)return
  if(.not.ieee_is_finite(r%water_face(1)))return
  result%status=E17_DOMAIN
  if(r%phase_change_active.or.r%vapor_active.or.r%snow_active.or.r%macro_active.or.r%mechanical_active)return
  if(any(r%material%reference_temperature_c/=0d0).or.any(r%material%liquid_heat_capacity_j_cm3_k/=CL))return
  if(r%heat_into(1)/=0d0.or.r%contact(1)/=0d0.or.r%gas_face(1)/=0d0)return
  down=max(r%water_face(1),0d0);up=max(-r%water_face(1),0d0)
  mass=real(f%pond1,real128)-real(f%pond0,real128)-real(f%rain,real128)-real(up,real128)+ &
   real(down,real128)+real(f%evaporation,real128)+real(f%runoff,real128)
  scale=max(tiny(1d0),real(f%pond0,real128)+real(f%pond1,real128)+real(f%rain,real128)+ &
   real(up,real128)+real(down,real128)+real(f%evaporation,real128)+real(f%runoff,real128))
  result%status=E17_MASS
  if(abs(mass)>min(1.0e-10_real128,128*real(epsilon(1d0),real128)*scale))return
  a=CL*f%pond1+f%air_contact+f%soil_contact+CL*(down+f%runoff)+CV*f%evaporation
  b=f%soil_contact+CL*up
  result%status=E17_INPUT
  if(.not.ieee_is_finite(a).or..not.ieee_is_finite(b).or.a<=0d0)return
  offset=(f%radiation+f%air_contact*f%air_temperature+CL*f%rain*f%rain_temperature+ &
   CL*f%pond0*f%pond_temperature0-L0*f%evaporation)/a
  feedback=b/a
  if(.not.ieee_is_finite(offset).or..not.ieee_is_finite(feedback))return
  q=r;q%contact(1)=f%soil_contact;q%contact_t(1)=offset;q%contact_available(1)=.true.
  q%water_boundary_t(1)=offset;q%water_boundary_available(1)=.true.
  call trial_soil_energy08(q,soil,top_surface_feedback=feedback)
  result%status=soil%status
  if(.not.soil%produced)return
  ts=offset+feedback*soil%temperature(1)
  result%status=E17_DOMAIN
  if(.not.ieee_is_finite(ts).or.ts<0d0)return
  cw=real(CL,real128);cg=real(r%material(1)%gas_heat_capacity_j_cm3_k,real128)
  pond_change=cw*(real(f%pond1,real128)*real(ts,real128)-real(f%pond0,real128)*real(f%pond_temperature0,real128))
  air=real(f%air_contact,real128)*(real(f%air_temperature,real128)-real(ts,real128))
  rain=cw*real(f%rain,real128)*real(f%rain_temperature,real128)
  vapor=real(f%evaporation,real128)*(real(L0,real128)+real(CV,real128)*real(ts,real128))
  runoff=cw*real(f%runoff,real128)*real(ts,real128)
  skin=pond_change-real(f%radiation,real128)-air-rain+vapor+runoff+ &
   real(soil%conductive_energy(1),real128)+real(soil%water_energy(1),real128)
  ! Independently re-inventory the complete soil plus pond control volume.
  storage=0;external=0;n=size(r%material)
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
  combined=storage+pond_change-external-real(f%radiation,real128)-air-rain+vapor+runoff
  result%status=E17_ENERGY
  if(.not.ieee_is_finite(skin).or..not.ieee_is_finite(combined))return
  if(abs(skin)>real(E08_ENERGY_LIMIT,real128).or.abs(combined)>real(E08_ENERGY_LIMIT,real128))return
  result%soil=soil;result%surface_temperature=ts;result%pond_storage_change=real(pond_change,real64)
  result%air_energy=real(air,real64);result%rain_energy=real(rain,real64)
  result%vapor_energy=real(vapor,real64);result%runoff_energy=real(runoff,real64)
  result%surface_mass_residual=real(mass,real64);result%surface_energy_residual=real(skin,real64)
  result%combined_energy_residual=real(combined,real64)
  result%status=E17_OK;result%produced=.true.;result%complete_for_pond_contract=.true.
 end subroutine
end module
