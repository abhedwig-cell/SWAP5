! Conservative two-cell thermal composition. Existing58 owns each physical cell.
! E13 alone owns caloric arithmetic; parent exterior ledger excludes internal heat.
module mod_coupled_soil_energy59
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 use mod_closed_soil_freezing57,only:soil_freezing57_parameters_t
 use mod_open_soil_energy58
 implicit none
 private
 integer,parameter,public::CS59_CELLS=2,CS59_WORDS=63
 integer,parameter,public::CS59_OK=0,CS59_INPUT=5901,CS59_CONTEXT=5902,CS59_STATE=5903, &
  CS59_CELL=5904,CS59_COUPLING=5905,CS59_CALORIC=5906,CS59_GLOBAL=5907,CS59_NATIVE=5908,CS59_NUMERIC=5909
 integer(int64),parameter::MAGIC=int(z'5335434F4C303539',int64)
 type,public::coupled_soil59_parameters_t
  logical::known=.false.
  character(128)::owner=''
  type(soil_freezing57_parameters_t)::soil(2)
  real(real64)::conductance=0,seconds_per_time_unit=0
 end type
 type,public::coupled_soil59_initial_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::temperature(2)=0,total_water(2)=0,time=0
 end type
 type,public::coupled_soil59_numerics_t
  integer::max_iterations=64
  real(real64)::relaxation=1
 end type
 type,public::coupled_soil59_forcing_t
  logical::liquid_only_known=.false.
  character(128)::owner=''
  real(real64)::boundary_temperature(2)=0,source_temperature(2)=0,heat(2)=0,conduction_boundary(2)=0
  logical::boundary_known(2)=.false.,source_known(2)=.false.,heat_known(2)=.false.,conduction_known(2)=.false.
 end type
 type,public::coupled_soil59_context_t
  private
  logical::ready=.false.
  character(64)::identity='',child_ids(2)=''
  type(coupled_soil59_parameters_t)::p
  type(coupled_soil59_initial_t)::initial
  type(open_soil58_context_t)::cell(2)
  real(real128)::energy_origin=0,mass_origin=0
 end type
 type,public::coupled_soil59_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  type(open_soil58_state_t)::cell(2)
  real(real128)::energy_exterior=0,mass_exterior=0
 end type
 type,public::coupled_soil59_trial_t
  private
  integer::status=CS59_INPUT,parent_status=PE_INPUT,iterations=0,cell_calls=0,cell_status(2)=OS58_INPUT
  logical::available=.false.
  type(coupled_soil59_state_t)::before,candidate
  type(open_soil58_trial_t)::children(2)
  type(hydraulic_inventory56_t)::hydraulic
  type(soil_phase_observation56_t)::phase
  type(soil_phase_binding56_result_t)::binding
  real(real128)::interface_error=0,energy_residual=0,mass_residual=0,exterior_increment=0
  real(real64)::donor_temperature(2)=0,conductive_used=0,conductive_final=0
 end type
 public::create_coupled_soil59,seed_coupled_soil59,trial_coupled_soil59,commit_coupled_soil59
 public::inspect_coupled_soil59,inspect_trial_coupled_soil59,export_coupled_soil59,import_coupled_soil59
