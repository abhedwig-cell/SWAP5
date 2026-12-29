! New thermal control only. Original water periods are immutable imported inputs.
program retained_water_thermal46
 use iso_fortran_env,only:real64,real128,int64
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 implicit none
 type::scenario_t
  real(real64)::clock,dt
  type(soil_energy08_request_t)::r
  type(bare_surface15_forcing_t)::f
  type(atmosphere39_forcing_t)::a
 end type
 type::owned_t
  integer::next=1
  real(real64)::clock=0
  real(real128)::origin=0,exterior=0,water_origin=0,water_exterior=0
  real(real64),allocatable::temperature(:),water(:)
  integer(int64),allocatable::cache(:)
 end type
 type(scenario_t),allocatable::steps(:)
 type(owned_t)::accepted
 type(soil_energy08_request_t)::r,final
 type(bare_surface15_forcing_t)::f
 type(atmosphere39_forcing_t)::a,active_atmos,bad_atmos
 type(bare_atmosphere45_result_t)::result,plain,bad,empty
 integer(int64),allocatable::before(:),bad_before(:)
 integer::nsteps,cut,refusal,n,u,i,j,first,last,parent_unit,ordinal=0,caseid=0,stage=0
 character(32)::mode
 character(512)::checkpoint
 character(64)::input_binding,model_binding
 real(real128)::old_stock,new_stock,external,skin,whole,prefix,mass,wmass
 call get_command_argument(1,mode);call get_command_argument(2,model_binding);call get_command_argument(3,checkpoint)
 if(len_trim(model_binding)/=64)error stop 'MODEL_BINDING_REQUIRED'
 open(newunit=u,file='INPUT.dat',status='old',action='read')
 read(u,*)nsteps,cut,refusal;read(u,'(a)')input_binding
 if(nsteps/=81.or.cut/=52.or.refusal/=30)error stop 'PROSPECTIVE_INPUT_SHAPE'
 allocate(steps(nsteps))
 do i=1,nsteps
  read(u,*)steps(i)%clock,steps(i)%dt
  read(u,*)steps(i)%a%shortwave_j_m2,steps(i)%a%longwave_down_j_m2,steps(i)%a%duration_seconds, &
   steps(i)%a%albedo,steps(i)%a%emissivity,steps(i)%a%sigma_j_m2_s_K4,steps(i)%a%air_contact_j_m2_K,steps(i)%a%air_temperature_c
  steps(i)%a%forcing_available=.true.;steps(i)%a%properties_available=.true.
  steps(i)%a%owner='E46_LABELLED_RETAINED_WATER_INPUT_EXPLICIT_ATMOSPHERE_NOT_FIELD'
  read(u,*)steps(i)%f%rain,steps(i)%f%rain_temperature,steps(i)%f%evaporation,steps(i)%f%runoff,steps(i)%f%soil_contact
  steps(i)%f%forcing_available=.true.;steps(i)%f%rain_temperature_available=.true.
  steps(i)%f%actual_water_fluxes=.true.;steps(i)%f%bare_massless_domain_declared=.true.
  call read_packet(u,steps(i)%r)
 enddo
 close(u);n=size(steps(1)%r%dz);if(n/=34)error stop 'PROSPECTIVE_NODE_COUNT'
 allocate(accepted%temperature(n),accepted%water(n),accepted%cache(0))
 accepted%temperature=steps(1)%r%temperature0;accepted%water=steps(1)%r%water0;accepted%clock=steps(1)%clock
 accepted%origin=stock(steps(1)%r,accepted%water,accepted%temperature)
 accepted%water_origin=sum(real(steps(1)%r%dz,real128)*real(accepted%water,real128))
 if(trim(mode)/='full')call read_owned(trim(checkpoint))
 first=accepted%next;last=nsteps
 if(trim(mode)=='cold'.and.first/=cut+1)error stop 'COLD_CUT_IDENTITY'
 if(trim(mode)=='refusal')then
  if(first/=refusal-1)error stop 'REFUSAL_IMPORT_PREFIX'
  last=refusal
 endif
 if(trim(mode)/='full'.and.trim(mode)/='cold'.and.trim(mode)/='refusal')error stop 'MODE'
 open(newunit=parent_unit,file='PARENTS.txt',status='new',action='write')
 if(first==1)call save_owned(state_path(0))
 do i=first,last
  caseid=i;stage=0;r=steps(i)%r;f=steps(i)%f;a=steps(i)%a
  if(any(r%water0/=accepted%water).or.steps(i)%clock/=accepted%clock)error stop 'OWNED_INPUT_PREFIX'
  r%temperature0=accepted%temperature
  ! Old E16 top values are its internal skin outputs, not independent exterior heat.
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)error stop 'UNEXPECTED_IMPORTED_TOP_OWNER'
  r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  before=input_bits(r,f,a)
  if(trim(mode)=='refusal'.and.i==refusal)then
   ! Actual earlier interval in this worker has already populated the whole cache.
   call save_owned('REFUSAL_BEFORE.bin');bad_atmos=a;bad_atmos%shortwave_j_m2=10000000d0
   active_atmos=bad_atmos;stage=1;bad_before=input_bits(r,f,bad_atmos)
   call trial_bare_atmosphere45(r,f,bad_atmos,bad,observe)
   if(any(bad_before/=input_bits(r,f,bad_atmos)))error stop 'REFUSAL_INPUT_CHANGED'
   if(bad%status/=4504.or.bad%produced.or.bad%parent_calls/=2.or.bad%last_parent_status/=0)error stop 'PROSPECTIVE_REFUSAL_ROLE'
   empty=bare_atmosphere45_result_t();empty%status=bad%status;empty%parent_calls=bad%parent_calls
   empty%last_parent_status=bad%last_parent_status;empty%iterations=bad%iterations
   if(any(capture(bad)/=capture(empty)))error stop 'REFUSAL_PARTIAL_CANDIDATE'
   call save_owned('REFUSAL_AFTER.bin')
   if(file_bytes('REFUSAL_BEFORE.bin')/=file_bytes('REFUSAL_AFTER.bin'))error stop 'OWNED_INTERNAL_REFUSAL_MUTATION'
   if(any(before/=input_bits(r,f,a)))error stop 'REFUSAL_MUTATED_ORIGINAL_VALID_INPUT'
   write(*,'(a,4(1x,i0))')'REFUSAL46',i,bad%status,bad%parent_calls,bad%last_parent_status
   stage=0
  endif
  active_atmos=a
  call trial_bare_atmosphere45(r,f,a,result,observe)
  if(any(before/=input_bits(r,f,a)))error stop 'PRIMARY_INPUT_CHANGED'
  call trial_bare_atmosphere45(r,f,a,plain)
  if(any(before/=input_bits(r,f,a)).or.any(capture(result)/=capture(plain)))error stop 'OBSERVER_NEUTRALITY'
  write(*,'(a,5(1x,i0),2(1x,l1),2(1x,es26.17e3))')'FRAME46',i,result%status,result%parent_calls,result%last_parent_status, &
   result%iterations,result%produced,result%whole_swap_energy_qualified,steps(i)%clock,steps(i)%dt
  call write_energy08_request(6,r)
  if(.not.result%produced)error stop 'RETAINED_WATER_THERMAL_INTERVAL_REFUSED'
  write(*,'(a,13(1x,es26.17e3))')'JOINT',result%bare%surface_temperature,result%trial_skin_c,result%optical_used_j_m2, &
   result%optical_actual_j_m2,result%optical_law_residual_j_m2,result%absorbed_shortwave_j_m2,result%absorbed_longwave_j_m2, &
   result%outgoing_longwave_j_m2,result%sensible_air_j_m2,result%soil_stock_change_j_cm2,result%external_soil_j_cm2, &
   result%skin_residual_j_cm2,result%combined_residual_j_cm2
  call write_energy08_result(6,result%bare%soil)
  old_stock=stock(r,r%water0,r%temperature0);new_stock=stock(r,r%water1,result%bare%soil%temperature)
  external=real_exterior(r,f,a,result%bare%soil%temperature,result%bare%surface_temperature)
  whole=new_stock-old_stock-external
  if(abs(whole)>1.e-9_real128)error stop 'INTERVAL_FRESH_EXTERIOR_BUDGET'
  accepted%temperature=result%bare%soil%temperature;accepted%water=r%water1;accepted%cache=capture(result)
  accepted%exterior=accepted%exterior+external
  accepted%water_exterior=accepted%water_exterior+sum(real(r%water_in,real128)-real(r%water_out,real128)) &
   -real(r%water_face(n+1),real128)+real(f%rain,real128)-real(f%evaporation,real128)-real(f%runoff,real128)
  prefix=new_stock-accepted%origin-accepted%exterior
  mass=sum(real(r%dz,real128)*real(accepted%water,real128))-accepted%water_origin-accepted%water_exterior
  if(abs(prefix)>1.e-9_real128)error stop 'FULL_ORIGIN_EXTERIOR_BUDGET'
  if(abs(10*mass)>1.e-12_real128)error stop 'FULL_WATER_PREFIX_BUDGET'
  accepted%next=i+1
  if(i<nsteps)then
   accepted%clock=steps(i+1)%clock
  else
   accepted%clock=steps(i)%clock+steps(i)%dt
  endif
  write(*,'(a,8(1x,es46.35e4))')'ORIGIN46',old_stock,new_stock,external,whole,accepted%origin,accepted%exterior,prefix,10*mass
  call save_owned(state_path(i))
 enddo
 call save_owned('FINAL_STATE.bin');close(parent_unit)
