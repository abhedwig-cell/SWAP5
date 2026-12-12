! Variable-length prescribed-liquid thermal profile; literal58 owns each cell.
! E13 alone owns calorics. All old59/60 numerical bodies remain unchanged.
module mod_profile_soil_energy61
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 use mod_closed_soil_freezing57,only:soil_freezing57_parameters_t
 use mod_open_soil_energy58
 implicit none
 private
 integer,parameter,public::PF61_MAX_CELLS=256,PF61_LEAF_WORDS=22
 integer,parameter,public::PF61_OK=0,PF61_INPUT=6101,PF61_CONTEXT=6102,PF61_STATE=6103, &
  PF61_CELL=6104,PF61_COUPLING=6105,PF61_CALORIC=6106,PF61_GLOBAL=6107,PF61_NATIVE=6108,PF61_NUMERIC=6109
 integer(int64),parameter::MAGIC=int(z'5335505246303631',int64)
 type,public::profile_soil61_parameters_t
  logical::known=.false.
  character(128)::owner=''
  type(soil_freezing57_parameters_t),allocatable::soil(:)
  real(real64),allocatable::conductance(:)
  real(real64)::seconds_per_time_unit=0
 end type
 type,public::profile_soil61_initial_t
  logical::known=.false.
  character(128)::owner=''
  real(real64),allocatable::temperature(:),total_water(:)
  real(real64)::time=0
 end type
 type,public::profile_soil61_numerics_t
  integer::max_iterations=64
  real(real64)::relaxation=1
 end type
 type,public::profile_soil61_forcing_t
  logical::liquid_only_known=.false.
  character(128)::owner=''
  real(real64)::boundary_temperature(2)=0,conduction_boundary(2)=0
  logical::boundary_known(2)=.false.,conduction_known(2)=.false.
  real(real64),allocatable::source_temperature(:),heat(:)
  logical,allocatable::source_known(:),heat_known(:)
 end type
 type,public::profile_soil61_context_t
  private
  logical::ready=.false.
  integer::ncells=0
  character(64)::identity=''
  character(64),allocatable::child_ids(:)
  type(profile_soil61_parameters_t)::p
  type(profile_soil61_initial_t)::initial
  type(open_soil58_context_t),allocatable::cell(:)
  real(real128)::energy_origin=0,mass_origin=0
 end type
 type,public::profile_soil61_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  type(open_soil58_state_t),allocatable::cell(:)
  real(real128)::energy_exterior=0,mass_exterior=0
 end type
 type,public::profile_soil61_trial_t
  private
  integer::status=PF61_INPUT,parent_status=PE_INPUT,iterations=0,cell_calls=0
  integer,allocatable::cell_status(:)
  logical::available=.false.
  type(profile_soil61_state_t)::before,candidate
  type(open_soil58_trial_t),allocatable::children(:)
  type(hydraulic_inventory56_t)::hydraulic
  type(soil_phase_observation56_t)::phase
  type(soil_phase_binding56_result_t)::binding
  real(real128)::interface_error=0,energy_residual=0,mass_residual=0,exterior_increment=0
  real(real64),allocatable::donor_temperature(:),conductive_used(:),conductive_final(:)
 end type
 public::create_profile_soil61,seed_profile_soil61,trial_profile_soil61,commit_profile_soil61
 public::inspect_profile_soil61,inspect_trial_profile_soil61,export_profile_soil61,import_profile_soil61
 public::profile_soil61_words,profile_soil61_cells
 public::observe_profile_soil61_leaf_trials