contains
 logical function hex_identity(identity)result(ok)
  character(*),intent(in)::identity
  integer::i
  ok=.false.
  if(len_trim(identity)/=64)return
  do i=1,64
   if(index('0123456789abcdef',identity(i:i))==0)return
  enddo
  ok=.true.
 end function
 subroutine create_coupled_soil59(p,initial,identity,child_ids,c,status)
  type(coupled_soil59_parameters_t),intent(in)::p
  type(coupled_soil59_initial_t),intent(in)::initial
  character(*),intent(in)::identity,child_ids(2)
  type(coupled_soil59_context_t),intent(out)::c
  integer,intent(out)::status
  type(coupled_soil59_context_t)::v
  type(open_soil58_initial_t)::init
  type(open_soil58_state_t)::seed(2)
  real(real64)::time,t,mass,l,ice
  real(real128)::eo,mo,exterior,water,total,u
  integer(int64)::generation
  logical::ready
  integer::i,k
  c=coupled_soil59_context_t();status=CS59_INPUT
  if(.not.p%known.or..not.initial%known.or.len_trim(p%owner)==0.or.len_trim(initial%owner)==0)return
  if(.not.hex_identity(identity).or..not.hex_identity(child_ids(1)).or..not.hex_identity(child_ids(2)))return
  if(identity==child_ids(1).or.identity==child_ids(2).or.child_ids(1)==child_ids(2))return
  if(any(.not.ieee_is_finite([p%conductance,p%seconds_per_time_unit,initial%temperature,initial%total_water,initial%time])))return
  if(p%conductance<0.or.p%seconds_per_time_unit<=0)return
  v%p=p;v%initial=initial;v%identity=identity;v%child_ids=child_ids
  do i=1,2
   init%known=.true.;init%owner=initial%owner;init%temperature=initial%temperature(i)
   init%total_water=initial%total_water(i);init%time=initial%time
   call create_open_soil58(p%soil(i),init,child_ids(i),v%cell(i),k)
   if(k/=OS58_OK)return
   ! Separate opaque seeds, never a reused closed cell across a material change.
   call seed_open_soil58(v%cell(i),seed(i),k);if(k/=OS58_OK)return
   call inspect_open_soil58(v%cell(i),seed(i),ready,generation,time,t,mass,eo,mo,exterior,water)
   if(.not.ready)return
   call query_open_soil58(v%cell(i),mass,t,l,ice,total,u,k)
   if(k/=OS58_OK)return
   if(u/=eo.or.total/=mo)return
   v%energy_origin=v%energy_origin+u;v%mass_origin=v%mass_origin+total
  enddo
  ! One physical water/ice caloric species, common across the shared interface.
  if(p%soil(1)%water_cp/=p%soil(2)%water_cp.or.p%soil(1)%ice_cp/=p%soil(2)%ice_cp)return
  if(p%soil(1)%latent/=p%soil(2)%latent.or.p%soil(1)%tm/=p%soil(2)%tm)return
  if(p%soil(1)%rho/=p%soil(2)%rho.or.p%soil(1)%g/=p%soil(2)%g)return
  if(p%soil(1)%tmin/=p%soil(2)%tmin.or.p%soil(1)%tmax/=p%soil(2)%tmax)return
  v%ready=.true.;c=v;status=CS59_OK
 end subroutine
 subroutine read_cells(c,s,ready,generation,time,t,mass,u,total)
  type(coupled_soil59_context_t),intent(in)::c
  type(coupled_soil59_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time,t(2),mass(2)
  real(real128),intent(out)::u(2),total(2)
  real(real64)::times(2),l,ice
  real(real128)::eo,mo,external,water
  integer(int64)::gen(2)
  logical::valid
  integer::i,k
  ready=.false.;generation=0;time=0;t=0;mass=0;u=0;total=0
  if(.not.c%ready.or..not.s%ready)return
  if(s%context/=c%identity)return
  do i=1,2
   call inspect_open_soil58(c%cell(i),s%cell(i),valid,gen(i),times(i),t(i),mass(i),eo,mo,external,water)
   if(.not.valid)return
   call query_open_soil58(c%cell(i),mass(i),t(i),l,ice,total(i),u(i),k)
   if(k/=OS58_OK)return
  enddo
  if(gen(1)/=gen(2).or.times(1)/=times(2))return
  generation=gen(1);time=times(1);ready=.true.
 end subroutine
 logical function valid_state(c,s)result(ok)
  type(coupled_soil59_context_t),intent(in)::c
  type(coupled_soil59_state_t),intent(in)::s
  real(real64)::time,t(2),mass(2)
  real(real128)::u(2),total(2)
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
 subroutine seed_coupled_soil59(c,s,status)
  type(coupled_soil59_context_t),intent(in)::c
  type(coupled_soil59_state_t),intent(inout)::s
  integer,intent(out)::status
  type(coupled_soil59_state_t)::v
  integer::i,k
  status=CS59_STATE
  if(.not.c%ready.or.s%ready)return
  do i=1,2
   call seed_open_soil58(c%cell(i),v%cell(i),k);if(k/=OS58_OK)return
  enddo
  v%ready=.true.;v%context=c%identity;v%energy_exterior=0;v%mass_exterior=0
  if(.not.valid_state(c,v))return
  s=v;status=CS59_OK
 end subroutine
 logical function valid_forcing(c,h,f,numerics,gen,time,mass)result(ok)
  type(coupled_soil59_context_t),intent(in)::c
  type(hydraulic_inventory56_t),intent(in)::h
  type(coupled_soil59_forcing_t),intent(in)::f
  type(coupled_soil59_numerics_t),intent(in)::numerics
  integer(int64),intent(in)::gen
  real(real64),intent(in)::time,mass(2)
  ok=.false.
  if(.not.h%ready.or..not.h%ports_known.or..not.f%liquid_only_known)return
  if(len_trim(h%owner)==0.or.len_trim(f%owner)==0)return
  if(h%context/=c%identity.or.h%generation/=gen+1.or.h%water_convention/=SP56_ALL_WATER_PHASES)return
  if(any(.not.ieee_is_finite([h%t0,h%t1,f%boundary_temperature,f%source_temperature,f%heat,f%conduction_boundary])))return
  if(h%t0/=time.or.h%t1<=h%t0)return
  if(numerics%max_iterations<1.or.numerics%max_iterations>256)return
  if(.not.ieee_is_finite(numerics%relaxation))return
  if(numerics%relaxation<=0.or.numerics%relaxation>1)return
  if(.not.all(f%heat_known).or..not.all(f%conduction_known))return
  if(.not.allocated(h%water0))return
  if(size(h%water0)/=2)return
  if(.not.allocated(h%water1))return
  if(size(h%water1)/=2)return
  if(.not.allocated(h%face))return
  if(size(h%face)/=3)return
  if(.not.allocated(h%source_in))return
  if(size(h%source_in)/=2)return
  if(.not.allocated(h%source_out))return
  if(size(h%source_out)/=2)return
  if(any(.not.ieee_is_finite([h%water0,h%water1,h%face,h%source_in,h%source_out])))return
  if(any(h%water0/=mass).or.any(h%water1<=0).or.any(h%source_in<0).or.any(h%source_out<0))return
  if(h%face(1)>0.and..not.f%boundary_known(1))return
  if(h%face(3)<0.and..not.f%boundary_known(2))return
  if(any(h%source_in>0.and..not.f%source_known))return
  if(minval(f%boundary_temperature)<c%p%soil(1)%tmin.or.maxval(f%boundary_temperature)>c%p%soil(1)%tmax)return
  if(minval(f%source_temperature)<c%p%soil(1)%tmin.or.maxval(f%source_temperature)>c%p%soil(1)%tmax)return
  ok=.true.
 end function
 subroutine make_parent_request(c,m0,m1,t0,t1,h,f,conductive,q,status)
  type(coupled_soil59_context_t),intent(in)::c
  real(real64),intent(in)::m0(2),m1(2),t0(2),t1(2),conductive
  type(hydraulic_inventory56_t),intent(in)::h
  type(coupled_soil59_forcing_t),intent(in)::f
  type(phase_energy13_request_t),intent(out)::q
  integer,intent(out)::status
  real(real64)::l0,i0,l1,i1
  real(real128)::total,u
  integer::j,k
  q=phase_energy13_request_t();status=CS59_CALORIC
  q%phase=[PE_LIQUID,PE_ICE];q%cp=[c%p%soil(1)%water_cp,c%p%soil(1)%ice_cp]
  q%href=[0d0,-c%p%soil(1)%latent];q%tref=0;q%tmin=c%p%soil(1)%tmin;q%tmax=c%p%soil(1)%tmax
  q%properties_available=.true.;q%phase_owner=c%p%owner
  q%conduction_owner='EXPLICIT_KNOWN_FOURIER_INTERFACE_AND_BOUNDARY_HEAT59'
  q%solid_role=PE_SENSIBLE_SOLID;q%conduction_role=PE_PURE_CONDUCTION
  q%t0=t0;q%t1=t1;q%solid=[c%p%soil(1)%background_capacity,c%p%soil(2)%background_capacity]
  allocate(q%m0(2,2),q%m1(2,2),q%face(2,3),q%source_in(2,2),q%source_out(2,2), &
   q%source_t(2,2),q%boundary_t(2,2),q%transfer(2,2,2),q%inventory_known(2,2), &
   q%source_t_known(2,2),q%boundary_t_known(2,2))
  q%face=0;q%source_in=0;q%source_out=0;q%source_t=0;q%boundary_t=0;q%transfer=0
  q%inventory_known=.true.;q%source_t_known=.false.;q%boundary_t_known=.false.
  q%face(1,:)=h%face;q%source_in(1,:)=h%source_in;q%source_out(1,:)=h%source_out
  q%source_t(1,:)=f%source_temperature;q%boundary_t(1,:)=f%boundary_temperature
  q%source_t_known(1,:)=f%source_known;q%boundary_t_known(1,:)=f%boundary_known
  q%conduction=[f%conduction_boundary(1),conductive,f%conduction_boundary(2)];q%heat=f%heat
  q%solid_known=[.true.,.true.];q%conduction_known=[f%conduction_known(1),.true.,f%conduction_known(2)]
  q%heat_known=f%heat_known;q%transfer_known=[.true.,.true.]
  do j=1,2
   call query_open_soil58(c%cell(j),m0(j),t0(j),l0,i0,total,u,k);if(k/=OS58_OK)return
   call query_open_soil58(c%cell(j),m1(j),t1(j),l1,i1,total,u,k);if(k/=OS58_OK)return
   q%m0(:,j)=[l0,i0];q%m1(:,j)=[l1,i1]
   if(i1>=i0)then
    q%transfer(1,2,j)=i1-i0
   else
    q%transfer(2,1,j)=i0-i1
   endif
  enddo
  status=CS59_OK
 end subroutine
 subroutine trial_coupled_soil59(c,s,h,f,numerics,out)
  type(coupled_soil59_context_t),intent(in)::c
  type(coupled_soil59_state_t),intent(in)::s
  type(hydraulic_inventory56_t),intent(in)::h
  type(coupled_soil59_forcing_t),intent(in)::f
  type(coupled_soil59_numerics_t),intent(in)::numerics
  type(coupled_soil59_trial_t),intent(out)::out
  type(coupled_soil59_trial_t)::v
  type(hydraulic_inventory56_t)::child_h,observed
  type(open_soil58_forcing_t)::child_f
  type(open_soil58_state_t)::candidate58
  type(soil_phase_observation56_t)::child_phase
  type(soil_phase_binding56_result_t)::child_binding(2)
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::ledger
  real(real64)::time,t0(2),mass(2),guess(2),tnew(2),child_time,child_mass,conductive,final_conductive
  real(real128)::u(2),total(2),dt,flux,value,eo,mo,exterior,water,child_er,child_mr,interface_error
  integer(int64)::gen,child_gen
  integer::i,j,k,parent,iterations,status,calls
  logical::ready,available
  out=coupled_soil59_trial_t();out%status=CS59_STATE
  if(.not.valid_state(c,s))return
  call read_cells(c,s,ready,gen,time,t0,mass,u,total);if(.not.ready)return
  out%status=CS59_INPUT
  if(.not.valid_forcing(c,h,f,numerics,gen,time,mass))return
  dt=(real(h%t1,real128)-real(h%t0,real128))*real(c%p%seconds_per_time_unit,real128)
  guess=t0;calls=0;v%candidate=s
  out%status=CS59_NUMERIC
  do j=1,numerics%max_iterations
   out%iterations=j;out%cell_status=[OS58_INPUT,OS58_INPUT];out%parent_status=PE_INPUT;out%status=CS59_NUMERIC
   flux=real(c%p%conductance,real128)*dt*(real(guess(1),real128)-real(guess(2),real128))
   if(.not.ieee_is_finite(flux).or.abs(flux)>real(huge(0d0),real128))return
   conductive=real(flux,real64)
   do i=1,2
    child_h%ready=.true.;child_h%ports_known=.true.;child_h%context=c%child_ids(i);child_h%owner=h%owner
    child_h%water_convention=h%water_convention;child_h%generation=h%generation;child_h%t0=h%t0;child_h%t1=h%t1
    child_h%water0=[h%water0(i)];child_h%water1=[h%water1(i)];child_h%face=h%face(i:i+1)
    child_h%source_in=[h%source_in(i)];child_h%source_out=[h%source_out(i)]
    child_f%owner=f%owner;child_f%liquid_only_known=.true.;child_f%heat_known=.true.
    if(i==1)then
     value=real(f%heat(i),real128)+real(f%conduction_boundary(1),real128)-real(conductive,real128)
     child_f%top_temperature=f%boundary_temperature(1);child_f%top_known=f%boundary_known(1)
     child_f%bottom_temperature=guess(2);child_f%bottom_known=.true.
    else
     value=real(f%heat(i),real128)+real(conductive,real128)-real(f%conduction_boundary(2),real128)
     child_f%top_temperature=guess(1);child_f%top_known=.true.
     child_f%bottom_temperature=f%boundary_temperature(2);child_f%bottom_known=f%boundary_known(2)
    endif
    if(.not.ieee_is_finite(value).or.abs(value)>real(huge(0d0),real128))return
    child_f%heat=real(value,real64);child_f%source_temperature=f%source_temperature(i);child_f%source_known=f%source_known(i)
    call trial_open_soil58(c%cell(i),s%cell(i),child_h,child_f,v%children(i));calls=calls+1;out%cell_calls=calls
    call inspect_trial_open_soil58(v%children(i),status,available,iterations,parent,child_er,child_mr, &
     candidate58,observed,child_phase,child_binding(i))
    out%cell_status(i)=status
    if(status/=OS58_OK.or..not.available.or..not.child_binding(i)%admissible)then
     out%status=CS59_CELL;out%parent_status=parent;return
    endif
    v%candidate%cell(i)=candidate58
    call inspect_open_soil58(c%cell(i),candidate58,ready,child_gen,child_time,tnew(i),child_mass,eo,mo,exterior,water)
    if(.not.ready)return
   enddo
   flux=real(c%p%conductance,real128)*dt*(real(tnew(1),real128)-real(tnew(2),real128))
   if(.not.ieee_is_finite(flux).or.abs(flux)>real(huge(0d0),real128))return
   final_conductive=real(flux,real64)
   call make_parent_request(c,mass,h%water1,t0,tnew,h,f,final_conductive,q,k)
   if(k/=CS59_OK)then
    out%status=k;return
   endif
   call evaluate_phase_energy13(q,ledger);out%parent_status=ledger%status
   if(.not.ledger%evaluated)then
    out%status=CS59_CALORIC;return
   endif
   if(ledger%status/=PE_OK.and.ledger%status/=PE_ENERGY)then
    out%status=CS59_CALORIC;return
   endif
   interface_error=max(abs(real(conductive,real128)-real(final_conductive,real128)), &
    abs(real(child_binding(1)%ledger%phase_energy_face(1,2),real128)-real(ledger%phase_energy_face(1,2),real128)), &
    abs(real(child_binding(2)%ledger%phase_energy_face(1,1),real128)-real(ledger%phase_energy_face(1,2),real128)))
   out%interface_error=interface_error
   if(ledger%admissible.and.interface_error<=real(PE_ENERGY_LIMIT,real128)/64)then
    v%phase%ready=.true.;v%phase%partition_known=.true.;v%phase%context=c%identity;v%phase%owner=f%owner
    v%phase%generation=h%generation;v%phase%t0=h%t0;v%phase%t1=h%t1;v%phase%caloric=q
    call evaluate_soil_phase_binding56(h,v%phase,v%binding)
    out%status=CS59_CALORIC;out%parent_status=v%binding%parent_status
    if(.not.v%binding%admissible)return
    call observe_exterior_phase_energy13(q,exterior,k);if(k/=PE_OK)return
    v%exterior_increment=exterior;v%candidate%energy_exterior=s%energy_exterior+exterior
    v%candidate%mass_exterior=s%mass_exterior+real(h%face(1),real128)-real(h%face(3),real128) &
     +sum(real(h%source_in,real128))-sum(real(h%source_out,real128))
    v%energy_residual=sum(real(v%binding%ledger%u1,real128))-c%energy_origin-v%candidate%energy_exterior
    v%mass_residual=sum(real(q%m1,real128))-c%mass_origin-v%candidate%mass_exterior
    out%status=CS59_GLOBAL
    if(abs(v%energy_residual)>real(PE_ENERGY_LIMIT,real128).or.abs(v%mass_residual)>real(PE_MASS_LIMIT,real128))return
    if(.not.valid_state(c,v%candidate))return
    v%before=s;v%hydraulic=h;v%status=CS59_OK;v%parent_status=v%binding%parent_status
    v%iterations=j;v%cell_calls=calls;v%cell_status=[OS58_OK,OS58_OK];v%interface_error=interface_error
    v%donor_temperature=guess;v%conductive_used=conductive;v%conductive_final=final_conductive
    v%available=.true.;out=v;return
   endif
   guess=real(real(guess,real128)+real(numerics%relaxation,real128)*(real(tnew,real128)-real(guess,real128)),real64)
  enddo
  out%status=CS59_COUPLING
 end subroutine
 subroutine commit_coupled_soil59(c,s,trial,status)
  type(coupled_soil59_context_t),intent(in)::c
  type(coupled_soil59_state_t),intent(inout)::s
  type(coupled_soil59_trial_t),intent(in)::trial
  integer,intent(out)::status
  type(coupled_soil59_state_t)::v
  integer(int64),allocatable::before(:),actual(:),expected(:)
  integer::i,k
  status=CS59_STATE
  if(trial%status/=CS59_OK.or..not.trial%available.or..not.trial%binding%admissible)return
  call export_coupled_soil59(c,s,actual,k);if(k/=CS59_OK)return
  call export_coupled_soil59(c,trial%before,before,k);if(k/=CS59_OK)return
  if(any(actual/=before))return
  v=s
  do i=1,2
   call commit_open_soil58(c%cell(i),v%cell(i),trial%children(i),k);if(k/=OS58_OK)return
  enddo
  v%energy_exterior=trial%candidate%energy_exterior;v%mass_exterior=trial%candidate%mass_exterior
  call export_coupled_soil59(c,v,actual,k);if(k/=CS59_OK)return
  call export_coupled_soil59(c,trial%candidate,expected,k);if(k/=CS59_OK)return
  if(any(actual/=expected))return
  s=v;status=CS59_OK
 end subroutine
 subroutine inspect_coupled_soil59(c,s,ready,generation,time,t,mass,eorigin,morigin,exterior,water)
  type(coupled_soil59_context_t),intent(in)::c
  type(coupled_soil59_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time,t(2),mass(2)
  real(real128),intent(out)::eorigin,morigin,exterior,water
  real(real128)::u(2),total(2)
  call read_cells(c,s,ready,generation,time,t,mass,u,total)
  ready=ready.and.valid_state(c,s)
  eorigin=c%energy_origin;morigin=c%mass_origin;exterior=s%energy_exterior;water=s%mass_exterior
 end subroutine
 subroutine inspect_trial_coupled_soil59(trial,status,available,iterations,calls,cell_status,parent, &
   interface_error,er,mr,exterior,used_t,conductive_used,conductive_final,candidate,h,p,binding,children)
  type(coupled_soil59_trial_t),intent(in)::trial
  integer,intent(out)::status,iterations,calls,cell_status(2),parent
  logical,intent(out)::available
  real(real128),intent(out)::interface_error,er,mr,exterior
  real(real64),intent(out)::used_t(2),conductive_used,conductive_final
  type(coupled_soil59_state_t),intent(out)::candidate
  type(hydraulic_inventory56_t),intent(out)::h
  type(soil_phase_observation56_t),intent(out)::p
  type(soil_phase_binding56_result_t),intent(out)::binding
  type(open_soil58_trial_t),intent(out)::children(2)
  status=trial%status;available=trial%available;iterations=trial%iterations;calls=trial%cell_calls
  cell_status=trial%cell_status;parent=trial%parent_status;interface_error=trial%interface_error
  er=trial%energy_residual;mr=trial%mass_residual;exterior=trial%exterior_increment
  used_t=trial%donor_temperature;conductive_used=trial%conductive_used;conductive_final=trial%conductive_final
  candidate=trial%candidate;h=trial%hydraulic;p=trial%phase;binding=trial%binding;children=trial%children
 end subroutine
 subroutine export_coupled_soil59(c,s,words,status)
  type(coupled_soil59_context_t),intent(in)::c
  type(coupled_soil59_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::i,k
  status=CS59_STATE
  if(.not.valid_state(c,s))return
  allocate(words(CS59_WORDS));words(1)=MAGIC;words(2)=1;words(3)=2
  words(4:11)=transfer(s%context,words(4:11));words(12:13)=transfer(c%energy_origin,words(12:13))
  words(14:15)=transfer(c%mass_origin,words(14:15));words(16:17)=transfer(s%energy_exterior,words(16:17))
  words(18:19)=transfer(s%mass_exterior,words(18:19))
  do i=1,2
   call export_open_soil58(c%cell(i),s%cell(i),child,k)
   if(k/=OS58_OK)then
    deallocate(words);return
   endif
   words(20+(i-1)*22:41+(i-1)*22)=child
  enddo
  status=CS59_OK
 end subroutine
 subroutine import_coupled_soil59(c,words,s,status)
  type(coupled_soil59_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(coupled_soil59_state_t),intent(inout)::s
  integer,intent(out)::status
  type(coupled_soil59_state_t)::v
  character(64)::identity
  integer::i,k
  status=CS59_NATIVE
  if(.not.c%ready.or.size(words)/=CS59_WORDS)return
  if(words(1)/=MAGIC.or.words(2)/=1.or.words(3)/=2)return
  identity=transfer(words(4:11),identity);if(identity/=c%identity)return
  if(any(words(12:13)/=transfer(c%energy_origin,words(12:13))))return
  if(any(words(14:15)/=transfer(c%mass_origin,words(14:15))))return
  v%ready=.true.;v%context=identity;v%energy_exterior=transfer(words(16:17),v%energy_exterior)
  v%mass_exterior=transfer(words(18:19),v%mass_exterior)
  do i=1,2
   call import_open_soil58(c%cell(i),words(20+(i-1)*22:41+(i-1)*22),v%cell(i),k)
   if(k/=OS58_OK)return
  enddo
  if(.not.valid_state(c,v))return
  s=v;status=CS59_OK
 end subroutine
end module
