! One combined soil-plus-phase origin across an internal liquid transfer and bare skin.
! Pure caller-owned context/state/trial. No original globals, SAVE state or I/O.
module mod_phase_bare_owner49
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:linear_mixture_sensible_storage_parameters_t
 use mod_soil_energy08
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_terminal_liquid_soil49
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_actual_water_thermal47
 implicit none
 private
 integer,parameter,public::O49_OK=0,O49_INPUT=4921,O49_CONTEXT=4922,O49_PREFIX=4923
 integer,parameter,public::O49_PARENT=4924,O49_ENERGY=4925,O49_WATER=4926,O49_MODE=4927
 type,public::phase_soil49_policy_t
  logical::available=.false.
  integer::kind=0
  character(128)::owner=""
 end type
 type,public::phase_bare49_context_t
  logical::ready=.false.
  character(64)::identity=''
  type(thermal47_context_t)::soil
  type(pure_water31_properties_t)::properties
  type(phase_soil49_policy_t)::receiver
 end type
 type,public::phase_bare49_state_t
  logical::ready=.false.,bare_ready=.false.
  character(64)::context_identity=''
  integer::steps=0,phase_steps=0,bare_steps=0,last_kind=0
  real(real64)::clock=0
  real(real64),allocatable::water(:),temperature(:),last_phase_water(:)
  type(open_water33_state_t)::phase
  real(real128)::energy_origin=0,energy_exterior=0,water_origin=0,water_exterior=0
  type(terminal_liquid_soil49_result_t)::last_phase
  type(thermal47_state_t)::bare
 end type
 type,public::phase_bare49_trial_t
  integer::status=O49_INPUT,parent_status=-1,physical_parent_status=-1,parent_calls=0
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  real(real128)::interval_energy=0,origin_energy=0,origin_water=0,exterior_energy=0,exterior_water=0
  type(phase_bare49_state_t)::candidate
 end type
 public::create_phase_bare49,seed_phase_bare49,trial_phase49,trial_bare49
 public::phase_bare49_stock,phase_bare49_mass,validate_phase_bare49
