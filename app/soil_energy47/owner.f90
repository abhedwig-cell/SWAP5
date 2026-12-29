! New typed application owner; unchanged E45/E15/E08 numerical physics.
! No global original-water dependency, file I/O, SAVE state or hidden calendar.
module mod_actual_water_thermal47
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:linear_mixture_sensible_storage_parameters_t
 use mod_soil_energy08
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 implicit none
 private
 integer,parameter,public::T47_OK=0,T47_INPUT=4701,T47_CONTEXT=4702,T47_PREFIX=4703,T47_PARENT=4704,T47_ENERGY=4705,T47_WATER=4706,T47_DOMAIN=4707
 type,public::thermal47_context_t
  character(64)::identity=''
  logical::ready=.false.
  real(real64),allocatable::dz(:)
  type(linear_mixture_sensible_storage_parameters_t),allocatable::material(:)
 end type
 type,public::thermal47_state_t
  character(64)::context_identity=''
  logical::ready=.false.
  integer::steps=0
  real(real64)::clock=0
  real(real64),allocatable::temperature(:),water(:)
  real(real128)::energy_origin=0,energy_exterior=0,water_origin=0,water_exterior=0,vapor_export=0
  type(bare_atmosphere45_result_t)::last
 end type
 type,public::thermal47_trial_t
  integer::status=T47_INPUT,parent_status=-1,parent_calls=0
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  real(real128)::stock0=0,stock1=0,exterior=0,interval_residual=0,origin_residual=0,water_residual=0
  type(thermal47_state_t)::candidate
 end type
 public::create_thermal47_context,seed_thermal47,trial_thermal47,thermal47_stock,thermal47_exterior