contains
 function state_path(k)result(p)
  integer,intent(in)::k
  character(32)::p
  write(p,'(a,i6.6,a)')'STATE-',k,'.bin'
 end function
 function file_bytes(p)result(b)
  character(*),intent(in)::p
  character(:),allocatable::b
  integer::u,n
  inquire(file=p,size=n);allocate(character(n)::b)
  open(newunit=u,file=p,status='old',access='stream',form='unformatted');read(u)b;close(u)
 end function
 subroutine save_owned(path)
  character(*),intent(in)::path
  character(24)::magic='THERMAL46_OWNED_V1'
  integer::u
  open(newunit=u,file=path,status='new',access='stream',form='unformatted')
  write(u)magic,input_binding,model_binding,n,nsteps,accepted%next,accepted%clock,accepted%origin,accepted%exterior, &
   accepted%water_origin,accepted%water_exterior,accepted%temperature,accepted%water,size(accepted%cache),accepted%cache
  close(u)
 end subroutine
 subroutine read_owned(path)
  character(*),intent(in)::path
  character(24)::magic
  character(64)::ib,mb
  integer::u,nn,ns,ncache
  open(newunit=u,file=path,status='old',access='stream',form='unformatted')
  read(u)magic,ib,mb,nn,ns
  if(trim(magic)/='THERMAL46_OWNED_V1'.or.ib/=input_binding.or.mb/=model_binding.or.nn/=n.or.ns/=nsteps)error stop 'CHECKPOINT_MODEL_OR_CONTEXT_REFUSAL'
  read(u)accepted%next,accepted%clock,accepted%origin,accepted%exterior,accepted%water_origin,accepted%water_exterior, &
   accepted%temperature,accepted%water,ncache
  if(ncache<1.or.ncache>100000)error stop 'CHECKPOINT_CACHE_SHAPE'
  deallocate(accepted%cache);allocate(accepted%cache(ncache));read(u)accepted%cache;close(u)
  if(accepted%next<2.or.accepted%next>nsteps)error stop 'CHECKPOINT_INDEX'
 end subroutine
 function stock(q,w,t)result(e)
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
 function real_exterior(q,w,a,t,ts)result(e)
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
 subroutine observe(x,q,w,p)
  real(real64),intent(in)::x
  type(soil_energy08_request_t),intent(in)::q
  type(bare_surface15_forcing_t),intent(in)::w
  type(bare_surface15_result_t),intent(in)::p
  type(soil_energy08_request_t)::actual
  ordinal=ordinal+1
  write(parent_unit,'(a,4(1x,i0),1x,l1,1x,es26.17e3)')'PARENT46',caseid,stage,ordinal,p%status,p%produced,x
  write(parent_unit,'(a,8(1x,es26.17e3))')'ATMOS46',active_atmos%shortwave_j_m2,active_atmos%longwave_down_j_m2, &
   active_atmos%duration_seconds,active_atmos%albedo,active_atmos%emissivity,active_atmos%sigma_j_m2_s_K4, &
   active_atmos%air_contact_j_m2_K,active_atmos%air_temperature_c
  write(parent_unit,'(a,8(1x,es26.17e3),4(1x,l1))')'FORCING',w%radiation,w%air_contact,w%air_temperature,w%soil_contact, &
   w%rain,w%rain_temperature,w%evaporation,w%runoff,w%forcing_available,w%rain_temperature_available,w%actual_water_fluxes,w%bare_massless_domain_declared
  call write_energy08_request(parent_unit,q)
  if(p%produced)then
   write(parent_unit,'(a,8(1x,es26.17e3))')'BARE',p%surface_temperature,p%air_energy,p%rain_energy,p%vapor_energy, &
    p%runoff_energy,p%surface_mass_residual,p%surface_energy_residual,p%combined_energy_residual
   actual=q;actual%contact(1)=w%soil_contact;actual%contact_t(1)=p%surface_temperature;actual%contact_available(1)=.true.
   actual%water_boundary_t(1)=p%surface_temperature;actual%water_boundary_available(1)=.true.
   call write_energy08_request(parent_unit,actual);call write_energy08_result(parent_unit,p%soil)
  endif
 end subroutine
 subroutine read_packet(unit,q)
  integer,intent(in)::unit
  type(soil_energy08_request_t),intent(out)::q
  integer::nn,j,b(2),d(5)
  real(real64)::ref,cw,cg
  read(unit,*)nn,ref,cw,cg
  allocate(q%material(nn),q%dz(nn),q%water0(nn),q%water1(nn),q%temperature0(nn),q%conductance(nn-1), &
   q%water_face(nn+1),q%gas_face(nn+1),q%water_in(nn),q%water_out(nn),q%gas_in(nn),q%gas_out(nn), &
   q%water_source_t(nn),q%gas_source_t(nn),q%water_source_available(nn),q%gas_source_available(nn))
  q%material%reference_temperature_c=ref;q%material%liquid_heat_capacity_j_cm3_k=cw;q%material%gas_heat_capacity_j_cm3_k=cg
  q%material%initialized=.true.
  read(unit,*)q%dz
  read(unit,*)(q%material(j)%theta_sat,j=1,nn)
  read(unit,*)(q%material(j)%solid_heat_capacity_j_cm3_k,j=1,nn)
  read(unit,*)q%water0;read(unit,*)q%water1;read(unit,*)q%temperature0
  read(unit,*)q%conductance
  read(unit,*)q%water_face;read(unit,*)q%gas_face
  read(unit,*)q%water_in;read(unit,*)q%water_out;read(unit,*)q%gas_in;read(unit,*)q%gas_out
  read(unit,*)q%water_source_t;read(unit,*)q%gas_source_t
  do j=1,nn
   read(unit,*)b;q%water_source_available(j)=b(1)==1;q%gas_source_available(j)=b(2)==1
  enddo
  read(unit,*)q%water_boundary_t;read(unit,*)q%gas_boundary_t
  read(unit,*)b;q%water_boundary_available=b==1
  read(unit,*)b;q%gas_boundary_available=b==1
  read(unit,*)q%heat_into;read(unit,*)q%contact;read(unit,*)q%contact_t
  read(unit,*)b;q%heat_available=b==1
  read(unit,*)b;q%contact_available=b==1
  read(unit,*)d;q%phase_change_active=d(1)==1;q%vapor_active=d(2)==1;q%snow_active=d(3)==1
  q%macro_active=d(4)==1;q%mechanical_active=d(5)==1
 end subroutine
