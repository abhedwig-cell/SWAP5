! Explicit closed rigid-soil thermal half-step, not original B1 or RFCP.
! Constitutive partition follows the documented selected freezing/drying model.
! E13 alone owns all caloric arithmetic; E56 validates actual water/phase receipts.
module mod_closed_soil_freezing57
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 implicit none
 private
 integer,parameter,public::SF57_OK=0,SF57_INPUT=5701,SF57_CONTEXT=5702,SF57_DOMAIN=5703, &
  SF57_NUMERIC=5704,SF57_CALORIC=5705,SF57_STATE=5706,SF57_NATIVE=5707
 integer(int64),parameter::MAGIC=int(z'5335534F494C3537',int64)
 type,public::soil_freezing57_parameters_t
  logical::known=.false.,vapor_active=.false.,solute_active=.false.,expansion_active=.false.
  character(128)::owner=''
  real(real64)::theta_r=0,theta_s=0,alpha=0,n=0,m=0,psi0=0,rho=0,dz=0
  real(real64)::tm=0,g=0,latent=0,water_cp=0,ice_cp=0,background_capacity=0,tmin=0,tmax=0
 end type
 type,public::soil_freezing57_initial_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::temperature=0,time=0
 end type
 type,public::soil_freezing57_context_t
  private
  logical::ready=.false.
  character(64)::identity=''
  type(soil_freezing57_parameters_t)::p
  type(soil_freezing57_initial_t)::initial
  real(real128)::energy_origin=0,total_mass=0,theta_total=0,threshold_c=0
 end type
 type,public::soil_freezing57_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  integer(int64)::generation=0
  real(real64)::time=0,temperature=0
  real(real128)::heat_exterior=0
 end type
 type,public::soil_freezing57_forcing_t
  logical::heat_known=.false.
  character(128)::owner=''
  character(64)::context=''
  integer(int64)::generation=0
  real(real64)::t0=0,t1=0,heat=0
 end type
 type,public::soil_freezing57_trial_t
  private
  integer::status=SF57_INPUT,root_iterations=0,parent_status=PE_INPUT
  logical::candidate_available=.false.,whole_swap_energy_qualified=.false.
  type(soil_freezing57_state_t)::before,candidate
  type(hydraulic_inventory56_t)::hydraulic
  type(soil_phase_observation56_t)::phase
  type(soil_phase_binding56_result_t)::binding
  real(real128)::fixed_origin_residual=0
 end type
 public::create_soil_freezing57,seed_soil_freezing57,trial_soil_freezing57,commit_soil_freezing57
 public::partition_soil_freezing57,inspect_soil_freezing57,export_soil_freezing57,import_soil_freezing57
 public::inspect_trial_soil_freezing57
 public::create_extended_soil_freezing57