contains
 logical function layout_matches(c,r)result(ok)
  type(thermal47_context_t),intent(in)::c
  type(soil_energy08_request_t),intent(in)::r
  integer::n,j
  ok=.false.
  if(.not.c%ready.or..not.allocated(c%dz).or..not.allocated(c%material))return
  if(.not.allocated(r%dz).or..not.allocated(r%material))return
  n=size(c%dz);if(n<1.or.size(c%material)/=n.or.size(r%dz)/=n.or.size(r%material)/=n)return
  if(any(c%dz/=r%dz))return
  do j=1,n
   if(.not.r%material(j)%ready())return
   if(c%material(j)%theta_sat/=r%material(j)%theta_sat.or. &
    c%material(j)%solid_heat_capacity_j_cm3_k/=r%material(j)%solid_heat_capacity_j_cm3_k.or. &
    c%material(j)%liquid_heat_capacity_j_cm3_k/=r%material(j)%liquid_heat_capacity_j_cm3_k.or. &
    c%material(j)%gas_heat_capacity_j_cm3_k/=r%material(j)%gas_heat_capacity_j_cm3_k.or. &
    c%material(j)%reference_temperature_c/=r%material(j)%reference_temperature_c)return
  enddo
  ok=.true.
 end function
 subroutine create_thermal47_context(r,identity,c,status)
  type(soil_energy08_request_t),intent(in)::r
  character(*),intent(in)::identity
  type(thermal47_context_t),intent(out)::c
  integer,intent(out)::status
  integer::n,j
  c=thermal47_context_t();status=T47_CONTEXT
  if(len_trim(identity)/=64)return
  do j=1,64
   if(index('0123456789abcdef',identity(j:j))==0)return
  enddo
  if(.not.allocated(r%dz).or..not.allocated(r%material))return
  n=size(r%dz);if(n<1.or.size(r%material)/=n)return
  if(any(.not.ieee_is_finite(r%dz)).or.any(r%dz<=0d0))return
  do j=1,n
   if(.not.r%material(j)%ready().or.r%material(j)%reference_temperature_c/=0d0)return
  enddo
  c%identity=identity;c%dz=r%dz;c%material=r%material;c%ready=.true.;status=T47_OK
 end subroutine
 subroutine seed_thermal47(c,r,clock,s,status)
  type(thermal47_context_t),intent(in)::c
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::clock
  type(thermal47_state_t),intent(out)::s
  integer,intent(out)::status
  integer::n
  s=thermal47_state_t();status=T47_CONTEXT
  if(.not.layout_matches(c,r))return
  if(.not.allocated(r%temperature0).or..not.allocated(r%water0))return
  n=size(c%dz);if(size(r%temperature0)/=n.or.size(r%water0)/=n)return
  status=T47_INPUT
  if(.not.ieee_is_finite(clock).or.any(.not.ieee_is_finite(r%temperature0)).or.any(.not.ieee_is_finite(r%water0)))return
  if(any(r%temperature0<0d0).or.any(r%temperature0>50d0).or.any(r%water0<0d0).or.any(r%water0>c%material%theta_sat))return
  s%ready=.true.;s%context_identity=c%identity;s%clock=clock;s%water=r%water0;s%temperature=r%temperature0
  s%energy_origin=thermal47_stock(r,r%water0,r%temperature0)
  s%water_origin=sum(real(r%dz,real128)*real(r%water0,real128));status=T47_OK
 end subroutine
 subroutine trial_thermal47(c,prior,r,f,a,clock,dt,out,observer,optical_target_j_m2)
  type(thermal47_context_t),intent(in)::c
  type(thermal47_state_t),intent(in)::prior
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::clock,dt
  type(thermal47_trial_t),intent(out)::out
  procedure(bare_atmosphere45_observer_t),optional::observer
  real(real128),intent(in),optional::optical_target_j_m2
  type(bare_atmosphere45_result_t)::heat
  type(thermal47_state_t)::candidate
  real(real128)::u0,u1,q,step,origin,wmass,wext,surface
  integer::n
  out=thermal47_trial_t();out%status=T47_CONTEXT
  if(.not.layout_matches(c,r).or..not.prior%ready.or.prior%context_identity/=c%identity)return
  if(.not.allocated(prior%water).or..not.allocated(prior%temperature))return
  if(.not.allocated(r%water0).or..not.allocated(r%water1).or..not.allocated(r%temperature0))return
  n=size(c%dz);if(size(prior%water)/=n.or.size(prior%temperature)/=n)return
  if(size(r%water0)/=n.or.size(r%water1)/=n.or.size(r%temperature0)/=n)return
  out%status=T47_PREFIX
  if(.not.ieee_is_finite(clock).or..not.ieee_is_finite(dt).or.dt<=0d0)return
  if(clock/=prior%clock.or.any(r%water0/=prior%water).or.any(r%temperature0/=prior%temperature))return
  if(prior%steps<0.or.any(.not.ieee_is_finite([prior%energy_origin,prior%energy_exterior,prior%water_origin,prior%water_exterior,prior%vapor_export])))return
  if(prior%vapor_export<0)return
  if(prior%steps>0)then
   if(.not.prior%last%produced.or.prior%last%status/=B45_OK)return
   if(.not.prior%last%bare%produced.or..not.prior%last%bare%soil%produced)return
   if(.not.allocated(prior%last%bare%soil%temperature))return
   if(size(prior%last%bare%soil%temperature)/=n)return
   if(any(prior%last%bare%soil%temperature/=prior%temperature))return
  endif
  u0=thermal47_stock(r,r%water0,r%temperature0)
  if(abs(u0-prior%energy_origin-prior%energy_exterior)>1.e-9_real128)return
  wmass=sum(real(r%dz,real128)*real(r%water0,real128))-prior%water_origin-prior%water_exterior
  if(abs(10*wmass)>1.e-12_real128)return
  call trial_bare_atmosphere45(r,f,a,heat,observer,optical_target_j_m2)
  out%status=T47_PARENT;out%parent_status=heat%status;out%parent_calls=heat%parent_calls
  if(.not.heat%produced)return
  out%status=T47_DOMAIN
  if(any(heat%bare%soil%temperature>50d0))return
  u1=thermal47_stock(r,r%water1,heat%bare%soil%temperature)
  q=thermal47_exterior(r,f,a,heat%bare%soil%temperature,heat%bare%surface_temperature)
  step=u1-u0-q;origin=u1-prior%energy_origin-prior%energy_exterior-q
  out%status=T47_ENERGY
  if(any(.not.ieee_is_finite([u0,u1,q,step,origin])))return
  if(abs(step)>1.e-9_real128.or.abs(origin)>1.e-9_real128)return
  out%status=T47_WATER
  surface=real(f%rain,real128)-real(r%water_face(1),real128)-real(f%evaporation,real128)-real(f%runoff,real128)
  wext=sum(real(r%water_in,real128)-real(r%water_out,real128))-real(r%water_face(n+1),real128) &
   +real(f%rain,real128)-real(f%evaporation,real128)-real(f%runoff,real128)
  wmass=sum(real(r%dz,real128)*real(r%water1,real128))-prior%water_origin-prior%water_exterior-wext
  if(any(.not.ieee_is_finite([surface,wext,wmass])))return
  if(abs(10*surface)>1.e-12_real128.or.abs(10*wmass)>1.e-12_real128)return
  if(.not.ieee_is_finite(clock+dt).or.clock+dt<=clock.or.prior%steps==huge(prior%steps))then
   out%status=T47_PREFIX;return
  endif
  candidate=prior;candidate%clock=clock+dt;candidate%steps=prior%steps+1
  candidate%water=r%water1;candidate%temperature=heat%bare%soil%temperature;candidate%last=heat
  candidate%energy_exterior=prior%energy_exterior+q;candidate%water_exterior=prior%water_exterior+wext
  candidate%vapor_export=prior%vapor_export+10*real(f%evaporation,real128)
  out%status=T47_OK;out%produced=.true.;out%candidate=candidate
  out%stock0=u0;out%stock1=u1;out%exterior=q;out%interval_residual=step;out%origin_residual=origin;out%water_residual=10*wmass
 end subroutine
 function thermal47_stock(q,w,t)result(e)
  type(soil_energy08_request_t),intent(in)::q
  real(real64),intent(in)::w(:),t(:)
  real(real128)::e,c
  integer::j
  e=0
  do j=1,size(w)
   c=real(q%material(j)%solid_heat_capacity_j_cm3_k,real128) &
    +real(q%material(j)%liquid_heat_capacity_j_cm3_k,real128)*real(w(j),real128) &
    +real(q%material(j)%gas_heat_capacity_j_cm3_k,real128)*(real(q%material(j)%theta_sat,real128)-real(w(j),real128))
   e=e+real(q%dz(j),real128)*c*(real(t(j),real128)-real(q%material(j)%reference_temperature_c,real128))
  enddo
 end function
 function thermal47_exterior(q,w,a,t,ts)result(e)
  type(soil_energy08_request_t),intent(in)::q
  type(bare_surface15_forcing_t),intent(in)::w
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::t(:),ts
  real(real128)::e,cw,cg,net,skin,donor
  integer::j,nn
  nn=size(t);cw=real(q%material(1)%liquid_heat_capacity_j_cm3_k,real128);cg=real(q%material(1)%gas_heat_capacity_j_cm3_k,real128)
  e=real(q%heat_into(2),real128)
  if(q%contact(2)>0)e=e+real(q%contact(2),real128)*(real(q%contact_t(2),real128)-real(t(nn),real128))
  do j=1,nn
   if(q%water_in(j)>0)e=e+cw*real(q%water_in(j),real128)*real(q%water_source_t(j),real128)
   if(q%gas_in(j)>0)e=e+cg*real(q%gas_in(j),real128)*real(q%gas_source_t(j),real128)
   e=e-(cw*real(q%water_out(j),real128)+cg*real(q%gas_out(j),real128))*real(t(j),real128)
  enddo
  donor=real(t(nn),real128);if(q%water_face(nn+1)<0)donor=real(q%water_boundary_t(2),real128)
  e=e-cw*real(q%water_face(nn+1),real128)*donor
  donor=real(t(nn),real128);if(q%gas_face(nn+1)<0)donor=real(q%gas_boundary_t(2),real128)
  e=e-cg*real(q%gas_face(nn+1),real128)*donor
  skin=real(ts,real128)
  net=(1-real(a%albedo,real128))*real(a%shortwave_j_m2,real128)+real(a%emissivity,real128)*(real(a%longwave_down_j_m2,real128) &
   -real(a%sigma_j_m2_s_K4,real128)*real(a%duration_seconds,real128)*(skin+273.15_real128)**4) &
   +real(a%air_contact_j_m2_K,real128)*(real(a%air_temperature_c,real128)-skin)
  e=e+net/10000+cw*real(w%rain,real128)*real(w%rain_temperature,real128) &
   -real(w%evaporation,real128)*(2501.0_real128+real(1.819d0,real128)*skin)-cw*real(w%runoff,real128)*skin
 end function
end module