function bits(x)result(v)
 real(real64),intent(in)::x(:)
 integer(int64),allocatable::v(:)
 v=transfer(x,[0_int64],size(x))
end function
subroutine append(v,x)
 integer(int64),allocatable,intent(inout)::v(:)
 real(real64),allocatable,intent(in)::x(:)
 if(allocated(x))then
 v=[v,1_int64,int(size(x),int64),bits(x)]
 else
 v=[v,0_int64]
 endif
end subroutine

 function capture_soil(q)result(v)
  type(soil_energy08_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_soil_contract), &
   merge(1_int64,0_int64,q%full_swap_energy_complete),merge(1_int64,0_int64,q%top_temperature_constrained), &
   bits([q%top_reaction_energy,q%storage_change,q%external_energy,q%residual])]
  call append(v,q%temperature);call append(v,q%conductive_energy);call append(v,q%water_energy);call append(v,q%gas_energy)
  call append(v,q%cell_storage_change);call append(v,q%cell_external_energy);call append(v,q%cell_residual)
 end function

function capture_bare(q)result(v)
 type(bare_surface15_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_bare_soil_contract),merge(1_int64,0_int64,q%full_swap_energy_complete),capture_soil(q%soil),bits([q%surface_temperature,q%air_energy,q%rain_energy,q%vapor_energy,q%runoff_energy,q%surface_mass_residual,q%surface_energy_residual,q%combined_energy_residual])]