contains
 logical function context_valid(c)result(ok)
  type(phase_bare49_context_t),intent(in)::c
  integer::n,j
  ok=.false.
  if(.not.c%ready.or..not.c%soil%ready.or.c%soil%identity/=c%identity)return
  if(len_trim(c%identity)/=64)return
  do j=1,64
   if(index('0123456789abcdef',c%identity(j:j))==0)return
  enddo
  if(.not.allocated(c%soil%dz).or..not.allocated(c%soil%material))return
  n=size(c%soil%dz);if(n<1.or.n>1000.or.size(c%soil%material)/=n)return
  if(any(.not.ieee_is_finite(c%soil%dz)).or.any(c%soil%dz<=0d0))return
  do j=1,n
   if(.not.c%soil%material(j)%ready())return
   if(c%soil%material(j)%reference_temperature_c/=0d0.or.c%soil%material(j)%liquid_heat_capacity_j_cm3_k/=4.18d0)return
  enddo
  if(.not.c%properties%available.or.len_trim(c%properties%owner)==0)return
  if(any(.not.ieee_is_finite([c%properties%ice_cp,c%properties%tmin,c%properties%tmax])))return
  if(c%properties%ice_cp<=0d0.or.c%properties%tmin<=-273.15d0.or. &
   c%properties%tmin>=0d0.or.c%properties%tmax<=0d0)return
  if(.not.c%receiver%available.or.c%receiver%kind/=TLS49_SOIL_TOP_LIQUID.or.len_trim(c%receiver%owner)==0)return
  ok=.true.
 end function
 logical function vector_valid(a,n)result(ok)
  real(real64),allocatable,intent(in)::a(:)
  integer,intent(in)::n
  ok=.false.;if(.not.allocated(a))return
  if(size(a)/=n)return
  ok=all(ieee_is_finite(a))
 end function
 logical function phase_valid(p,s)result(ok)
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::s
  ok=.false.
  if(any(.not.ieee_is_finite([s%water%liquid,s%water%ice,s%water%temperature])))return
  if(min(s%water%liquid,s%water%ice)<0d0)return
  if(s%water%liquid==0d0.and.s%water%ice==0d0)then
   ok=.not.s%temperature_available.and.s%water%temperature==0d0;return
  endif
  if(.not.s%temperature_available.or.s%water%ice<=0d0)return ! No liquid-only storage owner here.
  if(s%water%temperature<p%tmin.or.s%water%temperature>0d0)return
  if(s%water%liquid>0d0.and.s%water%temperature/=0d0)return
  ok=.true.
 end function
 logical function layout_matches(c,r)result(ok)
  type(phase_bare49_context_t),intent(in)::c
  type(soil_energy08_request_t),intent(in)::r
  integer::n,j
  ok=.false.;if(.not.context_valid(c))return
  if(.not.allocated(r%dz).or..not.allocated(r%material))return
  n=size(c%soil%dz);if(size(r%dz)/=n.or.size(r%material)/=n)return
  if(any(r%dz/=c%soil%dz))return
  do j=1,n
   if(.not.r%material(j)%ready())return
   if(r%material(j)%theta_sat/=c%soil%material(j)%theta_sat.or. &
    r%material(j)%solid_heat_capacity_j_cm3_k/=c%soil%material(j)%solid_heat_capacity_j_cm3_k.or. &
    r%material(j)%liquid_heat_capacity_j_cm3_k/=c%soil%material(j)%liquid_heat_capacity_j_cm3_k.or. &
    r%material(j)%gas_heat_capacity_j_cm3_k/=c%soil%material(j)%gas_heat_capacity_j_cm3_k.or. &
    r%material(j)%reference_temperature_c/=c%soil%material(j)%reference_temperature_c)return
  enddo
  ok=.true.
 end function
 subroutine create_phase_bare49(r,p,receiver,identity,c,status)
  type(soil_energy08_request_t),intent(in)::r
  type(pure_water31_properties_t),intent(in)::p
  type(phase_soil49_policy_t),intent(in)::receiver
  character(*),intent(in)::identity
  type(phase_bare49_context_t),intent(out)::c
  integer,intent(out)::status
  type(phase_bare49_context_t)::candidate
  integer::code
  c=phase_bare49_context_t();status=O49_CONTEXT
  if(.not.p%available.or.len_trim(p%owner)==0)return
  if(any(.not.ieee_is_finite([p%ice_cp,p%tmin,p%tmax])))return
  if(p%ice_cp<=0d0.or.p%tmin<=-273.15d0.or.p%tmin>=0d0.or.p%tmax<=0d0)return
  if(.not.receiver%available.or.receiver%kind/=TLS49_SOIL_TOP_LIQUID.or.len_trim(receiver%owner)==0)return
  call create_thermal47_context(r,identity,candidate%soil,code);if(code/=T47_OK)return
  candidate%identity=identity;candidate%properties=p;candidate%receiver=receiver;candidate%ready=.true.
  if(.not.context_valid(candidate))return
  c=candidate;status=O49_OK
 end subroutine
 function phase_bare49_stock(c,s)result(value)
  type(phase_bare49_context_t),intent(in)::c
  type(phase_bare49_state_t),intent(in)::s
  real(real128)::value
  type(soil_energy08_request_t)::r
  r%dz=c%soil%dz;r%material=c%soil%material
  value=thermal47_stock(r,s%water,s%temperature)
  ! Empty stock is zero without accessing an unavailable bulk temperature.
  if(s%phase%water%liquid>0d0.or.s%phase%water%ice>0d0)then
   value=value+(real(s%phase%water%liquid,real128)*4180*real(s%phase%water%temperature,real128) &
    +real(s%phase%water%ice,real128)*(-333580+real(c%properties%ice_cp,real128)* &
     real(s%phase%water%temperature,real128)))/10000
  endif
 end function
 function phase_bare49_mass(c,s)result(value)
  type(phase_bare49_context_t),intent(in)::c
  type(phase_bare49_state_t),intent(in)::s
  real(real128)::value
  value=10*sum(real(c%soil%dz,real128)*real(s%water,real128)) &
   +real(s%phase%water%liquid,real128)+real(s%phase%water%ice,real128)
 end function
 subroutine validate_phase_bare49(c,s,status)
  type(phase_bare49_context_t),intent(in)::c
  type(phase_bare49_state_t),intent(in)::s
  integer,intent(out)::status
  integer::n
  status=O49_CONTEXT
  if(.not.context_valid(c).or..not.s%ready.or.s%context_identity/=c%identity)return
  n=size(c%soil%dz);if(n<1.or.n>1000)return
  status=O49_INPUT
  if(.not.vector_valid(s%water,n).or..not.vector_valid(s%temperature,n))return
  if(any(s%temperature<0d0).or.any(s%temperature>50d0))return
  if(any(s%water<0d0).or.any(s%water>c%soil%material%theta_sat))return
  if(.not.ieee_is_finite(s%clock).or.min(s%steps,s%phase_steps,s%bare_steps)<0)return
  if(s%phase_steps>s%steps.or.s%bare_steps>s%steps.or.s%steps-s%phase_steps/=s%bare_steps)return
  if(s%phase_steps>1)return
  if(.not.phase_valid(c%properties,s%phase))return
  if(any(.not.ieee_is_finite([s%energy_origin,s%energy_exterior,s%water_origin,s%water_exterior])))return
  status=O49_PREFIX
  if(abs(phase_bare49_stock(c,s)-s%energy_origin-s%energy_exterior)>1.e-9_real128)return
  if(abs(phase_bare49_mass(c,s)-s%water_origin-s%water_exterior)>1.e-12_real128)return
  if(s%phase_steps>0)then
   if(.not.s%last_phase%produced.or.s%last_phase%status/=TLS49_OK)return
   if(.not.s%last_phase%internal_receiver_validated.or..not.s%last_phase%empty_phase_after.or..not.s%bare_ready)return
   if(.not.s%last_phase%phase%candidate_available.or..not.s%last_phase%soil%produced)return
   if(.not.vector_valid(s%last_phase_water,n))return
   if(any([s%last_phase%phase%candidate%water%liquid,s%last_phase%phase%candidate%water%ice, &
    s%last_phase%phase%candidate%water%temperature]/=[s%phase%water%liquid,s%phase%water%ice,s%phase%water%temperature]))return
   if(s%last_phase%phase%candidate%temperature_available.neqv.s%phase%temperature_available)return
  else
   if(allocated(s%last_phase_water))return
  endif
  if(s%bare_ready)then
   if(s%phase%temperature_available.or..not.s%bare%ready)return
   if(s%bare%context_identity/=c%identity.or.s%bare%clock/=s%clock.or.s%bare%steps/=s%bare_steps)return
   if(.not.vector_valid(s%bare%water,n).or..not.vector_valid(s%bare%temperature,n))return
   if(any(s%bare%water/=s%water).or.any(s%bare%temperature/=s%temperature))return
  else
   if(.not.s%phase%temperature_available.or.s%bare%ready.or.s%bare_steps/=0)return
   if(s%bare%steps/=0.or.s%bare%clock/=0d0.or.len_trim(s%bare%context_identity)/=0)return
   if(allocated(s%bare%water).or.allocated(s%bare%temperature))return
   if(any([s%bare%energy_origin,s%bare%energy_exterior,s%bare%water_origin,s%bare%water_exterior,s%bare%vapor_export]/=0))return
  endif
  if(s%steps==0)then
   if(s%last_kind/=0)return
  elseif(s%bare_steps>0)then
   if(s%last_kind/=2)return
  else
   if(s%last_kind/=1)return
  endif
  status=O49_OK
 end subroutine
 subroutine seed_phase_bare49(c,r,phase,clock,s,status)
  type(phase_bare49_context_t),intent(in)::c
  type(soil_energy08_request_t),intent(in)::r
  type(open_water33_state_t),intent(in)::phase
  real(real64),intent(in)::clock
  type(phase_bare49_state_t),intent(out)::s
  integer,intent(out)::status
  type(phase_bare49_state_t)::candidate
  type(thermal47_state_t)::soil_seed
  integer::code
  s=phase_bare49_state_t();status=O49_CONTEXT
  if(.not.layout_matches(c,r).or..not.phase_valid(c%properties,phase))return
  call seed_thermal47(c%soil,r,clock,soil_seed,code);if(code/=T47_OK)return
  candidate%ready=.true.;candidate%context_identity=c%identity;candidate%clock=clock
  candidate%water=soil_seed%water;candidate%temperature=soil_seed%temperature;candidate%phase=phase
  candidate%energy_origin=phase_bare49_stock(c,candidate);candidate%water_origin=phase_bare49_mass(c,candidate)
  if(.not.phase%temperature_available)then
   candidate%bare_ready=.true.;candidate%bare=soil_seed
  endif
  call validate_phase_bare49(c,candidate,code);if(code/=O49_OK)then
   status=code;return
  endif
  s=candidate;status=O49_OK
 end subroutine
 subroutine precheck(c,s,r,clock,dt,status)
  type(phase_bare49_context_t),intent(in)::c
  type(phase_bare49_state_t),intent(in)::s
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  integer::n
  call validate_phase_bare49(c,s,status);if(status/=O49_OK)return
  status=O49_CONTEXT;if(.not.layout_matches(c,r))return
  status=O49_INPUT
  if(any(.not.ieee_is_finite([clock,dt])).or.dt<=0d0.or.clock/=s%clock)return
  if(abs(real(clock,real128)+real(dt,real128))>real(huge(1d0),real128))return
  if(clock+dt<=clock)return
  if(s%steps==huge(s%steps))return
  n=size(s%water)
  if(.not.vector_valid(r%water0,n).or..not.vector_valid(r%water1,n).or..not.vector_valid(r%temperature0,n))return
  if(any(r%water0/=s%water).or.any(r%temperature0/=s%temperature))return
  status=O49_OK
 end subroutine
 subroutine check_candidate(c,prior,candidate,qe,qw,out,status)
  type(phase_bare49_context_t),intent(in)::c
  type(phase_bare49_state_t),intent(in)::prior,candidate
  real(real128),intent(in)::qe,qw
  type(phase_bare49_trial_t),intent(inout)::out
  integer,intent(out)::status
  real(real128)::interval,origin,mass
  status=O49_ENERGY
  if(any(.not.ieee_is_finite([qe,qw])))return
  interval=phase_bare49_stock(c,candidate)-phase_bare49_stock(c,prior)-qe
  origin=phase_bare49_stock(c,candidate)-prior%energy_origin-prior%energy_exterior-qe
  if(abs(interval)>1.e-9_real128.or.abs(origin)>1.e-9_real128)return
  mass=phase_bare49_mass(c,candidate)-prior%water_origin-prior%water_exterior-qw
  status=O49_WATER;if(abs(mass)>1.e-12_real128)return
  call validate_phase_bare49(c,candidate,status);if(status/=O49_OK)return
  out%interval_energy=interval;out%origin_energy=origin;out%origin_water=mass
  out%exterior_energy=qe;out%exterior_water=qw;status=O49_OK
 end subroutine
 subroutine trial_phase49(c,prior,r,f,a,k,clock,dt,out,observer)
  type(phase_bare49_context_t),intent(in)::c
  type(phase_bare49_state_t),intent(in)::prior
  type(soil_energy08_request_t),intent(in)::r
  type(open_water33_forcing_t),intent(in)::f
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::k,clock,dt
  type(phase_bare49_trial_t),intent(out)::out
  procedure(terminal_liquid_soil49_observer_t),optional::observer
  type(phase_bare49_state_t)::candidate
  type(terminal_liquid_soil49_result_t)::heat
  type(soil_energy08_request_t)::next
  type(bare_surface15_forcing_t)::zero_skin_mass
  type(phase_liquid_soil49_receiver_t)::active_receiver
  real(real128)::qe,qw,incoming,vapor
  integer::code,n
  out=phase_bare49_trial_t();call precheck(c,prior,r,clock,dt,code);out%status=code;if(code/=O49_OK)return
  out%status=O49_MODE;if(prior%bare_ready.or..not.prior%phase%temperature_available)return
  out%status=O49_INPUT
  if(.not.allocated(r%water_face).or..not.allocated(r%gas_face))return
  n=size(r%water0);if(size(r%water_face)/=n+1.or.size(r%gas_face)/=n+1)return
  ! E08 boundary heat and availability are fixed two-element arrays.
  if(.not.ieee_is_finite(r%water_face(1)).or.r%water_face(1)<=0d0)return
  if(r%gas_face(1)/=0d0.or.r%heat_into(1)/=0d0.or.r%water_boundary_available(1))return
  if(r%water_face(1)>huge(1d0)/10d0)return
  active_receiver=phase_liquid_soil49_receiver_t(c%receiver%available,c%receiver%kind, &
   10d0*r%water_face(1),c%receiver%owner)
  call trial_terminal_liquid_soil49(r,c%properties,prior%phase,f,a,k,active_receiver,heat,observer)
  out%status=O49_PARENT;out%parent_status=heat%status;out%parent_calls=heat%phase_calls+heat%soil_calls
  out%physical_parent_status=heat%last_phase_status;if(.not.heat%produced)return
  candidate=prior;candidate%water=r%water1;candidate%temperature=heat%soil%temperature
  candidate%phase=heat%phase%candidate;candidate%clock=clock+dt;candidate%steps=prior%steps+1
  candidate%phase_steps=prior%phase_steps+1;candidate%last_kind=1
  candidate%last_phase=heat;candidate%last_phase_water=r%water1
  ! Reuse the unchanged fresh soil-plus-atmosphere ledger with explicitly
  ! zero skin mass ports. Top liquid/contact are internal and cancel once.
  qe=thermal47_exterior(r,zero_skin_mass,a,candidate%temperature,heat%interface_temperature_c)
  incoming=0
  if(f%snow>0d0)incoming=incoming+real(f%snow,real128)*(-333580+real(c%properties%ice_cp,real128)*real(f%snow_t,real128))
  if(f%rain>0d0)incoming=incoming+real(f%rain,real128)*4180*real(f%rain_t,real128)
  vapor=real(heat%phase%vapor_export,real128)*(2501000+1819*real(heat%phase%vapor_export_t,real128))
  qe=qe+(incoming-vapor)/10000
  qw=10*(-real(r%water_face(n+1),real128)+sum(real(r%water_in,real128)-real(r%water_out,real128))) &
   +real(f%snow,real128)+real(f%rain,real128)-real(heat%phase%vapor_export,real128)
  candidate%energy_exterior=prior%energy_exterior+qe;candidate%water_exterior=prior%water_exterior+qw
  if(.not.candidate%phase%temperature_available)then
   next=r;next%water0=candidate%water;next%temperature0=candidate%temperature
   call seed_thermal47(c%soil,next,candidate%clock,candidate%bare,code)
   out%status=O49_CONTEXT;if(code/=T47_OK)return
   candidate%bare_ready=.true.
  endif
  call check_candidate(c,prior,candidate,qe,qw,out,code);out%status=code;if(code/=O49_OK)return
  out%candidate=candidate;out%produced=.true.
 end subroutine
 subroutine trial_bare49(c,prior,r,f,a,clock,dt,out,observer)
  type(phase_bare49_context_t),intent(in)::c
  type(phase_bare49_state_t),intent(in)::prior
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::clock,dt
  type(phase_bare49_trial_t),intent(out)::out
  procedure(bare_atmosphere45_observer_t),optional::observer
  type(phase_bare49_state_t)::candidate
  type(thermal47_trial_t)::heat
  real(real128)::qe,qw
  integer::code,n
  out=phase_bare49_trial_t();call precheck(c,prior,r,clock,dt,code);out%status=code;if(code/=O49_OK)return
  out%status=O49_MODE;if(.not.prior%bare_ready.or.prior%phase%temperature_available)return
  call trial_thermal47(c%soil,prior%bare,r,f,a,clock,dt,heat,observer,1.e-10_real128)
  out%status=O49_PARENT;out%parent_status=heat%status;out%physical_parent_status=heat%parent_status
  out%parent_calls=heat%parent_calls;if(.not.heat%produced)return
  candidate=prior;candidate%bare=heat%candidate;candidate%water=heat%candidate%water
  candidate%temperature=heat%candidate%temperature;candidate%clock=heat%candidate%clock
  candidate%steps=prior%steps+1;candidate%bare_steps=prior%bare_steps+1;candidate%last_kind=2
  qe=thermal47_exterior(r,f,a,candidate%temperature,heat%candidate%last%bare%surface_temperature)
  n=size(r%water0);qw=10*(sum(real(r%water_in,real128)-real(r%water_out,real128))-real(r%water_face(n+1),real128) &
   +real(f%rain,real128)-real(f%evaporation,real128)-real(f%runoff,real128))
  candidate%energy_exterior=prior%energy_exterior+qe;candidate%water_exterior=prior%water_exterior+qw
  call check_candidate(c,prior,candidate,qe,qw,out,code);out%status=code;if(code/=O49_OK)return
  out%candidate=candidate;out%produced=.true.
 end subroutine
end module
