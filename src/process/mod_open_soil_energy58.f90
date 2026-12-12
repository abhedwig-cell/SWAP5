! Explicit prescribed-liquid-flux rigid-soil thermal step. No hydraulic solver.
! Unchanged SF57 owns partition, E13 owns caloric arithmetic, E56 binds water.
module mod_open_soil_energy58
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 use mod_closed_soil_freezing57
 implicit none
 private
 integer,parameter,public::OS58_OK=0,OS58_INPUT=5801,OS58_CONTEXT=5802,OS58_DOMAIN=5803, &
  OS58_NUMERIC=5804,OS58_CALORIC=5805,OS58_STATE=5806,OS58_NATIVE=5807,OS58_WATER=5808
 integer(int64),parameter::MAGIC=int(z'53354F50454E3538',int64)
 type,public::open_soil58_initial_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::temperature=0,time=0,total_water=0
 end type
 type,public::open_soil58_context_t
  private
  logical::ready=.false.
  character(64)::identity=''
  type(soil_freezing57_parameters_t)::material
  type(open_soil58_initial_t)::initial
  real(real128)::energy_origin=0,mass_origin=0
 end type
 type,public::open_soil58_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  integer(int64)::generation=0
  real(real64)::time=0,temperature=0,total_water=0
  real(real128)::energy_exterior=0,mass_exterior=0
 end type
 type,public::open_soil58_forcing_t
  logical::heat_known=.false.,liquid_only_known=.false.
  character(128)::owner=''
  real(real64)::heat=0,top_temperature=0,bottom_temperature=0,source_temperature=0
  logical::top_known=.false.,bottom_known=.false.,source_known=.false.
 end type
 type,public::open_soil58_trial_t
  private
  integer::status=OS58_INPUT,parent_status=PE_INPUT,iterations=0
  logical::available=.false.
  type(open_soil58_state_t)::before,candidate
  type(hydraulic_inventory56_t)::hydraulic
  type(soil_phase_observation56_t)::phase
  type(soil_phase_binding56_result_t)::binding
  real(real128)::energy_residual=0,mass_residual=0
 end type
 public::create_open_soil58,seed_open_soil58,trial_open_soil58,commit_open_soil58
 public::inspect_open_soil58,inspect_trial_open_soil58,export_open_soil58,import_open_soil58
 public::query_open_soil58
