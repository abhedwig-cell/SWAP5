! Caller-owned E52 transition prefix. No original globals, SAVE state or I/O.
module mod_transition52_owner
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:linear_mixture_sensible_storage_parameters_t
 use mod_soil_energy08
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_terminal_explicit_soil52
 use mod_partial_phase_soil51
 implicit none
 private
 integer,parameter,public::T52_OK=0,T52_INPUT=5221,T52_CONTEXT=5222,T52_PREFIX=5223,T52_PARENT=5224,T52_ENERGY=5225,T52_MASS=5226
 integer,parameter,public::T52_BRANCH=5227,T52_PARTIAL=1,T52_TERMINAL=2,T52_BARE=3
 type,public::transition52_context_t
  logical::ready=.false.
  character(64)::identity=''
  real(real64),allocatable::dz(:)
  type(linear_mixture_sensible_storage_parameters_t),allocatable::material(:)
  type(pure_water31_properties_t)::properties
 end type
 type,public::transition52_state_t
  logical::ready=.false.,phase_empty=.false.
  character(64)::identity=''
  integer::steps=0
  real(real64)::clock=0,liquid=0
  real(real128)::phase_mass_balance=0,energy_origin=0,energy_exterior=0,mass_origin=0,mass_exterior=0
  real(real64),allocatable::water(:),temperature(:)
 end type
 type,public::transition52_trial_t
  integer::status=T52_INPUT,parent_status=-1,phase_status=-1,phase_calls=0
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  real(real128)::interval_energy=0,origin_energy=0,origin_mass=0,exterior_energy=0,exterior_mass=0
  type(transition52_state_t)::candidate
  type(partial_phase51_result_t)::physical
  type(terminal_explicit52_result_t)::terminal
  type(soil_energy08_result_t)::bare
  integer::mode=0
 end type
 abstract interface
  subroutine phase52_observer_t(properties,prior,active,phase,calls)
   import pure_water31_properties_t,open_water33_state_t,open_water33_forcing_t,open_water33_result_t
   type(pure_water31_properties_t),intent(in)::properties
   type(open_water33_state_t),intent(in)::prior
   type(open_water33_forcing_t),intent(in)::active
   type(open_water33_result_t),intent(in)::phase
   integer,intent(in)::calls
  end subroutine
 end interface
 public::create_transition52,seed_transition52,validate_transition52,preview_transition52,trial_transition52
 public::transition52_energy,transition52_mass,phase52_observer_t
 contains
 logical function valid_context(c)result(ok)
  type(transition52_context_t),intent(in)::c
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
 subroutine create_transition52(r,properties,identity,c,status)
  type(soil_energy08_request_t),intent(in)::r
  type(pure_water31_properties_t),intent(in)::properties
  character(*),intent(in)::identity
  type(transition52_context_t),intent(out)::c
  integer,intent(out)::status
  type(transition52_context_t)::candidate
  c=transition52_context_t();status=T52_CONTEXT
  if(.not.allocated(r%dz).or..not.allocated(r%material).or.len_trim(identity)/=64)return
  candidate%ready=.true.;candidate%identity=identity;candidate%dz=r%dz;candidate%material=r%material;candidate%properties=properties
  if(.not.valid_context(candidate))return
  c=candidate;status=T52_OK
 end subroutine
 function transition52_energy(c,s)result(u)
  type(transition52_context_t),intent(in)::c
  type(transition52_state_t),intent(in)::s
  real(real128)::u,capacity
  integer::i
  u=0
  if(.not.s%phase_empty)u=-333580*(s%phase_mass_balance-real(s%liquid,real128))/10000
  do i=1,size(c%dz)
   capacity=real(c%material(i)%solid_heat_capacity_j_cm3_k,real128) &
    +real(c%material(i)%liquid_heat_capacity_j_cm3_k,real128)*real(s%water(i),real128) &
    +real(c%material(i)%gas_heat_capacity_j_cm3_k,real128)*(real(c%material(i)%theta_sat,real128)-real(s%water(i),real128))
   u=u+real(c%dz(i),real128)*capacity*real(s%temperature(i),real128)
  enddo
 end function
 function transition52_mass(c,s)result(m)
  type(transition52_context_t),intent(in)::c
  type(transition52_state_t),intent(in)::s
  real(real128)::m
  m=10*sum(real(c%dz,real128)*real(s%water,real128))
  if(.not.s%phase_empty)m=m+s%phase_mass_balance
 end function
 subroutine validate_transition52(c,s,status)
  type(transition52_context_t),intent(in)::c
  type(transition52_state_t),intent(in)::s
  integer,intent(out)::status
  integer::n
  status=T52_CONTEXT
  if(.not.valid_context(c).or..not.s%ready.or.s%identity/=c%identity)return
  if(.not.allocated(s%water).or..not.allocated(s%temperature))return
  n=size(c%dz);if(size(s%water)/=n.or.size(s%temperature)/=n)return
  status=T52_INPUT
  if(any(.not.ieee_is_finite(s%water)).or.any(.not.ieee_is_finite(s%temperature)))return
  if(any(s%water<0d0).or.any(s%water>c%material%theta_sat).or.any(s%temperature<0d0).or.any(s%temperature>50d0))return
  if(any(.not.ieee_is_finite([s%clock,s%liquid])).or.s%clock<0d0.or.s%liquid<0d0.or.s%steps<0)return
  if(any(.not.ieee_is_finite([s%phase_mass_balance,s%energy_origin,s%energy_exterior,s%mass_origin,s%mass_exterior])))return
  if(s%phase_empty)then
   if(s%liquid/=0d0.or.abs(s%phase_mass_balance)>1.e-12_real128)return
  else
   if(s%liquid<=0d0.or.s%phase_mass_balance<=real(s%liquid,real128))return
   if(s%phase_mass_balance-real(s%liquid,real128)>real(huge(1d0),real128))return
  endif
  status=T52_PREFIX
  if(abs(transition52_energy(c,s)-s%energy_origin-s%energy_exterior)>1.e-9_real128)return
  if(abs(transition52_mass(c,s)-s%mass_origin-s%mass_exterior)>1.e-12_real128)return
  status=T52_OK
 end subroutine
 subroutine seed_transition52(c,r,phase,clock,s,status)
  type(transition52_context_t),intent(in)::c
  type(soil_energy08_request_t),intent(in)::r
  type(open_water33_state_t),intent(in)::phase
  real(real64),intent(in)::clock
  type(transition52_state_t),intent(out)::s
  integer,intent(out)::status
  type(transition52_state_t)::candidate
  s=transition52_state_t();status=T52_INPUT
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
  candidate%phase_mass_balance=real(phase%water%liquid,real128)+real(phase%water%ice,real128)
  candidate%energy_origin=transition52_energy(c,candidate);candidate%mass_origin=transition52_mass(c,candidate)
  call validate_transition52(c,candidate,status);if(status/=T52_OK)return
  s=candidate
 end subroutine
 subroutine preview_transition52(c,s,f,a,k,mode,phase,active,contact,qa,status)
  type(transition52_context_t),intent(in)::c
  type(transition52_state_t),intent(in)::s
  type(open_water33_forcing_t),intent(in)::f
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::k
  integer,intent(in)::mode
  type(open_water33_result_t),intent(out)::phase
  type(open_water33_forcing_t),intent(out)::active
  real(real128),intent(out)::contact,qa
  integer,intent(out)::status
  type(open_water33_state_t)::caloric
  type(partial_phase51_proposal_t)::partial
  type(terminal_explicit52_proposal_t)::terminal
  phase=open_water33_result_t();active=open_water33_forcing_t();contact=0;qa=0
  call validate_transition52(c,s,status);if(status/=T52_OK)return
  status=T52_BRANCH
  if(s%phase_empty.or.(mode/=T52_PARTIAL.and.mode/=T52_TERMINAL))return
  caloric=open_water33_state_t(pure_water31_state_t(s%liquid,real(s%phase_mass_balance-real(s%liquid,real128),real64),0d0),.true.)
  if(mode==T52_PARTIAL)then
   call propose_partial_phase51(c%properties,caloric,f,a,k,s%temperature(1),partial)
   call inspect_partial_phase51(partial,status,phase,active,contact,qa)
  else
   call propose_terminal_explicit52(c%properties,caloric,f,a,k,s%temperature(1),terminal)
   call inspect_terminal_explicit52(terminal,status,phase,active,contact,qa)
  endif
 end subroutine
 subroutine trial_transition52(c,prior,r,f,a,k,clock,dt,mode,out,soil_observer,phase_observer)
  type(transition52_context_t),intent(in)::c
  type(transition52_state_t),intent(in)::prior
  type(soil_energy08_request_t),intent(in)::r
  type(open_water33_forcing_t),intent(in)::f
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::k,clock,dt
  integer,intent(in)::mode
  type(transition52_trial_t),intent(out)::out
  procedure(transition52_soil_observer_t),optional::soil_observer
  procedure(phase52_observer_t),optional::phase_observer
  type(partial_phase51_proposal_t)::proposal
  type(partial_phase51_result_t)::heat
  type(terminal_explicit52_proposal_t)::terminal_proposal
  type(terminal_explicit52_result_t)::terminal_heat
  type(soil_energy08_result_t)::bare
  type(soil_energy08_request_t)::actual
  type(transition52_state_t)::candidate
  type(open_water33_state_t)::caloric
  type(open_water33_result_t)::phase
  type(open_water33_forcing_t)::active
  real(real128)::contact,qa,qe,qm,interval,origin,mass
  integer::code,j,n
  out=transition52_trial_t();call validate_transition52(c,prior,code);out%status=code;if(code/=T52_OK)return
  out%status=T52_INPUT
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
  out%mode=mode;out%status=T52_BRANCH
  if(mode<T52_PARTIAL.or.mode>T52_BARE)return
  if(prior%phase_empty.neqv.(mode==T52_BARE))return
  candidate=prior;candidate%steps=prior%steps+1;candidate%clock=clock+dt
  if(mode==T52_BARE)then
   ! Explicit E08 boundary forcing is the sole bare owner. No phase demand is dropped.
   if(.not.ieee_is_finite(k).or.k/=0d0)return
   if(any(.not.ieee_is_finite([f%snow,f%rain,f%heat,f%sublimation])))return
   if(any([f%snow,f%rain,f%heat,f%sublimation]/=0d0).or.f%available)return
   if(a%forcing_available.or.a%properties_available)return
   if(any(.not.ieee_is_finite([a%shortwave_j_m2,a%longwave_down_j_m2,a%air_contact_j_m2_K])))return
   if(any([a%shortwave_j_m2,a%longwave_down_j_m2,a%air_contact_j_m2_K]/=0d0))return
   call trial_soil_energy08(r,bare)
   if(present(soil_observer))call soil_observer(r,bare)
   out%status=T52_PARENT;out%parent_status=bare%status
   if(.not.bare%produced)return
   if(any(bare%temperature<0d0).or.any(bare%temperature>50d0))return
   candidate%water=r%water1;candidate%temperature=bare%temperature
   qe=bare_exterior52(r,bare%temperature)
   qm=10*(real(r%water_face(1),real128)-real(r%water_face(n+1),real128) &
    +sum(real(r%water_in,real128)-real(r%water_out,real128)))
  else
   caloric=open_water33_state_t(pure_water31_state_t(prior%liquid,real(prior%phase_mass_balance-real(prior%liquid,real128),real64),0d0),.true.)
   if(mode==T52_PARTIAL)then
    call propose_partial_phase51(c%properties,caloric,f,a,k,prior%temperature(1),proposal)
    call inspect_partial_phase51(proposal,code,phase,active,contact,qa,out%phase_calls)
   else
    call propose_terminal_explicit52(c%properties,caloric,f,a,k,prior%temperature(1),terminal_proposal)
    call inspect_terminal_explicit52(terminal_proposal,code,phase,active,contact,qa,out%phase_calls)
   endif
   out%parent_status=code;out%phase_status=phase%status
   if(present(phase_observer))call phase_observer(c%properties,caloric,active,phase,out%phase_calls)
   out%status=T52_PARENT;if(code/=0)return
   if(mode==T52_PARTIAL)then
    call complete_partial_phase_soil51(proposal,r,heat,soil_observer);out%parent_status=heat%status
    if(.not.heat%produced)return
    actual=heat%request;qe=heat%exterior/10000;candidate%temperature=heat%soil%temperature
   else
    call complete_terminal_explicit_soil52(terminal_proposal,r,terminal_heat,soil_observer);out%parent_status=terminal_heat%status
    if(.not.terminal_heat%produced)return
    actual=terminal_heat%request;qe=terminal_heat%exterior/10000;candidate%temperature=terminal_heat%soil%temperature
   endif
   candidate%water=actual%water1;candidate%liquid=phase%candidate%water%liquid
   candidate%phase_empty=mode==T52_TERMINAL
   ! Preserve the actual-port bookkeeping. An empty parent's rounding discrepancy
   ! remains signed and visible; it is never an available physical phase stock.
   candidate%phase_mass_balance=prior%phase_mass_balance+real(f%snow,real128)+real(f%rain,real128) &
    -real(phase%vapor_export,real128)-real(phase%liquid_export,real128)
   qm=10*(-real(r%water_face(n+1),real128)+sum(real(r%water_in,real128)-real(r%water_out,real128))) &
    +real(f%snow,real128)+real(f%rain,real128)-real(phase%vapor_export,real128)
  endif
  candidate%energy_exterior=prior%energy_exterior+qe;candidate%mass_exterior=prior%mass_exterior+qm
  interval=transition52_energy(c,candidate)-transition52_energy(c,prior)-qe
  origin=transition52_energy(c,candidate)-prior%energy_origin-prior%energy_exterior-qe
  mass=transition52_mass(c,candidate)-prior%mass_origin-prior%mass_exterior-qm
  out%status=T52_ENERGY;if(abs(interval)>1.e-9_real128.or.abs(origin)>1.e-9_real128)return
  out%status=T52_MASS;if(abs(mass)>1.e-12_real128)return
  call validate_transition52(c,candidate,code);out%status=code;if(code/=T52_OK)return
  if(mode==T52_PARTIAL)out%physical=heat
  if(mode==T52_TERMINAL)out%terminal=terminal_heat
  if(mode==T52_BARE)out%bare=bare
  out%candidate=candidate;out%produced=.true.;out%interval_energy=interval;out%origin_energy=origin;out%origin_mass=mass
  out%exterior_energy=qe;out%exterior_mass=qm
 end subroutine
 function bare_exterior52(r,t)result(q)
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::t(:)
  real(real128)::q,cw,cg,ref,up,down
  integer::i,n
  n=size(t);cw=real(r%material(1)%liquid_heat_capacity_j_cm3_k,real128)
  cg=real(r%material(1)%gas_heat_capacity_j_cm3_k,real128);ref=real(r%material(1)%reference_temperature_c,real128)
  q=sum(real(r%heat_into,real128))
  do i=1,2
   if(r%contact(i)>0d0)q=q+real(r%contact(i),real128)*(real(r%contact_t(i),real128)-real(t(merge(1,n,i==1)),real128))
  enddo
  up=real(t(1),real128);down=real(t(n),real128)
  if(r%water_face(1)>0d0)up=real(r%water_boundary_t(1),real128)
  if(r%water_face(n+1)<0d0)down=real(r%water_boundary_t(2),real128)
  q=q+cw*(real(r%water_face(1),real128)*(up-ref)-real(r%water_face(n+1),real128)*(down-ref))
  up=real(t(1),real128);down=real(t(n),real128)
  if(r%gas_face(1)>0d0)up=real(r%gas_boundary_t(1),real128)
  if(r%gas_face(n+1)<0d0)down=real(r%gas_boundary_t(2),real128)
  q=q+cg*(real(r%gas_face(1),real128)*(up-ref)-real(r%gas_face(n+1),real128)*(down-ref))
  do i=1,n
   q=q-(real(r%water_out(i),real128)*cw+real(r%gas_out(i),real128)*cg)*(real(t(i),real128)-ref)
   if(r%water_in(i)>0d0)q=q+real(r%water_in(i),real128)*cw*(real(r%water_source_t(i),real128)-ref)
   if(r%gas_in(i)>0d0)q=q+real(r%gas_in(i),real128)*cg*(real(r%gas_source_t(i),real128)-ref)
  enddo
 end function
end module