end function
function capture(q)result(v)
 type(bare_atmosphere45_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int([q%status,q%parent_calls,q%last_parent_status,q%iterations],int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%whole_swap_energy_qualified),capture_bare(q%bare),bits([q%trial_skin_c,q%optical_used_j_m2,q%optical_actual_j_m2,q%optical_law_residual_j_m2,q%absorbed_shortwave_j_m2,q%absorbed_longwave_j_m2,q%outgoing_longwave_j_m2,q%sensible_air_j_m2,q%soil_stock_change_j_cm2,q%external_soil_j_cm2,q%skin_residual_j_cm2,q%combined_residual_j_cm2])]
end function
function input_bits(r,f,a)result(v)
 type(soil_energy08_request_t),intent(in)::r
 type(bare_surface15_forcing_t),intent(in)::f
 type(atmosphere39_forcing_t),intent(in)::a
 integer(int64),allocatable::v(:)
 v=[bits([r%material%theta_sat,r%material%solid_heat_capacity_j_cm3_k,r%material%liquid_heat_capacity_j_cm3_k,r%material%gas_heat_capacity_j_cm3_k,r%material%reference_temperature_c]),merge(1_int64,0_int64,r%material%initialized)]

call append(v,r%dz)
call append(v,r%water0)
call append(v,r%water1)
call append(v,r%temperature0)
call append(v,r%conductance)
call append(v,r%water_face)
call append(v,r%gas_face)
call append(v,r%water_in)
call append(v,r%water_out)
call append(v,r%gas_in)
call append(v,r%gas_out)
call append(v,r%water_source_t)
call append(v,r%gas_source_t)
v=[v,bits([r%water_boundary_t,r%gas_boundary_t,r%heat_into,r%contact,r%contact_t])]
v=[v,merge(1_int64,0_int64,r%water_source_available)]
v=[v,merge(1_int64,0_int64,r%gas_source_available)]
v=[v,merge(1_int64,0_int64,r%water_boundary_available)]
v=[v,merge(1_int64,0_int64,r%gas_boundary_available)]
v=[v,merge(1_int64,0_int64,r%heat_available)]
v=[v,merge(1_int64,0_int64,r%contact_available)]
v=[v,merge(1_int64,0_int64,r%phase_change_active)]
v=[v,merge(1_int64,0_int64,r%vapor_active)]
v=[v,merge(1_int64,0_int64,r%snow_active)]
v=[v,merge(1_int64,0_int64,r%macro_active)]
v=[v,merge(1_int64,0_int64,r%mechanical_active)]
v=[v,bits([f%radiation,f%air_contact,f%air_temperature,f%soil_contact,f%rain,f%rain_temperature,f%evaporation,f%runoff])]
v=[v,bits([a%shortwave_j_m2,a%longwave_down_j_m2,a%duration_seconds,a%albedo,a%emissivity,a%sigma_j_m2_s_K4,a%air_contact_j_m2_K,a%air_temperature_c])]
v=[v,merge(1_int64,0_int64,f%forcing_available)]
v=[v,merge(1_int64,0_int64,f%rain_temperature_available)]
v=[v,merge(1_int64,0_int64,f%actual_water_fluxes)]
v=[v,merge(1_int64,0_int64,f%bare_massless_domain_declared)]
v=[v,merge(1_int64,0_int64,a%forcing_available)]
v=[v,merge(1_int64,0_int64,a%properties_available)]
v=[v,transfer(a%owner,[0_int64],16)]
end function
end program