contains
 subroutine create_soil_freezing57(p,initial,identity,c,status)
  type(soil_freezing57_parameters_t),intent(in)::p
  type(soil_freezing57_initial_t),intent(in)::initial
  character(*),intent(in)::identity
  type(soil_freezing57_context_t),intent(out)::c
  integer,intent(out)::status
  call create_soil_freezing57_impl(p,initial,identity,c,status,.false.)
 end subroutine
 ! Explicit research-domain opt-in; same native partition and caloric owners.
 ! The original public factory retains its original -20..20 C admission.
 subroutine create_extended_soil_freezing57(p,initial,identity,c,status)
  type(soil_freezing57_parameters_t),intent(in)::p
  type(soil_freezing57_initial_t),intent(in)::initial
  character(*),intent(in)::identity
  type(soil_freezing57_context_t),intent(out)::c
  integer,intent(out)::status
  call create_soil_freezing57_impl(p,initial,identity,c,status,.true.)
 end subroutine
 subroutine create_soil_freezing57_impl(p,initial,identity,c,status,extended_domain)
  type(soil_freezing57_parameters_t),intent(in)::p
  type(soil_freezing57_initial_t),intent(in)::initial
  character(*),intent(in)::identity
  type(soil_freezing57_context_t),intent(out)::c
  integer,intent(out)::status
  logical,intent(in)::extended_domain
  type(soil_freezing57_context_t)::v
  real(real128)::u
  integer::j,k
  c=soil_freezing57_context_t();status=SF57_INPUT
  if(.not.p%known.or..not.initial%known.or.len_trim(p%owner)==0.or.len_trim(initial%owner)==0)return
  if(p%vapor_active.or.p%solute_active.or.p%expansion_active)return
  if(len_trim(identity)/=64)return
  do j=1,64
   if(index('0123456789abcdef',identity(j:j))==0)return
  enddo
  if(any(.not.ieee_is_finite([p%theta_r,p%theta_s,p%alpha,p%n,p%m,p%psi0,p%rho,p%dz,p%tm,p%g, &
   p%latent,p%water_cp,p%ice_cp,p%background_capacity,p%tmin,p%tmax,initial%temperature,initial%time])))return
  if(p%theta_r<0.or.p%theta_s<=p%theta_r.or.p%theta_s>1)return
  if(p%alpha<=0.or.p%alpha>1e6_real64.or.p%n<=1.or.p%n>10.or.p%m<=0.or.p%m>1)return
  if(p%psi0>0.or.p%psi0< -1e6_real64.or.p%rho<=0.or.p%rho>1e6_real64.or.p%dz<=0.or.p%dz>1e4_real64)return
  if(p%tm/=273.15_real64.or.p%g<1.or.p%g>100.or.p%latent<1e3_real64.or.p%latent>1e7_real64)return
  if(min(p%water_cp,p%ice_cp)<=0.or.max(p%water_cp,p%ice_cp)>1e6_real64.or.p%background_capacity<0)return
  if(extended_domain)then
   if(p%tmin< -50.or.p%tmin>=0.or.p%tmax<=0.or.p%tmax>65)return
  else
   if(p%tmin< -20.or.p%tmin>=0.or.p%tmax<=0.or.p%tmax>20)return
  endif
  if(initial%temperature<p%tmin.or.initial%temperature>p%tmax)return
  v%p=p;v%initial=initial;v%identity=identity
  v%theta_total=retention(p,real(p%psi0,real128))
  v%total_mass=real(p%rho,real128)*real(p%dz,real128)*v%theta_total
  v%threshold_c=real(p%g,real128)*real(p%tm,real128)*real(p%psi0,real128)/real(p%latent,real128)
  if(.not.ieee_is_finite(v%theta_total).or..not.ieee_is_finite(v%total_mass))return
  if(v%threshold_c<=real(p%tmin,real128).or.v%threshold_c>0)return
  if(v%total_mass<=0.or.real(p%tm,real128)+v%threshold_c<=0)return
  v%ready=.true.;call stock(v,initial%temperature,u,k)
  if(k/=SF57_OK)then
   status=k;return
  endif
  v%energy_origin=u;c=v;status=SF57_OK
 end subroutine
 real(real128) function retention(p,psi)result(theta)
  type(soil_freezing57_parameters_t),intent(in)::p
  real(real128),intent(in)::psi
  theta=real(p%theta_r,real128)+(real(p%theta_s,real128)-real(p%theta_r,real128))* &
   (1+(-real(p%alpha,real128)*psi)**real(p%n,real128))**(-real(p%m,real128))
 end function
 subroutine partition_soil_freezing57(c,t,liquid,ice,total,threshold,status)
  type(soil_freezing57_context_t),intent(in)::c
  real(real64),intent(in)::t
  real(real64),intent(out)::liquid,ice,total
  real(real128),intent(out)::threshold
  integer,intent(out)::status
  real(real128)::psi,theta_l,theta_i,scale
  status=SF57_INPUT;liquid=0;ice=0;total=0;threshold=0
  if(.not.c%ready.or..not.ieee_is_finite(t))return
  status=SF57_DOMAIN
  if(t<c%p%tmin.or.t>c%p%tmax)return
  psi=real(c%p%psi0,real128)
  if(real(t,real128)<c%threshold_c)psi=psi+real(c%p%latent,real128)/ &
   (real(c%p%g,real128)*(real(c%p%tm,real128)+c%threshold_c))*(real(t,real128)-c%threshold_c)
  theta_l=retention(c%p,psi);theta_i=c%theta_total-theta_l
  status=SF57_NUMERIC
  if(.not.ieee_is_finite(theta_l).or.theta_l<real(c%p%theta_r,real128).or.theta_i<0)return
  scale=real(c%p%rho,real128)*real(c%p%dz,real128)
  liquid=real(scale*theta_l,real64);ice=real(scale*theta_i,real64);total=real(c%total_mass,real64)
  threshold=c%threshold_c;status=SF57_OK
 end subroutine
 subroutine request(c,t0,t1,heat,q,status)
  type(soil_freezing57_context_t),intent(in)::c
  real(real64),intent(in)::t0,t1,heat
  type(phase_energy13_request_t),intent(out)::q
  integer,intent(out)::status
  real(real64)::l0,i0,l1,i1,total
  real(real128)::threshold
  q=phase_energy13_request_t()
  call partition_soil_freezing57(c,t0,l0,i0,total,threshold,status);if(status/=SF57_OK)return
  call partition_soil_freezing57(c,t1,l1,i1,total,threshold,status);if(status/=SF57_OK)return
  q%phase=[PE_LIQUID,PE_ICE];q%cp=[c%p%water_cp,c%p%ice_cp];q%href=[0d0,-c%p%latent]
  q%tref=0;q%tmin=c%p%tmin;q%tmax=c%p%tmax;q%properties_available=.true.
  q%phase_owner=c%p%owner;q%conduction_owner='EXPLICIT_CLOSED_RIGID_SOIL_THERMAL_HALF_STEP57'
  q%solid_role=PE_SENSIBLE_SOLID;q%conduction_role=PE_PURE_CONDUCTION
  q%t0=[t0];q%t1=[t1];q%solid=[c%p%background_capacity]
  allocate(q%m0(2,1),q%m1(2,1),q%face(2,2),q%source_in(2,1),q%source_out(2,1), &
   q%source_t(2,1),q%boundary_t(2,2),q%transfer(2,2,1),q%inventory_known(2,2), &
   q%source_t_known(2,1),q%boundary_t_known(2,2))
  q%m0(:,1)=[l0,i0];q%m1(:,1)=[l1,i1];q%face=0;q%source_in=0;q%source_out=0
  q%source_t=0;q%boundary_t=0;q%transfer=0;q%inventory_known=.true.
  q%source_t_known=.false.;q%boundary_t_known=.false.
  if(i1>=i0)then
   q%transfer(1,2,1)=i1-i0
  else
   q%transfer(2,1,1)=i0-i1
  endif
  q%conduction=[0d0,0d0];q%heat=[heat]
  q%solid_known=[.true.];q%conduction_known=[.true.,.true.];q%heat_known=[.true.];q%transfer_known=[.true.]
 end subroutine
 subroutine stock(c,t,u,status)
  type(soil_freezing57_context_t),intent(in)::c
  real(real64),intent(in)::t
  real(real128),intent(out)::u
  integer,intent(out)::status
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::v
  u=0;call request(c,t,t,0d0,q,status);if(status/=SF57_OK)return
  call evaluate_phase_energy13(q,v);status=SF57_CALORIC
  if(.not.v%admissible)return
  u=real(v%u0(1),real128);status=SF57_OK
 end subroutine
 logical function valid_state(c,s)result(ok)
  type(soil_freezing57_context_t),intent(in)::c
  type(soil_freezing57_state_t),intent(in)::s
  real(real128)::u
  integer::status
  ok=.false.
  if(.not.c%ready.or..not.s%ready)return
  if(s%context/=c%identity.or.s%generation<1.or.s%generation==huge(s%generation))return
  if(.not.ieee_is_finite(s%time).or..not.ieee_is_finite(s%heat_exterior))return
  if(s%time<c%initial%time)return
  if(s%generation==1)then
   if(s%time/=c%initial%time.or.s%temperature/=c%initial%temperature.or.s%heat_exterior/=0)return
  else
   if(s%time<=c%initial%time)return
  endif
  call stock(c,s%temperature,u,status);if(status/=SF57_OK)return
  if(abs(u-c%energy_origin-s%heat_exterior)>real(PE_ENERGY_LIMIT,real128))return
  ok=.true.
 end function
 subroutine seed_soil_freezing57(c,s,status)
  type(soil_freezing57_context_t),intent(in)::c
  type(soil_freezing57_state_t),intent(inout)::s
  integer,intent(out)::status
  status=SF57_STATE
  if(.not.c%ready.or.s%ready)return
  s%ready=.true.;s%context=c%identity;s%generation=1;s%time=c%initial%time
  s%temperature=c%initial%temperature;s%heat_exterior=0;status=SF57_OK
 end subroutine
 subroutine trial_soil_freezing57(c,prior,f,out)
  type(soil_freezing57_context_t),intent(in)::c
  type(soil_freezing57_state_t),intent(in)::prior
  type(soil_freezing57_forcing_t),intent(in)::f
  type(soil_freezing57_trial_t),intent(out)::out
  type(soil_freezing57_trial_t)::v
  type(soil_phase_observation56_t)::b
  type(hydraulic_inventory56_t)::h
  type(soil_phase_binding56_result_t)::binding
  real(real128)::target,u,ulo,uhi,residual
  real(real64)::lo,hi,t,previous,liquid,ice,total
  real(real128)::threshold
  integer::j,status
  out=soil_freezing57_trial_t();out%status=SF57_STATE
  if(.not.valid_state(c,prior))return
  out%status=SF57_INPUT
  if(.not.f%heat_known.or.len_trim(f%owner)==0)return
  if(any(.not.ieee_is_finite([f%t0,f%t1,f%heat])))return
  out%status=SF57_CONTEXT
  if(f%context/=c%identity.or.f%generation/=prior%generation+1.or.f%t0/=prior%time.or.f%t1<=f%t0)return
  target=c%energy_origin+prior%heat_exterior+real(f%heat,real128)
  out%status=SF57_NUMERIC
  if(.not.ieee_is_finite(target))return
  lo=c%p%tmin;hi=c%p%tmax
  call stock(c,lo,ulo,status);if(status/=SF57_OK)return
  call stock(c,hi,uhi,status);if(status/=SF57_OK)return
  out%status=SF57_DOMAIN
  if(target<ulo.or.target>uhi)return
  out%status=SF57_NUMERIC;previous=huge(previous)
  do j=1,256
   t=real((real(lo,real128)+real(hi,real128))/2,real64)
   call stock(c,t,u,status);if(status/=SF57_OK)return
   residual=u-target
   if(abs(residual)<=real(PE_ENERGY_LIMIT,real128)/64)exit
   if(t==previous)return
   previous=t
   if(residual<0)then
    lo=t
   else
    hi=t
   endif
  enddo
  if(j>256)return
  b%ready=.true.;b%partition_known=.true.;b%context=c%identity;b%owner=c%p%owner
  b%generation=f%generation;b%t0=f%t0;b%t1=f%t1
  call request(c,prior%temperature,t,f%heat,b%caloric,status);if(status/=SF57_OK)return
  call partition_soil_freezing57(c,t,liquid,ice,total,threshold,status);if(status/=SF57_OK)return
  h%ready=.true.;h%ports_known=.true.;h%context=c%identity;h%owner='EXPLICIT_CLOSED_TOTAL_WATER_PRODUCER57'
  h%generation=f%generation;h%water_convention=SP56_ALL_WATER_PHASES;h%t0=f%t0;h%t1=f%t1
  h%water0=[total];h%water1=[total];h%face=[0d0,0d0];h%source_in=[0d0];h%source_out=[0d0]
  call evaluate_soil_phase_binding56(h,b,binding);out%parent_status=binding%parent_status;out%status=SF57_CALORIC
  if(.not.binding%admissible)return
  v%candidate=prior;v%candidate%generation=f%generation;v%candidate%time=f%t1;v%candidate%temperature=t
  v%candidate%heat_exterior=prior%heat_exterior+real(f%heat,real128)
  v%fixed_origin_residual=real(binding%ledger%u1(1),real128)-c%energy_origin-v%candidate%heat_exterior
  if(abs(v%fixed_origin_residual)>real(PE_ENERGY_LIMIT,real128))return
  if(.not.valid_state(c,v%candidate))return
  v%before=prior;v%hydraulic=h;v%phase=b;v%binding=binding;v%parent_status=binding%parent_status
  v%root_iterations=j;v%candidate_available=.true.;v%status=SF57_OK;out=v
 end subroutine
 logical function same_state(a,b)result(same)
  type(soil_freezing57_state_t),intent(in)::a,b
  same=a%ready.eqv.b%ready
  same=same.and.a%context==b%context.and.a%generation==b%generation.and.a%time==b%time &
   .and.a%temperature==b%temperature.and.a%heat_exterior==b%heat_exterior
 end function
 subroutine inspect_trial_soil_freezing57(trial,status,available,iterations,parent,residual,candidate,hydraulic,phase,binding)
  type(soil_freezing57_trial_t),intent(in)::trial
  integer,intent(out)::status,iterations,parent
  logical,intent(out)::available
  real(real128),intent(out)::residual
  type(soil_freezing57_state_t),intent(out)::candidate
  type(hydraulic_inventory56_t),intent(out)::hydraulic
  type(soil_phase_observation56_t),intent(out)::phase
  type(soil_phase_binding56_result_t),intent(out)::binding
  status=trial%status;available=trial%candidate_available;iterations=trial%root_iterations
  parent=trial%parent_status;residual=trial%fixed_origin_residual;candidate=trial%candidate
  hydraulic=trial%hydraulic;phase=trial%phase;binding=trial%binding
 end subroutine
 subroutine commit_soil_freezing57(c,s,trial,status)
  type(soil_freezing57_context_t),intent(in)::c
  type(soil_freezing57_state_t),intent(inout)::s
  type(soil_freezing57_trial_t),intent(in)::trial
  integer,intent(out)::status
  status=SF57_STATE
  if(trial%status/=SF57_OK.or..not.trial%candidate_available)return
  if(.not.same_state(s,trial%before).or..not.valid_state(c,s))return
  if(.not.valid_state(c,trial%candidate).or..not.trial%binding%admissible)return
  if(trial%candidate%generation/=s%generation+1.or.trial%candidate%time<=s%time)return
  s=trial%candidate;status=SF57_OK
 end subroutine
 subroutine inspect_soil_freezing57(c,s,ready,generation,time,temperature,energy_origin,heat_exterior)
  type(soil_freezing57_context_t),intent(in)::c
  type(soil_freezing57_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time,temperature
  real(real128),intent(out)::energy_origin,heat_exterior
  ready=valid_state(c,s);generation=s%generation;time=s%time;temperature=s%temperature
  energy_origin=c%energy_origin;heat_exterior=s%heat_exterior
 end subroutine
 subroutine export_soil_freezing57(c,s,words,status)
  type(soil_freezing57_context_t),intent(in)::c
  type(soil_freezing57_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  status=SF57_STATE
  if(.not.valid_state(c,s))return
  allocate(words(17));words(1)=MAGIC;words(2)=1;words(3)=s%generation
  words(4)=transfer(s%time,words(4));words(5)=transfer(s%temperature,words(5))
  words(6:7)=transfer(c%energy_origin,words(6:7));words(8:9)=transfer(s%heat_exterior,words(8:9))
  words(10:17)=transfer(s%context,words(10:17));status=SF57_OK
 end subroutine
 subroutine import_soil_freezing57(c,words,s,status)
  type(soil_freezing57_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(soil_freezing57_state_t),intent(inout)::s
  integer,intent(out)::status
  type(soil_freezing57_state_t)::v
  real(real128)::origin
  status=SF57_NATIVE
  if(.not.c%ready.or.size(words)/=17)return
  if(words(1)/=MAGIC.or.words(2)/=1)return
  origin=transfer(words(6:7),origin)
  if(.not.ieee_is_finite(origin))return
  if(any(words(6:7)/=transfer(c%energy_origin,words(6:7))))return
  v%ready=.true.;v%generation=words(3);v%time=transfer(words(4),v%time)
  v%temperature=transfer(words(5),v%temperature);v%heat_exterior=transfer(words(8:9),v%heat_exterior)
  v%context=transfer(words(10:17),v%context)
  if(.not.valid_state(c,v))return
  s=v;status=SF57_OK
 end subroutine
end module