contains
 subroutine observe_profile_soil61_leaf_trials(trial,children,used_t,conductive_used,conductive_final,status)
  type(profile_soil61_trial_t),intent(in)::trial
  type(open_soil58_trial_t),allocatable,intent(out)::children(:)
  real(real64),allocatable,intent(out)::used_t(:),conductive_used(:),conductive_final(:)
  integer,intent(out)::status
  allocate(children(0),used_t(0),conductive_used(0),conductive_final(0));status=PF61_STATE
  if(.not.trial%available.or.trial%status/=PF61_OK.or..not.trial%binding%admissible)return
  if(.not.allocated(trial%children))return
  children=trial%children;used_t=trial%donor_temperature
  conductive_used=trial%conductive_used;conductive_final=trial%conductive_final;status=PF61_OK
 end subroutine
 integer function profile_soil61_cells(c)result(n)
  type(profile_soil61_context_t),intent(in)::c
  n=0;if(c%ready)n=c%ncells
 end function
 integer function profile_soil61_words(c)result(n)
  type(profile_soil61_context_t),intent(in)::c
  n=0;if(c%ready)n=19+PF61_LEAF_WORDS*c%ncells
 end function
 logical function hex_identity(identity)result(ok)
  character(*),intent(in)::identity
  integer::i
  ok=.false.;if(len_trim(identity)/=64)return
  do i=1,64
   if(index('0123456789abcdef',identity(i:i))==0)return
  enddo
  ok=.true.
 end function
 subroutine create_profile_soil61(p,initial,identity,child_ids,c,status)
  type(profile_soil61_parameters_t),intent(in)::p
  type(profile_soil61_initial_t),intent(in)::initial
  character(*),intent(in)::identity,child_ids(:)
  type(profile_soil61_context_t),intent(out)::c
  integer,intent(out)::status
  type(profile_soil61_context_t)::v
  type(open_soil58_initial_t)::init
  type(open_soil58_state_t)::seed
  real(real64)::time,t,mass,l,ice
  real(real128)::eo,mo,external,water,total,u
  integer(int64)::generation
  logical::ready
  integer::n,i,j,k
  c=profile_soil61_context_t();status=PF61_INPUT
  if(.not.p%known.or..not.initial%known.or.len_trim(p%owner)==0.or.len_trim(initial%owner)==0)return
  if(.not.allocated(p%soil).or..not.allocated(p%conductance))return
  if(.not.allocated(initial%temperature).or..not.allocated(initial%total_water))return
  n=size(p%soil);if(n<1.or.n>PF61_MAX_CELLS)return
  if(size(p%conductance)/=n-1.or.size(initial%temperature)/=n.or.size(initial%total_water)/=n)return
  if(size(child_ids)/=n.or..not.hex_identity(identity))return
  do i=1,n
   if(.not.hex_identity(child_ids(i)).or.child_ids(i)==identity)return
   do j=1,i-1
    if(child_ids(i)==child_ids(j))return
   enddo
  enddo
  if(any(.not.ieee_is_finite([p%conductance,p%seconds_per_time_unit,initial%temperature,initial%total_water,initial%time])))return
  if(any(p%conductance<0).or.p%seconds_per_time_unit<=0)return
  do i=2,n
   if(p%soil(i)%water_cp/=p%soil(1)%water_cp.or.p%soil(i)%ice_cp/=p%soil(1)%ice_cp)return
   if(p%soil(i)%latent/=p%soil(1)%latent.or.p%soil(i)%tm/=p%soil(1)%tm)return
   if(p%soil(i)%rho/=p%soil(1)%rho.or.p%soil(i)%g/=p%soil(1)%g)return
   if(p%soil(i)%tmin/=p%soil(1)%tmin.or.p%soil(i)%tmax/=p%soil(1)%tmax)return
  enddo
  v%p=p;v%initial=initial;v%identity=identity;v%child_ids=child_ids;v%ncells=n;allocate(v%cell(n))
  do i=1,n
   init%known=.true.;init%owner=initial%owner;init%temperature=initial%temperature(i)
   init%total_water=initial%total_water(i);init%time=initial%time
   call create_open_soil58(p%soil(i),init,child_ids(i),v%cell(i),k);if(k/=OS58_OK)return
   seed=open_soil58_state_t()
   call seed_open_soil58(v%cell(i),seed,k);if(k/=OS58_OK)return
   call inspect_open_soil58(v%cell(i),seed,ready,generation,time,t,mass,eo,mo,external,water)
   if(.not.ready)return
   call query_open_soil58(v%cell(i),mass,t,l,ice,total,u,k);if(k/=OS58_OK)return
   if(u/=eo.or.total/=mo)return
   v%energy_origin=v%energy_origin+u;v%mass_origin=v%mass_origin+total
  enddo
  v%ready=.true.;c=v;status=PF61_OK
 end subroutine
 subroutine read_cells(c,s,ready,generation,time,t,mass,u,total)
  type(profile_soil61_context_t),intent(in)::c
  type(profile_soil61_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time,t(c%ncells),mass(c%ncells)
  real(real128),intent(out)::u(c%ncells),total(c%ncells)
  real(real64)::times(c%ncells),l,ice
  real(real128)::eo,mo,external,water
  integer(int64)::gen(c%ncells)
  logical::valid
  integer::i,k
  ready=.false.;generation=0;time=0;t=0;mass=0;u=0;total=0
  if(.not.c%ready.or..not.s%ready)return
  if(s%context/=c%identity.or..not.allocated(s%cell))return
  if(size(s%cell)/=c%ncells)return
  do i=1,c%ncells
   call inspect_open_soil58(c%cell(i),s%cell(i),valid,gen(i),times(i),t(i),mass(i),eo,mo,external,water)
   if(.not.valid)return
   call query_open_soil58(c%cell(i),mass(i),t(i),l,ice,total(i),u(i),k);if(k/=OS58_OK)return
  enddo
  if(any(gen/=gen(1)).or.any(times/=times(1)))return
  generation=gen(1);time=times(1);ready=.true.
 end subroutine
 logical function valid_state(c,s)result(ok)
  type(profile_soil61_context_t),intent(in)::c
  type(profile_soil61_state_t),intent(in)::s
  real(real64)::time,t(c%ncells),mass(c%ncells)
  real(real128)::u(c%ncells),total(c%ncells)
  integer(int64)::gen
  logical::ready
  ok=.false.
  if(.not.ieee_is_finite(s%energy_exterior).or..not.ieee_is_finite(s%mass_exterior))return
  call read_cells(c,s,ready,gen,time,t,mass,u,total);if(.not.ready)return
  if(gen==1)then
   if(s%energy_exterior/=0.or.s%mass_exterior/=0)return
  endif
  if(abs(sum(u)-c%energy_origin-s%energy_exterior)>real(PE_ENERGY_LIMIT,real128))return
  if(abs(sum(total)-c%mass_origin-s%mass_exterior)>real(PE_MASS_LIMIT,real128))return
  ok=.true.
 end function
 subroutine seed_profile_soil61(c,s,status)
  type(profile_soil61_context_t),intent(in)::c
  type(profile_soil61_state_t),intent(inout)::s
  integer,intent(out)::status
  type(profile_soil61_state_t)::v
  integer::i,k
  status=PF61_STATE;if(.not.c%ready.or.s%ready)return
  allocate(v%cell(c%ncells))
  do i=1,c%ncells
   call seed_open_soil58(c%cell(i),v%cell(i),k);if(k/=OS58_OK)return
  enddo
  v%ready=.true.;v%context=c%identity
  if(.not.valid_state(c,v))return
  s=v;status=PF61_OK
 end subroutine
 logical function valid_forcing(c,h,f,numerics,gen,time,mass)result(ok)
  type(profile_soil61_context_t),intent(in)::c
  type(hydraulic_inventory56_t),intent(in)::h
  type(profile_soil61_forcing_t),intent(in)::f
  type(profile_soil61_numerics_t),intent(in)::numerics
  integer(int64),intent(in)::gen
  real(real64),intent(in)::time,mass(c%ncells)
  integer::n
  ok=.false.;n=c%ncells
  if(.not.h%ready.or..not.h%ports_known.or..not.f%liquid_only_known)return
  if(len_trim(h%owner)==0.or.len_trim(f%owner)==0)return
  if(h%context/=c%identity.or.h%generation/=gen+1.or.h%water_convention/=SP56_ALL_WATER_PHASES)return
  if(.not.allocated(f%source_temperature).or..not.allocated(f%heat))return
  if(.not.allocated(f%source_known).or..not.allocated(f%heat_known))return
  if(size(f%source_temperature)/=n.or.size(f%heat)/=n.or.size(f%source_known)/=n.or.size(f%heat_known)/=n)return
  if(any(.not.ieee_is_finite([h%t0,h%t1,f%boundary_temperature,f%source_temperature,f%heat,f%conduction_boundary])))return
  if(h%t0/=time.or.h%t1<=h%t0)return
  if(numerics%max_iterations<1.or.numerics%max_iterations>256)return
  if(.not.ieee_is_finite(numerics%relaxation))return
  if(numerics%relaxation<=0.or.numerics%relaxation>1)return
  if(.not.all(f%heat_known).or..not.all(f%conduction_known))return
  if(.not.allocated(h%water0).or..not.allocated(h%water1).or..not.allocated(h%face))return
  if(.not.allocated(h%source_in).or..not.allocated(h%source_out))return
  if(size(h%water0)/=n.or.size(h%water1)/=n.or.size(h%face)/=n+1)return
  if(size(h%source_in)/=n.or.size(h%source_out)/=n)return
  if(any(.not.ieee_is_finite([h%water0,h%water1,h%face,h%source_in,h%source_out])))return
  if(any(h%water0/=mass).or.any(h%water1<=0).or.any(h%source_in<0).or.any(h%source_out<0))return
  if(h%face(1)>0.and..not.f%boundary_known(1))return
  if(h%face(n+1)<0.and..not.f%boundary_known(2))return
  if(any(h%source_in>0.and..not.f%source_known))return
  if(minval(f%boundary_temperature)<c%p%soil(1)%tmin.or.maxval(f%boundary_temperature)>c%p%soil(1)%tmax)return
  if(minval(f%source_temperature)<c%p%soil(1)%tmin.or.maxval(f%source_temperature)>c%p%soil(1)%tmax)return
  ok=.true.
 end function
 subroutine make_parent_request(c,m0,m1,t0,t1,h,f,conductive,q,status)
  type(profile_soil61_context_t),intent(in)::c
  real(real64),intent(in)::m0(c%ncells),m1(c%ncells),t0(c%ncells),t1(c%ncells),conductive(c%ncells-1)
  type(hydraulic_inventory56_t),intent(in)::h
  type(profile_soil61_forcing_t),intent(in)::f
  type(phase_energy13_request_t),intent(out)::q
  integer,intent(out)::status
  real(real64)::l0,i0,l1,i1
  real(real128)::total,u
  integer::j,k,n
  q=phase_energy13_request_t();status=PF61_CALORIC;n=c%ncells
  q%phase=[PE_LIQUID,PE_ICE];q%cp=[c%p%soil(1)%water_cp,c%p%soil(1)%ice_cp]
  q%href=[0d0,-c%p%soil(1)%latent];q%tref=0;q%tmin=c%p%soil(1)%tmin;q%tmax=c%p%soil(1)%tmax
  q%properties_available=.true.;q%phase_owner=c%p%owner
  q%conduction_owner='EXPLICIT_KNOWN_FOURIER_PROFILE_AND_BOUNDARY_HEAT61'
  q%solid_role=PE_SENSIBLE_SOLID;q%conduction_role=PE_PURE_CONDUCTION
  q%t0=t0;q%t1=t1;q%solid=[(c%p%soil(j)%background_capacity,j=1,n)]
  allocate(q%m0(2,n),q%m1(2,n),q%face(2,n+1),q%source_in(2,n),q%source_out(2,n), &
   q%source_t(2,n),q%boundary_t(2,2),q%transfer(2,2,n),q%inventory_known(2,2), &
   q%source_t_known(2,n),q%boundary_t_known(2,2))
  q%face=0;q%source_in=0;q%source_out=0;q%source_t=0;q%boundary_t=0;q%transfer=0
  q%inventory_known=.true.;q%source_t_known=.false.;q%boundary_t_known=.false.
  q%face(1,:)=h%face;q%source_in(1,:)=h%source_in;q%source_out(1,:)=h%source_out
  q%source_t(1,:)=f%source_temperature;q%boundary_t(1,:)=f%boundary_temperature
  q%source_t_known(1,:)=f%source_known;q%boundary_t_known(1,:)=f%boundary_known
  q%conduction=[f%conduction_boundary(1),conductive,f%conduction_boundary(2)];q%heat=f%heat
  q%solid_known=[(.true.,j=1,n)];q%conduction_known=[f%conduction_known(1),(.true.,j=1,n-1),f%conduction_known(2)]
  q%heat_known=f%heat_known;q%transfer_known=[(.true.,j=1,n)]
  do j=1,n
   call query_open_soil58(c%cell(j),m0(j),t0(j),l0,i0,total,u,k);if(k/=OS58_OK)return
   call query_open_soil58(c%cell(j),m1(j),t1(j),l1,i1,total,u,k);if(k/=OS58_OK)return
   q%m0(:,j)=[l0,i0];q%m1(:,j)=[l1,i1]
   if(i1>=i0)then
    q%transfer(1,2,j)=i1-i0
   else
    q%transfer(2,1,j)=i0-i1
   endif
  enddo
  status=PF61_OK
 end subroutine
 subroutine conduction(c,dt,t,q,status)
  type(profile_soil61_context_t),intent(in)::c
  real(real128),intent(in)::dt
  real(real64),intent(in)::t(c%ncells)
  real(real64),intent(out)::q(c%ncells-1)
  integer,intent(out)::status
  real(real128)::flux
  integer::i
  q=0;status=PF61_NUMERIC
  do i=1,c%ncells-1
   flux=real(c%p%conductance(i),real128)*dt*(real(t(i),real128)-real(t(i+1),real128))
   if(.not.ieee_is_finite(flux).or.abs(flux)>real(huge(0d0),real128))return
   q(i)=real(flux,real64)
  enddo
  status=PF61_OK
 end subroutine
 subroutine trial_profile_soil61(c,s,h,f,numerics,out)
  type(profile_soil61_context_t),intent(in)::c
  type(profile_soil61_state_t),intent(in)::s
  type(hydraulic_inventory56_t),intent(in)::h
  type(profile_soil61_forcing_t),intent(in)::f
  type(profile_soil61_numerics_t),intent(in)::numerics
  type(profile_soil61_trial_t),intent(out)::out
  type(profile_soil61_trial_t)::v
  type(hydraulic_inventory56_t)::child_h,observed
  type(open_soil58_forcing_t)::child_f
  type(open_soil58_state_t)::candidate58
  type(soil_phase_observation56_t)::child_phase
  type(soil_phase_binding56_result_t)::child_binding(c%ncells)
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::ledger
  real(real64)::time,t0(c%ncells),mass(c%ncells),guess(c%ncells),tnew(c%ncells),child_time,child_mass
  real(real64)::used(max(0,c%ncells-1)),final(max(0,c%ncells-1)),ports(c%ncells+1)
  real(real128)::u(c%ncells),total(c%ncells),dt,value,eo,mo,exterior,water,child_er,child_mr,interface_error
  integer(int64)::gen,child_gen
  integer::i,j,k,parent,iterations,status,calls,n
  logical::ready,available
  out=profile_soil61_trial_t();out%status=PF61_STATE;n=c%ncells
  allocate(out%cell_status(n),out%donor_temperature(n),out%conductive_used(max(0,n-1)),out%conductive_final(max(0,n-1)))
  out%cell_status=OS58_INPUT;out%donor_temperature=0;out%conductive_used=0;out%conductive_final=0
  if(.not.valid_state(c,s))return
  call read_cells(c,s,ready,gen,time,t0,mass,u,total);if(.not.ready)return
  out%status=PF61_INPUT
  if(.not.valid_forcing(c,h,f,numerics,gen,time,mass))return
  dt=(real(h%t1,real128)-real(h%t0,real128))*real(c%p%seconds_per_time_unit,real128)
  if(.not.ieee_is_finite(dt).or.dt<=0)return
  guess=t0;calls=0;v%candidate=s;v%cell_status=out%cell_status;allocate(v%children(n))
  do j=1,numerics%max_iterations
   out%iterations=j;out%cell_status=OS58_INPUT;out%parent_status=PE_INPUT;out%status=PF61_NUMERIC
   call conduction(c,dt,guess,used,k);if(k/=PF61_OK)return
   ports=[f%conduction_boundary(1),used,f%conduction_boundary(2)]
   do i=1,n
    child_h%ready=.true.;child_h%ports_known=.true.;child_h%context=c%child_ids(i);child_h%owner=h%owner
    child_h%water_convention=h%water_convention;child_h%generation=h%generation;child_h%t0=h%t0;child_h%t1=h%t1
    child_h%water0=[h%water0(i)];child_h%water1=[h%water1(i)];child_h%face=h%face(i:i+1)
    child_h%source_in=[h%source_in(i)];child_h%source_out=[h%source_out(i)]
    child_f%owner=f%owner;child_f%liquid_only_known=.true.;child_f%heat_known=.true.
    value=real(f%heat(i),real128)+real(ports(i),real128)-real(ports(i+1),real128)
    if(i==1)then
     child_f%top_temperature=f%boundary_temperature(1);child_f%top_known=f%boundary_known(1)
    else
     child_f%top_temperature=guess(i-1);child_f%top_known=.true.
    endif
    if(i==n)then
     child_f%bottom_temperature=f%boundary_temperature(2);child_f%bottom_known=f%boundary_known(2)
    else
     child_f%bottom_temperature=guess(i+1);child_f%bottom_known=.true.
    endif
    if(.not.ieee_is_finite(value).or.abs(value)>real(huge(0d0),real128))return
    child_f%heat=real(value,real64);child_f%source_temperature=f%source_temperature(i);child_f%source_known=f%source_known(i)
    call trial_open_soil58(c%cell(i),s%cell(i),child_h,child_f,v%children(i));calls=calls+1;out%cell_calls=calls
    call inspect_trial_open_soil58(v%children(i),status,available,iterations,parent,child_er,child_mr, &
     candidate58,observed,child_phase,child_binding(i))
    out%cell_status(i)=status
    if(status/=OS58_OK.or..not.available.or..not.child_binding(i)%admissible)then
     out%status=PF61_CELL;out%parent_status=parent;return
    endif
    v%candidate%cell(i)=candidate58
    call inspect_open_soil58(c%cell(i),candidate58,ready,child_gen,child_time,tnew(i),child_mass,eo,mo,exterior,water)
    if(.not.ready)return
   enddo
   call conduction(c,dt,tnew,final,k);if(k/=PF61_OK)return
   call make_parent_request(c,mass,h%water1,t0,tnew,h,f,final,q,k)
   if(k/=PF61_OK)then
    out%status=k;return
   endif
   call evaluate_phase_energy13(q,ledger);out%parent_status=ledger%status
   if(.not.ledger%evaluated)then
    out%status=PF61_CALORIC;return
   endif
   if(ledger%status/=PE_OK.and.ledger%status/=PE_ENERGY)then
    out%status=PF61_CALORIC;return
   endif
   interface_error=0
   do i=1,n-1
    interface_error=max(interface_error,abs(real(used(i),real128)-real(final(i),real128)), &
     abs(real(child_binding(i)%ledger%phase_energy_face(1,2),real128)-real(ledger%phase_energy_face(1,i+1),real128)), &
     abs(real(child_binding(i+1)%ledger%phase_energy_face(1,1),real128)-real(ledger%phase_energy_face(1,i+1),real128)))
   enddo
   out%interface_error=interface_error
   ! Numerical target is stricter than the unchanged physical interface gate.
   if(ledger%admissible.and.interface_error<=real(PE_ENERGY_LIMIT,real128)/1024)then
    v%phase%ready=.true.;v%phase%partition_known=.true.;v%phase%context=c%identity;v%phase%owner=f%owner
    v%phase%generation=h%generation;v%phase%t0=h%t0;v%phase%t1=h%t1;v%phase%caloric=q
    call evaluate_soil_phase_binding56(h,v%phase,v%binding)
    out%status=PF61_CALORIC;out%parent_status=v%binding%parent_status
    if(.not.v%binding%admissible)return
    call observe_exterior_phase_energy13(q,exterior,k);if(k/=PE_OK)return
    v%exterior_increment=exterior;v%candidate%energy_exterior=s%energy_exterior+exterior
    v%candidate%mass_exterior=s%mass_exterior+real(h%face(1),real128)-real(h%face(n+1),real128) &
     +sum(real(h%source_in,real128))-sum(real(h%source_out,real128))
    v%energy_residual=sum(real(v%binding%ledger%u1,real128))-c%energy_origin-v%candidate%energy_exterior
    v%mass_residual=sum(real(q%m1,real128))-c%mass_origin-v%candidate%mass_exterior
    out%status=PF61_GLOBAL
    if(abs(v%energy_residual)>real(PE_ENERGY_LIMIT,real128).or.abs(v%mass_residual)>real(PE_MASS_LIMIT,real128))return
    if(.not.valid_state(c,v%candidate))return
    v%before=s;v%hydraulic=h;v%status=PF61_OK;v%parent_status=v%binding%parent_status
    v%iterations=j;v%cell_calls=calls;v%cell_status=OS58_OK;v%interface_error=interface_error
    v%donor_temperature=guess;v%conductive_used=used;v%conductive_final=final
    v%available=.true.;out=v;return
   endif
   guess=real(real(guess,real128)+real(numerics%relaxation,real128)*(real(tnew,real128)-real(guess,real128)),real64)
  enddo
  out%status=PF61_COUPLING
 end subroutine
 subroutine commit_profile_soil61(c,s,trial,status)
  type(profile_soil61_context_t),intent(in)::c
  type(profile_soil61_state_t),intent(inout)::s
  type(profile_soil61_trial_t),intent(in)::trial
  integer,intent(out)::status
  type(profile_soil61_state_t)::v
  integer(int64),allocatable::before(:),actual(:),expected(:)
  integer::i,k
  status=PF61_STATE
  if(trial%status/=PF61_OK.or..not.trial%available.or..not.trial%binding%admissible)return
  if(.not.allocated(trial%children))return
  if(size(trial%children)/=c%ncells)return
  call export_profile_soil61(c,s,actual,k);if(k/=PF61_OK)return
  call export_profile_soil61(c,trial%before,before,k);if(k/=PF61_OK)return
  if(size(actual)/=size(before))return
  if(any(actual/=before))return
  v=s
  do i=1,c%ncells
   call commit_open_soil58(c%cell(i),v%cell(i),trial%children(i),k);if(k/=OS58_OK)return
  enddo
  v%energy_exterior=trial%candidate%energy_exterior;v%mass_exterior=trial%candidate%mass_exterior
  call export_profile_soil61(c,v,actual,k);if(k/=PF61_OK)return
  call export_profile_soil61(c,trial%candidate,expected,k);if(k/=PF61_OK)return
  if(size(actual)/=size(expected))return
  if(any(actual/=expected))return
  s=v;status=PF61_OK
 end subroutine
 subroutine inspect_profile_soil61(c,s,ready,generation,time,t,mass,eorigin,morigin,exterior,water)
  type(profile_soil61_context_t),intent(in)::c
  type(profile_soil61_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::t(:),mass(:)
  real(real128),intent(out)::eorigin,morigin,exterior,water
  real(real64)::tt(c%ncells),mm(c%ncells)
  real(real128)::u(c%ncells),total(c%ncells)
  call read_cells(c,s,ready,generation,time,tt,mm,u,total)
  ready=ready.and.valid_state(c,s)
  eorigin=0;morigin=0;exterior=0;water=0;allocate(t(0),mass(0))
  if(.not.ready)then
   generation=0;time=0;return
  endif
  t=tt;mass=mm;eorigin=c%energy_origin;morigin=c%mass_origin;exterior=s%energy_exterior;water=s%mass_exterior
 end subroutine
 subroutine inspect_trial_profile_soil61(trial,status,available,iterations,calls,cell_status,parent, &
   interface_error,er,mr,exterior,used_t,conductive_used,conductive_final,candidate,h,p,binding,children)
  type(profile_soil61_trial_t),intent(in)::trial
  integer,intent(out)::status,iterations,calls,parent
  integer,allocatable,intent(out)::cell_status(:)
  logical,intent(out)::available
  real(real128),intent(out)::interface_error,er,mr,exterior
  real(real64),allocatable,intent(out)::used_t(:),conductive_used(:),conductive_final(:)
  type(profile_soil61_state_t),intent(out)::candidate
  type(hydraulic_inventory56_t),intent(out)::h
  type(soil_phase_observation56_t),intent(out)::p
  type(soil_phase_binding56_result_t),intent(out)::binding
  type(open_soil58_trial_t),allocatable,intent(out)::children(:)
  status=trial%status;available=trial%available;iterations=trial%iterations;calls=trial%cell_calls
  parent=trial%parent_status;interface_error=trial%interface_error
  er=trial%energy_residual;mr=trial%mass_residual;exterior=trial%exterior_increment
  allocate(cell_status(0),used_t(0),conductive_used(0),conductive_final(0),children(0))
  if(allocated(trial%cell_status))cell_status=trial%cell_status
  if(allocated(trial%donor_temperature))used_t=trial%donor_temperature
  if(allocated(trial%conductive_used))conductive_used=trial%conductive_used
  if(allocated(trial%conductive_final))conductive_final=trial%conductive_final
  if(allocated(trial%children))children=trial%children
  candidate=trial%candidate;h=trial%hydraulic;p=trial%phase;binding=trial%binding
 end subroutine
 subroutine export_profile_soil61(c,s,words,status)
  type(profile_soil61_context_t),intent(in)::c
  type(profile_soil61_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::i,k
  status=PF61_STATE;if(.not.valid_state(c,s))return
  allocate(words(profile_soil61_words(c)));words(1)=MAGIC;words(2)=1;words(3)=c%ncells
  words(4:11)=transfer(s%context,words(4:11));words(12:13)=transfer(c%energy_origin,words(12:13))
  words(14:15)=transfer(c%mass_origin,words(14:15));words(16:17)=transfer(s%energy_exterior,words(16:17))
  words(18:19)=transfer(s%mass_exterior,words(18:19))
  do i=1,c%ncells
   call export_open_soil58(c%cell(i),s%cell(i),child,k)
   if(k/=OS58_OK)then
    deallocate(words);return
   endif
   if(size(child)/=PF61_LEAF_WORDS)then
    deallocate(words);return
   endif
   words(20+(i-1)*22:41+(i-1)*22)=child
  enddo
  status=PF61_OK
 end subroutine
 subroutine import_profile_soil61(c,words,s,status)
  type(profile_soil61_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(profile_soil61_state_t),intent(inout)::s
  integer,intent(out)::status
  type(profile_soil61_state_t)::v
  character(64)::identity
  integer::i,k
  status=PF61_NATIVE
  if(.not.c%ready)return
  if(size(words)/=profile_soil61_words(c))return
  if(words(1)/=MAGIC.or.words(2)/=1.or.words(3)/=c%ncells)return
  identity=transfer(words(4:11),identity);if(identity/=c%identity)return
  if(any(words(12:13)/=transfer(c%energy_origin,words(12:13))))return
  if(any(words(14:15)/=transfer(c%mass_origin,words(14:15))))return
  v%ready=.true.;v%context=identity;v%energy_exterior=transfer(words(16:17),v%energy_exterior)
  v%mass_exterior=transfer(words(18:19),v%mass_exterior);allocate(v%cell(c%ncells))
  do i=1,c%ncells
   call import_open_soil58(c%cell(i),words(20+(i-1)*22:41+(i-1)*22),v%cell(i),k);if(k/=OS58_OK)return
  enddo
  if(.not.valid_state(c,v))return
  s=v;status=PF61_OK
 end subroutine
end module