contains
 ! A fresh, stateless SF57 reference context at each independently supplied mass.
 ! Its artificial 0C reference is never seeded, evolved, imported or published.
 subroutine partition(c,mass,t,liquid,ice,status)
  type(open_soil58_context_t),intent(in)::c
  real(real64),intent(in)::mass,t
  real(real64),intent(out)::liquid,ice
  integer,intent(out)::status
  type(soil_freezing57_parameters_t)::p
  type(soil_freezing57_initial_t)::reference
  type(soil_freezing57_context_t)::closed
  real(real128)::theta,se,psi,threshold
  real(real64)::total
  integer::k
  liquid=0;ice=0;status=OS58_DOMAIN
  if(.not.ieee_is_finite(mass).or..not.ieee_is_finite(t))return
  p=c%material
  theta=real(mass,real128)/(real(p%rho,real128)*real(p%dz,real128))
  se=(theta-real(p%theta_r,real128))/(real(p%theta_s,real128)-real(p%theta_r,real128))
  if(se<=0.or.se>=1)return
  psi=-((se**(-1/real(p%m,real128))-1)**(1/real(p%n,real128)))/real(p%alpha,real128)
  if(.not.ieee_is_finite(psi))return
  p%psi0=real(psi,real64)
  reference%known=.true.;reference%owner='EXPLICIT_STATELESS_MATERIAL_REFERENCE58'
  reference%temperature=0;reference%time=0
  call create_soil_freezing57(p,reference,c%identity,closed,k)
  if(k/=SF57_OK)return
  call partition_soil_freezing57(closed,t,liquid,ice,total,threshold,k)
  if(k/=SF57_OK)return
  if(abs(real(liquid,real128)+real(ice,real128)-real(mass,real128))>real(PE_MASS_LIMIT,real128))return
  status=OS58_OK
 end subroutine
 subroutine request(c,m0,m1,t0,t1,h,f,q,status)
  type(open_soil58_context_t),intent(in)::c
  real(real64),intent(in)::m0,m1,t0,t1
  type(hydraulic_inventory56_t),intent(in)::h
  type(open_soil58_forcing_t),intent(in)::f
  type(phase_energy13_request_t),intent(out)::q
  integer,intent(out)::status
  real(real64)::l0,i0,l1,i1
  q=phase_energy13_request_t()
  call partition(c,m0,t0,l0,i0,status);if(status/=OS58_OK)return
  call partition(c,m1,t1,l1,i1,status);if(status/=OS58_OK)return
  q%phase=[PE_LIQUID,PE_ICE];q%cp=[c%material%water_cp,c%material%ice_cp];q%href=[0d0,-c%material%latent]
  q%tref=0;q%tmin=c%material%tmin;q%tmax=c%material%tmax;q%properties_available=.true.
  q%phase_owner=c%material%owner;q%conduction_owner='PRESCRIBED_LIQUID_FLUX_RIGID_SOIL_THERMAL58'
  q%solid_role=PE_SENSIBLE_SOLID;q%conduction_role=PE_PURE_CONDUCTION
  q%t0=[t0];q%t1=[t1];q%solid=[c%material%background_capacity]
  allocate(q%m0(2,1),q%m1(2,1),q%face(2,2),q%source_in(2,1),q%source_out(2,1), &
   q%source_t(2,1),q%boundary_t(2,2),q%transfer(2,2,1),q%inventory_known(2,2), &
   q%source_t_known(2,1),q%boundary_t_known(2,2))
  q%m0(:,1)=[l0,i0];q%m1(:,1)=[l1,i1];q%face=0;q%source_in=0;q%source_out=0
  q%face(1,:)=h%face;q%source_in(1,1)=h%source_in(1);q%source_out(1,1)=h%source_out(1)
  q%source_t=0;q%boundary_t=0;q%transfer=0;q%inventory_known=.true.
  q%source_t(1,1)=f%source_temperature;q%boundary_t(1,:)=[f%top_temperature,f%bottom_temperature]
  q%source_t_known=.false.;q%boundary_t_known=.false.
  q%source_t_known(1,1)=f%source_known;q%boundary_t_known(1,:)=[f%top_known,f%bottom_known]
  if(i1>=i0)then
   q%transfer(1,2,1)=i1-i0
  else
   q%transfer(2,1,1)=i0-i1
  endif
  q%conduction=[0d0,0d0];q%heat=[f%heat]
  q%solid_known=[.true.];q%conduction_known=[.true.,.true.];q%heat_known=[f%heat_known];q%transfer_known=[.true.]
 end subroutine
 subroutine stock(c,mass,t,u,actual_mass,status)
  type(open_soil58_context_t),intent(in)::c
  real(real64),intent(in)::mass,t
  real(real128),intent(out)::u,actual_mass
  integer,intent(out)::status
  type(hydraulic_inventory56_t)::h
  type(open_soil58_forcing_t)::f
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::v
  u=0;actual_mass=0;h%face=[0d0,0d0];h%source_in=[0d0];h%source_out=[0d0];f%heat_known=.true.
  call request(c,mass,mass,t,t,h,f,q,status);if(status/=OS58_OK)return
  call evaluate_phase_energy13(q,v);status=OS58_CALORIC
  if(.not.v%admissible)return
  u=real(v%u0(1),real128);actual_mass=sum(real(q%m0(:,1),real128));status=OS58_OK
 end subroutine
 subroutine create_open_soil58(p,initial,identity,c,status)
  type(soil_freezing57_parameters_t),intent(in)::p
  type(open_soil58_initial_t),intent(in)::initial
  character(*),intent(in)::identity
  type(open_soil58_context_t),intent(out)::c
  integer,intent(out)::status
  type(open_soil58_context_t)::v
  type(soil_freezing57_context_t)::reference
  type(soil_freezing57_initial_t)::i
  type(soil_freezing57_parameters_t)::check
  integer::k
  real(real128)::u,mass
  c=open_soil58_context_t();status=OS58_INPUT
  if(.not.initial%known.or.len_trim(initial%owner)==0)return
  if(any(.not.ieee_is_finite([initial%temperature,initial%time,initial%total_water])))return
  ! This field is explicitly unused: moisture reference is independently supplied.
  if(p%psi0/=0)return
  ! Validate all immutable material parameters before any inverse or division.
  check=p;check%psi0=-1;i%known=.true.;i%owner=initial%owner;i%temperature=initial%temperature;i%time=initial%time
  call create_soil_freezing57(check,i,identity,reference,k)
  if(k/=SF57_OK)return
  v%material=p;v%initial=initial;v%identity=identity
  call stock(v,initial%total_water,initial%temperature,u,mass,k)
  if(k/=OS58_OK)return
  v%energy_origin=u;v%mass_origin=mass;v%ready=.true.;c=v;status=OS58_OK
 end subroutine
 logical function valid_state(c,s)result(ok)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(in)::s
  real(real128)::u,mass
  integer::k
  ok=.false.
  if(.not.c%ready.or..not.s%ready)return
  if(s%context/=c%identity.or.s%generation<1.or.s%generation>=int(huge(1),int64))return
  if(any(.not.ieee_is_finite([s%time,s%temperature,s%total_water])))return
  if(.not.ieee_is_finite(s%energy_exterior).or..not.ieee_is_finite(s%mass_exterior))return
  if(s%generation==1)then
   if(s%time/=c%initial%time.or.s%temperature/=c%initial%temperature.or.s%total_water/=c%initial%total_water)return
   if(s%energy_exterior/=0.or.s%mass_exterior/=0)return
  else
   if(s%time<=c%initial%time)return
  endif
  call stock(c,s%total_water,s%temperature,u,mass,k);if(k/=OS58_OK)return
  if(abs(u-c%energy_origin-s%energy_exterior)>real(PE_ENERGY_LIMIT,real128))return
  if(abs(mass-c%mass_origin-s%mass_exterior)>real(PE_MASS_LIMIT,real128))return
  ok=.true.
 end function
 subroutine seed_open_soil58(c,s,status)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(inout)::s
  integer,intent(out)::status
  status=OS58_STATE
  if(.not.c%ready.or.s%ready)return
  s%ready=.true.;s%context=c%identity;s%generation=1;s%time=c%initial%time
  s%temperature=c%initial%temperature;s%total_water=c%initial%total_water
  s%energy_exterior=0;s%mass_exterior=0;status=OS58_OK
 end subroutine
 logical function valid_water(c,s,h,f)result(ok)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(in)::s
  type(hydraulic_inventory56_t),intent(in)::h
  type(open_soil58_forcing_t),intent(in)::f
  real(real128)::residual
  ok=.false.
  if(.not.h%ready.or..not.h%ports_known.or..not.f%liquid_only_known.or..not.f%heat_known)return
  if(len_trim(h%owner)==0.or.len_trim(f%owner)==0)return
  if(h%context/=c%identity.or.h%generation/=s%generation+1.or.h%water_convention/=SP56_ALL_WATER_PHASES)return
  if(any(.not.ieee_is_finite([h%t0,h%t1,f%heat,f%top_temperature,f%bottom_temperature,f%source_temperature])))return
  if(h%t0/=s%time.or.h%t1<=h%t0)return
  if(.not.allocated(h%water0))return
  if(size(h%water0)/=1)return
  if(.not.allocated(h%water1))return
  if(size(h%water1)/=1)return
  if(.not.allocated(h%face))return
  if(size(h%face)/=2)return
  if(.not.allocated(h%source_in))return
  if(size(h%source_in)/=1)return
  if(.not.allocated(h%source_out))return
  if(size(h%source_out)/=1)return
  if(any(.not.ieee_is_finite([h%water0,h%water1,h%face,h%source_in,h%source_out])))return
  if(h%water0(1)/=s%total_water.or.any(h%water1<=0).or.any(h%source_in<0).or.any(h%source_out<0))return
  if(h%face(1)>0.and..not.f%top_known)return
  if(h%face(2)<0.and..not.f%bottom_known)return
  if(h%source_in(1)>0.and..not.f%source_known)return
  if(min(f%top_temperature,f%bottom_temperature,f%source_temperature)<c%material%tmin)return
  if(max(f%top_temperature,f%bottom_temperature,f%source_temperature)>c%material%tmax)return
  residual=real(h%water1(1),real128)-real(h%water0(1),real128)-real(h%face(1),real128) &
   +real(h%face(2),real128)-real(h%source_in(1),real128)+real(h%source_out(1),real128)
  if(abs(residual)>real(PE_MASS_LIMIT,real128))return
  ok=.true.
 end function
 subroutine residual(c,s,h,f,t,q,v,res,status)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(in)::s
  type(hydraulic_inventory56_t),intent(in)::h
  type(open_soil58_forcing_t),intent(in)::f
  real(real64),intent(in)::t
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::v
  real(real128),intent(out)::res
  integer,intent(out)::status
  res=0
  call request(c,s%total_water,h%water1(1),s%temperature,t,h,f,q,status);if(status/=OS58_OK)return
  call evaluate_phase_energy13(q,v);status=OS58_CALORIC
  if(.not.v%evaluated)return
  ! Root iterations may fail energy only; every other parent refusal is final.
  if(v%status/=PE_OK.and.v%status/=PE_ENERGY)return
  res=real(v%u1(1),real128)-c%energy_origin-s%energy_exterior-real(v%net_energy(1),real128)
  if(.not.ieee_is_finite(res))return
  status=OS58_OK
 end subroutine
 subroutine trial_open_soil58(c,s,h,f,out)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(in)::s
  type(hydraulic_inventory56_t),intent(in)::h
  type(open_soil58_forcing_t),intent(in)::f
  type(open_soil58_trial_t),intent(out)::out
  type(open_soil58_trial_t)::v
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::ledger
  real(real64)::lo,hi,t,previous
  real(real128)::res,rl,rh
  integer::k,j
  out=open_soil58_trial_t();out%status=OS58_STATE
  if(.not.valid_state(c,s))return
  out%status=OS58_WATER
  if(.not.valid_water(c,s,h,f))return
  lo=c%material%tmin;hi=c%material%tmax;out%status=OS58_CALORIC
  call residual(c,s,h,f,lo,q,ledger,rl,k);if(k/=OS58_OK)return
  call residual(c,s,h,f,hi,q,ledger,rh,k);if(k/=OS58_OK)return
  out%status=OS58_DOMAIN
  if(rl>0.or.rh<0)return
  out%status=OS58_NUMERIC;previous=huge(previous)
  do j=1,256
   t=real((real(lo,real128)+real(hi,real128))/2,real64)
   call residual(c,s,h,f,t,q,ledger,res,k);if(k/=OS58_OK)return
   if(abs(res)<=real(PE_ENERGY_LIMIT,real128)/64)exit
   if(t==previous)return
   previous=t
   if(res<0)then
    lo=t
   else
    hi=t
   endif
  enddo
  if(j>256)return
  v%phase%ready=.true.;v%phase%partition_known=.true.;v%phase%context=c%identity;v%phase%owner=f%owner
  v%phase%generation=h%generation;v%phase%t0=h%t0;v%phase%t1=h%t1;v%phase%caloric=q
  call evaluate_soil_phase_binding56(h,v%phase,v%binding)
  out%status=OS58_CALORIC;out%parent_status=v%binding%parent_status
  if(.not.v%binding%admissible)return
  v%candidate=s;v%candidate%generation=h%generation;v%candidate%time=h%t1
  v%candidate%temperature=t;v%candidate%total_water=h%water1(1)
  v%candidate%energy_exterior=s%energy_exterior+real(v%binding%ledger%net_energy(1),real128)
  v%candidate%mass_exterior=s%mass_exterior+real(h%face(1),real128)-real(h%face(2),real128) &
   +real(h%source_in(1),real128)-real(h%source_out(1),real128)
  v%energy_residual=real(v%binding%ledger%u1(1),real128)-c%energy_origin-v%candidate%energy_exterior
  v%mass_residual=sum(real(q%m1(:,1),real128))-c%mass_origin-v%candidate%mass_exterior
  if(abs(v%energy_residual)>real(PE_ENERGY_LIMIT,real128).or.abs(v%mass_residual)>real(PE_MASS_LIMIT,real128))return
  if(.not.valid_state(c,v%candidate))return
  v%before=s;v%hydraulic=h;v%iterations=j;v%parent_status=v%binding%parent_status
  v%available=.true.;v%status=OS58_OK;out=v
 end subroutine
 logical function same_state(a,b)result(same)
  type(open_soil58_state_t),intent(in)::a,b
  same=a%ready.eqv.b%ready
  same=same.and.a%context==b%context.and.a%generation==b%generation.and.a%time==b%time &
   .and.a%temperature==b%temperature.and.a%total_water==b%total_water &
   .and.a%energy_exterior==b%energy_exterior.and.a%mass_exterior==b%mass_exterior
 end function
 subroutine commit_open_soil58(c,s,trial,status)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(inout)::s
  type(open_soil58_trial_t),intent(in)::trial
  integer,intent(out)::status
  status=OS58_STATE
  if(trial%status/=OS58_OK.or..not.trial%available)return
  if(.not.same_state(s,trial%before).or..not.valid_state(c,s))return
  if(.not.valid_state(c,trial%candidate).or..not.trial%binding%admissible)return
  if(trial%candidate%generation/=s%generation+1.or.trial%candidate%time<=s%time)return
  s=trial%candidate;status=OS58_OK
 end subroutine
 subroutine inspect_open_soil58(c,s,ready,generation,time,t,mass,eorigin,morigin,exterior,water)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time,t,mass
  real(real128),intent(out)::eorigin,morigin,exterior,water
  ready=valid_state(c,s);generation=s%generation;time=s%time;t=s%temperature;mass=s%total_water
  eorigin=c%energy_origin;morigin=c%mass_origin;exterior=s%energy_exterior;water=s%mass_exterior
 end subroutine
 subroutine inspect_trial_open_soil58(trial,status,available,iterations,parent,er,mr,candidate,h,p,binding)
  type(open_soil58_trial_t),intent(in)::trial
  integer,intent(out)::status,iterations,parent
  logical,intent(out)::available
  real(real128),intent(out)::er,mr
  type(open_soil58_state_t),intent(out)::candidate
  type(hydraulic_inventory56_t),intent(out)::h
  type(soil_phase_observation56_t),intent(out)::p
  type(soil_phase_binding56_result_t),intent(out)::binding
  status=trial%status;available=trial%available;iterations=trial%iterations;parent=trial%parent_status
  er=trial%energy_residual;mr=trial%mass_residual;candidate=trial%candidate;h=trial%hydraulic;p=trial%phase;binding=trial%binding
 end subroutine
 subroutine export_open_soil58(c,s,words,status)
  type(open_soil58_context_t),intent(in)::c
  type(open_soil58_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  status=OS58_STATE
  if(.not.valid_state(c,s))return
  allocate(words(22));words(1)=MAGIC;words(2)=1;words(3)=s%generation
  words(4)=transfer(s%time,words(4));words(5)=transfer(s%temperature,words(5));words(6)=transfer(s%total_water,words(6))
  words(7:8)=transfer(c%energy_origin,words(7:8));words(9:10)=transfer(c%mass_origin,words(9:10))
  words(11:12)=transfer(s%energy_exterior,words(11:12));words(13:14)=transfer(s%mass_exterior,words(13:14))
  words(15:22)=transfer(s%context,words(15:22));status=OS58_OK
 end subroutine
 subroutine import_open_soil58(c,words,s,status)
  type(open_soil58_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(open_soil58_state_t),intent(inout)::s
  integer,intent(out)::status
  type(open_soil58_state_t)::v
  status=OS58_NATIVE
  if(.not.c%ready.or.size(words)/=22)return
  if(words(1)/=MAGIC.or.words(2)/=1)return
  if(any(words(7:8)/=transfer(c%energy_origin,words(7:8))))return
  if(any(words(9:10)/=transfer(c%mass_origin,words(9:10))))return
  v%ready=.true.;v%generation=words(3);v%time=transfer(words(4),v%time)
  v%temperature=transfer(words(5),v%temperature);v%total_water=transfer(words(6),v%total_water)
  v%energy_exterior=transfer(words(11:12),v%energy_exterior);v%mass_exterior=transfer(words(13:14),v%mass_exterior)
  v%context=transfer(words(15:22),v%context)
  if(.not.valid_state(c,v))return
  s=v;status=OS58_OK
 end subroutine
 subroutine query_open_soil58(c,mass,t,liquid,ice,total,u,status)
  type(open_soil58_context_t),intent(in)::c
  real(real64),intent(in)::mass,t
  real(real64),intent(out)::liquid,ice
  real(real128),intent(out)::total,u
  integer,intent(out)::status
  type(hydraulic_inventory56_t)::h
  type(open_soil58_forcing_t)::f
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::v
  ! Stateless stock observation through the unchanged actual request/kernel path.
  ! No accepted state, origin, generation or cumulative ledger is changed.
  liquid=0;ice=0;total=0;u=0;status=OS58_STATE
  if(.not.c%ready)return
  h%face=[0d0,0d0];h%source_in=[0d0];h%source_out=[0d0];f%heat_known=.true.
  call request(c,mass,mass,t,t,h,f,q,status);if(status/=OS58_OK)return
  call evaluate_phase_energy13(q,v);status=OS58_CALORIC
  if(.not.v%admissible)return
  liquid=q%m0(1,1);ice=q%m0(2,1);total=sum(real(q%m0(:,1),real128))
  u=real(v%u0(1),real128);status=OS58_OK
 end subroutine
end module
