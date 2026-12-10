! Caller-owned E51 physical prefix. No original globals, SAVE state or I/O.
module mod_partial_phase51_owner
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:linear_mixture_sensible_storage_parameters_t
 use mod_soil_energy08
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_partial_phase_soil51
 implicit none
 private
 integer,parameter,public::O51_OK=0,O51_INPUT=5121,O51_CONTEXT=5122,O51_PREFIX=5123,O51_PARENT=5124,O51_ENERGY=5125,O51_MASS=5126
 type,public::partial51_context_t
  logical::ready=.false.
  character(64)::identity=''
  real(real64),allocatable::dz(:)
  type(linear_mixture_sensible_storage_parameters_t),allocatable::material(:)
  type(pure_water31_properties_t)::properties
 end type
 type,public::partial51_state_t
  logical::ready=.false.
  character(64)::identity=''
  integer::steps=0
  real(real64)::clock=0,liquid=0
  real(real128)::phase_mass=0,energy_origin=0,energy_exterior=0,mass_origin=0,mass_exterior=0
  real(real64),allocatable::water(:),temperature(:)
 end type
 type,public::partial51_trial_t
  integer::status=O51_INPUT,parent_status=-1,phase_status=-1,phase_calls=0
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  real(real128)::interval_energy=0,origin_energy=0,origin_mass=0,exterior_energy=0,exterior_mass=0
  type(partial51_state_t)::candidate
  type(partial_phase51_result_t)::physical
 end type
 abstract interface
  subroutine phase51_observer_t(properties,prior,active,phase,calls)
   import pure_water31_properties_t,open_water33_state_t,open_water33_forcing_t,open_water33_result_t
   type(pure_water31_properties_t),intent(in)::properties
   type(open_water33_state_t),intent(in)::prior
   type(open_water33_forcing_t),intent(in)::active
   type(open_water33_result_t),intent(in)::phase
   integer,intent(in)::calls
  end subroutine
 end interface
 public::create_partial51,seed_partial51,validate_partial51,preview_partial51,trial_partial51
 public::partial51_energy,partial51_mass,phase51_observer_t
 contains
 logical function valid_context(c)result(ok)
  type(partial51_context_t),intent(in)::c
  integer::i,n
  ok=.false.
  if(.not.c%ready.or.len_trim(c%identity)/=64)return
  do i=1,64
   if(index('0123456789abcdef',c%identity(i:i))==0)return
  enddo
  if(.not.allocated(c%dz).or..not.allocated(c%material))return
  n=size(c%dz);if(n<1.or.n>1000.or.size(c%material)/=n)return
  if(any(.not.ieee_is_finite(c%dz)).or.any(c%dz<=0d0))return
  do i=1,n
   if(.not.c%material(i)%ready())return
   if(c%material(i)%reference_temperature_c/=0d0.or.c%material(i)%liquid_heat_capacity_j_cm3_k/=4.18d0)return
   if(c%material(i)%gas_heat_capacity_j_cm3_k/=c%material(1)%gas_heat_capacity_j_cm3_k)return
  enddo
  if(.not.c%properties%available.or.len_trim(c%properties%owner)==0)return
  if(any(.not.ieee_is_finite([c%properties%ice_cp,c%properties%tmin,c%properties%tmax])))return
  if(c%properties%ice_cp<=0d0.or.c%properties%tmin<=-273.15d0.or.c%properties%tmin>=0d0.or.c%properties%tmax<=0d0)return
  ok=.true.
 end function
 subroutine create_partial51(r,properties,identity,c,status)
  type(soil_energy08_request_t),intent(in)::r
  type(pure_water31_properties_t),intent(in)::properties
  character(*),intent(in)::identity
  type(partial51_context_t),intent(out)::c
  integer,intent(out)::status
  type(partial51_context_t)::candidate
  c=partial51_context_t();status=O51_CONTEXT
  if(.not.allocated(r%dz).or..not.allocated(r%material).or.len_trim(identity)/=64)return
  candidate%ready=.true.;candidate%identity=identity;candidate%dz=r%dz;candidate%material=r%material;candidate%properties=properties
  if(.not.valid_context(candidate))return
  c=candidate;status=O51_OK
 end subroutine
 function partial51_energy(c,s)result(u)
  type(partial51_context_t),intent(in)::c
  type(partial51_state_t),intent(in)::s
  real(real128)::u,capacity
  integer::i
  u=-333580*(s%phase_mass-real(s%liquid,real128))/10000
  do i=1,size(c%dz)
   capacity=real(c%material(i)%solid_heat_capacity_j_cm3_k,real128) &
    +real(c%material(i)%liquid_heat_capacity_j_cm3_k,real128)*real(s%water(i),real128) &
    +real(c%material(i)%gas_heat_capacity_j_cm3_k,real128)*(real(c%material(i)%theta_sat,real128)-real(s%water(i),real128))
   u=u+real(c%dz(i),real128)*capacity*real(s%temperature(i),real128)
  enddo
 end function
 function partial51_mass(c,s)result(m)
  type(partial51_context_t),intent(in)::c
  type(partial51_state_t),intent(in)::s
  real(real128)::m
  m=s%phase_mass+10*sum(real(c%dz,real128)*real(s%water,real128))
 end function
 subroutine validate_partial51(c,s,status)
  type(partial51_context_t),intent(in)::c
  type(partial51_state_t),intent(in)::s
  integer,intent(out)::status
  integer::n
  status=O51_CONTEXT
  if(.not.valid_context(c).or..not.s%ready.or.s%identity/=c%identity)return
  if(.not.allocated(s%water).or..not.allocated(s%temperature))return
  n=size(c%dz);if(size(s%water)/=n.or.size(s%temperature)/=n)return
  status=O51_INPUT
  if(any(.not.ieee_is_finite(s%water)).or.any(.not.ieee_is_finite(s%temperature)))return
  if(any(s%water<0d0).or.any(s%water>c%material%theta_sat).or.any(s%temperature<0d0).or.any(s%temperature>50d0))return
  if(any(.not.ieee_is_finite([s%clock,s%liquid])).or.s%clock<0d0.or.s%liquid<=0d0.or.s%steps<0)return
  if(any(.not.ieee_is_finite([s%phase_mass,s%energy_origin,s%energy_exterior,s%mass_origin,s%mass_exterior])))return
  if(s%phase_mass<=real(s%liquid,real128).or.s%phase_mass-real(s%liquid,real128)>real(huge(1d0),real128))return
  status=O51_PREFIX
  if(abs(partial51_energy(c,s)-s%energy_origin-s%energy_exterior)>1.e-9_real128)return
  if(abs(partial51_mass(c,s)-s%mass_origin-s%mass_exterior)>1.e-12_real128)return
  status=O51_OK
 end subroutine
 subroutine seed_partial51(c,r,phase,clock,s,status)
  type(partial51_context_t),intent(in)::c
  type(soil_energy08_request_t),intent(in)::r
  type(open_water33_state_t),intent(in)::phase
  real(real64),intent(in)::clock
  type(partial51_state_t),intent(out)::s
  integer,intent(out)::status
  type(partial51_state_t)::candidate
  s=partial51_state_t();status=O51_INPUT
  if(.not.valid_context(c))return
  if(.not.allocated(r%water0).or..not.allocated(r%temperature0))return
  if(.not.phase%temperature_available.or.phase%water%temperature/=0d0)return
  if(any(.not.ieee_is_finite([phase%water%liquid,phase%water%ice])).or.min(phase%water%liquid,phase%water%ice)<=0d0)return
  candidate%ready=.true.;candidate%identity=c%identity;candidate%water=r%water0;candidate%temperature=r%temperature0
  if(size(candidate%water)/=size(c%dz).or.size(candidate%temperature)/=size(c%dz))return
  if(any(.not.ieee_is_finite(candidate%water)).or.any(.not.ieee_is_finite(candidate%temperature)))return
  if(any(candidate%water<0d0).or.any(candidate%water>c%material%theta_sat))return
  if(any(candidate%temperature<0d0).or.any(candidate%temperature>50d0))return
  if(.not.ieee_is_finite(clock).or.clock<0d0)return
  candidate%clock=clock;candidate%liquid=phase%water%liquid
  candidate%phase_mass=real(phase%water%liquid,real128)+real(phase%water%ice,real128)
  candidate%energy_origin=partial51_energy(c,candidate);candidate%mass_origin=partial51_mass(c,candidate)
  call validate_partial51(c,candidate,status);if(status/=O51_OK)return
  s=candidate
 end subroutine
 subroutine preview_partial51(c,s,f,a,k,proposal,status)
  type(partial51_context_t),intent(in)::c
  type(partial51_state_t),intent(in)::s
  type(open_water33_forcing_t),intent(in)::f
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::k
  type(partial_phase51_proposal_t),intent(out)::proposal
  integer,intent(out)::status
  type(open_water33_state_t)::caloric
  type(open_water33_forcing_t)::active
  type(open_water33_result_t)::phase
  real(real128)::contact,qa
  proposal=partial_phase51_proposal_t();call validate_partial51(c,s,status);if(status/=O51_OK)return
  caloric=open_water33_state_t(pure_water31_state_t(s%liquid,real(s%phase_mass-real(s%liquid,real128),real64),0d0),.true.)
  call propose_partial_phase51(c%properties,caloric,f,a,k,s%temperature(1),proposal)
  call inspect_partial_phase51(proposal,status,phase,active,contact,qa)
 end subroutine
 subroutine trial_partial51(c,prior,r,f,a,k,clock,dt,out,soil_observer,phase_observer)
  type(partial51_context_t),intent(in)::c
  type(partial51_state_t),intent(in)::prior
  type(soil_energy08_request_t),intent(in)::r
  type(open_water33_forcing_t),intent(in)::f
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::k,clock,dt
  type(partial51_trial_t),intent(out)::out
  procedure(partial51_soil_observer_t),optional::soil_observer
  procedure(phase51_observer_t),optional::phase_observer
  type(partial_phase51_proposal_t)::proposal
  type(partial_phase51_result_t)::heat
  type(partial51_state_t)::candidate
  type(open_water33_state_t)::caloric
  type(open_water33_result_t)::phase
  type(open_water33_forcing_t)::active
  real(real128)::contact,qa,qe,qm,interval,origin,mass
  integer::code,j,n
  out=partial51_trial_t();call validate_partial51(c,prior,code);out%status=code;if(code/=O51_OK)return
  out%status=O51_INPUT
  if(any(.not.ieee_is_finite([clock,dt])).or.clock/=prior%clock.or.dt<=0d0.or.clock+dt<=clock.or..not.ieee_is_finite(clock+dt))return
  if(prior%steps==huge(prior%steps))return
  if(.not.allocated(r%dz).or..not.allocated(r%material).or..not.allocated(r%water0).or..not.allocated(r%temperature0))return
  n=size(c%dz)
  if(any([size(r%dz),size(r%material),size(r%water0),size(r%temperature0)]/=n))return
  if(any(r%dz/=c%dz).or.any(r%water0/=prior%water).or.any(r%temperature0/=prior%temperature))return
  do j=1,n
   if(.not.r%material(j)%ready())return
   if(r%material(j)%theta_sat/=c%material(j)%theta_sat.or. &
    r%material(j)%solid_heat_capacity_j_cm3_k/=c%material(j)%solid_heat_capacity_j_cm3_k.or. &
    r%material(j)%liquid_heat_capacity_j_cm3_k/=c%material(j)%liquid_heat_capacity_j_cm3_k.or. &
    r%material(j)%gas_heat_capacity_j_cm3_k/=c%material(j)%gas_heat_capacity_j_cm3_k.or. &
    r%material(j)%reference_temperature_c/=c%material(j)%reference_temperature_c)return
  enddo
  call preview_partial51(c,prior,f,a,k,proposal,code)
  call inspect_partial_phase51(proposal,out%parent_status,phase,active,contact,qa,out%phase_calls)
  out%phase_status=phase%status
  caloric=open_water33_state_t(pure_water31_state_t(prior%liquid,real(prior%phase_mass-real(prior%liquid,real128),real64),0d0),.true.)
  if(present(phase_observer))call phase_observer(c%properties,caloric,active,phase,out%phase_calls)
  out%status=O51_PARENT;if(code/=PS51_OK)return
  call complete_partial_phase_soil51(proposal,r,heat,soil_observer);out%parent_status=heat%status
  if(.not.heat%produced)return
  candidate=prior;candidate%steps=prior%steps+1;candidate%clock=clock+dt
  candidate%water=heat%request%water1;candidate%temperature=heat%soil%temperature;candidate%liquid=heat%phase%candidate%water%liquid
  candidate%phase_mass=prior%phase_mass+real(f%snow,real128)+real(f%rain,real128) &
   -real(heat%phase%vapor_export,real128)-real(heat%phase%liquid_export,real128)
  qe=heat%exterior/10000
  qm=10*(-real(r%water_face(n+1),real128)+sum(real(r%water_in,real128)-real(r%water_out,real128))) &
   +real(f%snow,real128)+real(f%rain,real128)-real(heat%phase%vapor_export,real128)
  candidate%energy_exterior=prior%energy_exterior+qe;candidate%mass_exterior=prior%mass_exterior+qm
  interval=partial51_energy(c,candidate)-partial51_energy(c,prior)-qe
  origin=partial51_energy(c,candidate)-prior%energy_origin-prior%energy_exterior-qe
  mass=partial51_mass(c,candidate)-prior%mass_origin-prior%mass_exterior-qm
  out%status=O51_ENERGY;if(abs(interval)>1.e-9_real128.or.abs(origin)>1.e-9_real128)return
  out%status=O51_MASS;if(abs(mass)>1.e-12_real128)return
  call validate_partial51(c,candidate,code);out%status=code;if(code/=O51_OK)return
  out%candidate=candidate;out%physical=heat;out%produced=.true.;out%interval_energy=interval;out%origin_energy=origin;out%origin_mass=mass
  out%exterior_energy=qe;out%exterior_mass=qm
 end subroutine
end module
