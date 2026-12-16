! Two targeted owner intervals29/30, using immutable retained water and T28.
! This is an API transaction check, not an actual-water application replay.
program thermal_owner47_probe
 use iso_fortran_env,only:real64,real128,int64
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_actual_water_thermal47
 implicit none
 type scenario_t
  real(real64)::clock,dt
  type(soil_energy08_request_t)::r
  type(bare_surface15_forcing_t)::f
  type(atmosphere39_forcing_t)::a
 end type
 type(scenario_t)::steps(81)
 type(thermal47_context_t)::context,foreign
 type(thermal47_state_t)::seed,accepted,poison,empty_state
 type(thermal47_trial_t)::first,direct,bad,retry
 type(soil_energy08_request_t)::r,q,actual
 type(bare_surface15_forcing_t)::f
 type(atmosphere39_forcing_t)::a,bad_atmos,active_atmos
 integer(int64),allocatable::before(:)
 integer::i,u,nsteps,cut,refusal,status,parent_unit,ordinal=0,caseid=29,stage=0
 character(64)::input_identity,context_identity
 real(real64)::initial_temperature(34)
 call get_command_argument(1,context_identity)
 if(len_trim(context_identity)/=64)error stop 'CONTEXT_BINDING_REQUIRED'
 open(newunit=u,file='INPUT.dat',status='old',action='read');read(u,*)nsteps,cut,refusal;read(u,'(a)')input_identity
 if(nsteps/=81.or.cut/=52.or.refusal/=30)error stop 'ACTUAL_RETAINED_INPUT_SHAPE'
 do i=1,81
  read(u,*)steps(i)%clock,steps(i)%dt
  read(u,*)steps(i)%a%shortwave_j_m2,steps(i)%a%longwave_down_j_m2,steps(i)%a%duration_seconds, &
   steps(i)%a%albedo,steps(i)%a%emissivity,steps(i)%a%sigma_j_m2_s_K4,steps(i)%a%air_contact_j_m2_K,steps(i)%a%air_temperature_c
  steps(i)%a%forcing_available=.true.;steps(i)%a%properties_available=.true.
  steps(i)%a%owner='E47_NEW_TYPED_OWNER_CONTROL_ON_RETAINED_WATER_NOT_PUBLIC_RUNTIME'
  read(u,*)steps(i)%f%rain,steps(i)%f%rain_temperature,steps(i)%f%evaporation,steps(i)%f%runoff,steps(i)%f%soil_contact
  steps(i)%f%forcing_available=.true.;steps(i)%f%rain_temperature_available=.true.
  steps(i)%f%actual_water_fluxes=.true.;steps(i)%f%bare_massless_domain_declared=.true.
  call read_packet(u,steps(i)%r)
 enddo
 close(u)
 open(newunit=u,file='INITIAL_T.dat',status='old',action='read');read(u,*)initial_temperature;close(u)
 r=steps(29)%r;r%temperature0=initial_temperature;call clear_top(r);f=steps(29)%f;a=steps(29)%a
 call create_thermal47_context(r,context_identity,context,status);if(status/=T47_OK)error stop 'REAL_CONTEXT'
 call seed_thermal47(context,r,steps(29)%clock,seed,status);if(status/=T47_OK)error stop 'REAL_SEED'
 call save_state('SEED_BEFORE.bin',seed);before=input_bits(r,f,a)
 open(newunit=parent_unit,file='PARENTS.txt',status='new',action='write');active_atmos=a
 call trial_thermal47(context,seed,r,f,a,steps(29)%clock,steps(29)%dt,first,observe)
 if(.not.first%produced.or.first%status/=T47_OK)error stop 'REAL_FIRST_INTERVAL'
 if(any(before/=input_bits(r,f,a)))error stop 'FIRST_INPUT_MUTATED'
 call save_state('SEED_AFTER.bin',seed)
 if(file_bytes('SEED_BEFORE.bin')/=file_bytes('SEED_AFTER.bin'))error stop 'SEED_MUTATED'
 accepted=first%candidate;call print_result(29,r,first)
 q=steps(30)%r;q%temperature0=accepted%temperature;call clear_top(q);f=steps(30)%f;a=steps(30)%a
 before=input_bits(q,f,a);call save_state('POPULATED_BEFORE.bin',accepted)
 ! Clean direct result exists before the rejected work, from the same true prior.
 call trial_thermal47(context,accepted,q,f,a,steps(30)%clock,steps(30)%dt,direct)
 if(.not.direct%produced.or.direct%status/=T47_OK)error stop 'REAL_CLEAN_DIRECT'
 call save_state('VALID_DIRECT.bin',direct%candidate)
 caseid=30;stage=1;bad_atmos=a;bad_atmos%shortwave_j_m2=10000000d0;active_atmos=bad_atmos
 call trial_thermal47(context,accepted,q,f,bad_atmos,steps(30)%clock,steps(30)%dt,bad,observe)
 if(bad%produced.or.bad%status/=T47_PARENT.or.bad%parent_status/=4504.or.bad%parent_calls/=2)error stop 'REAL_RANGE_REFUSAL_ROLE'
 call save_state('BAD_CANDIDATE.bin',bad%candidate);call save_state('EMPTY_CANDIDATE.bin',empty_state)
 if(file_bytes('BAD_CANDIDATE.bin')/=file_bytes('EMPTY_CANDIDATE.bin'))error stop 'PARTIAL_CANDIDATE'
 call save_state('POPULATED_AFTER.bin',accepted)
 if(file_bytes('POPULATED_BEFORE.bin')/=file_bytes('POPULATED_AFTER.bin'))error stop 'PUBLISHED_STATE_REFUSAL_MUTATION'
 if(any(before/=input_bits(q,f,a)))error stop 'VALID_INPUT_CHANGED_BY_REFUSAL'
 ! No assignment restoring accepted occurs between refusal and this valid retry.
 stage=0;active_atmos=a
 call trial_thermal47(context,accepted,q,f,a,steps(30)%clock,steps(30)%dt,retry,observe)
 if(.not.retry%produced.or.retry%status/=T47_OK)error stop 'REAL_VALID_RETRY'
 call save_state('VALID_RETRY.bin',retry%candidate)
 if(file_bytes('VALID_DIRECT.bin')/=file_bytes('VALID_RETRY.bin'))error stop 'RETRY_DIFFERS_FROM_CLEAN_DIRECT'
 if(any(before/=input_bits(q,f,a)))error stop 'RETRY_INPUT_CHANGED'
 call print_result(30,q,retry)
 ! Pure ownership negatives must reject before any numerical parent call.
 foreign=context;foreign%identity=repeat('f',64)
 if(foreign%identity==context%identity)foreign%identity=repeat('0',64)
 call trial_thermal47(foreign,accepted,q,f,a,steps(30)%clock,steps(30)%dt,bad,observe)
 if(bad%status/=T47_CONTEXT.or.bad%produced.or.bad%parent_calls/=0)error stop 'FOREIGN_CONTEXT_NOT_REFUSED'
 call trial_thermal47(context,accepted,q,f,a,steps(30)%clock+1d0,steps(30)%dt,bad,observe)
 if(bad%status/=T47_PREFIX.or.bad%produced.or.bad%parent_calls/=0)error stop 'STALE_CLOCK_NOT_REFUSED'
 poison=accepted;poison%last%bare%soil%temperature(1)=poison%last%bare%soil%temperature(1)+1d0
 call trial_thermal47(context,poison,q,f,a,steps(30)%clock,steps(30)%dt,bad,observe)
 if(bad%status/=T47_PREFIX.or.bad%produced.or.bad%parent_calls/=0)error stop 'STALE_CACHE_NOT_REFUSED'
 call save_state('AFTER_ALL_NEGATIVES.bin',accepted)
 if(file_bytes('POPULATED_BEFORE.bin')/=file_bytes('AFTER_ALL_NEGATIVES.bin'))error stop 'OWNERSHIP_NEGATIVE_MUTATION'
 write(*,'(a,1x,i0)')'OWNER47_REAL_REFUSAL_PARENTS',2
 write(*,'(a,1x,i0)')'OWNER47_ZERO_PARENT_OWNERSHIP_NEGATIVES',3
 close(parent_unit)
contains
 subroutine clear_top(q)
  type(soil_energy08_request_t),intent(inout)::q
  if(q%heat_into(1)/=0d0.or.q%gas_face(1)/=0d0)error stop 'UNKNOWN_TOP_OWNER'
  q%contact(1)=0d0;q%contact_t(1)=0d0;q%water_boundary_t(1)=0d0
  q%contact_available(1)=.false.;q%water_boundary_available(1)=.false.
 end subroutine
 function file_bytes(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::u,n
  inquire(file=path,size=n);allocate(character(n)::body)
  open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end function
 subroutine save_state(path,s)
  character(*),intent(in)::path
  type(thermal47_state_t),intent(in)::s
  integer::u
  integer(int64),allocatable::encoded(:)
  open(newunit=u,file=path,status='new',access='stream',form='unformatted')
  write(u)s%ready,s%context_identity,s%steps,s%clock,s%energy_origin,s%energy_exterior,s%water_origin,s%water_exterior,s%vapor_export
  write(u)allocated(s%water)
  if(allocated(s%water))write(u)size(s%water),s%water
  write(u)allocated(s%temperature)
  if(allocated(s%temperature))write(u)size(s%temperature),s%temperature
  encoded=capture(s%last);write(u)size(encoded),encoded;close(u)
 end subroutine
 subroutine print_result(index,q,s)
  integer,intent(in)::index
  type(soil_energy08_request_t),intent(in)::q
  type(thermal47_trial_t),intent(in)::s
  type(bare_atmosphere45_result_t)::h
  h=s%candidate%last
  write(*,'(a,6(1x,i0))')'OWNER47',index,s%status,s%parent_status,s%parent_calls,s%candidate%steps,h%iterations
  call write_energy08_request(6,q)
  write(*,'(a,13(1x,es26.17e3))')'JOINT',h%bare%surface_temperature,h%trial_skin_c,h%optical_used_j_m2, &
   h%optical_actual_j_m2,h%optical_law_residual_j_m2,h%absorbed_shortwave_j_m2,h%absorbed_longwave_j_m2, &
   h%outgoing_longwave_j_m2,h%sensible_air_j_m2,h%soil_stock_change_j_cm2,h%external_soil_j_cm2,h%skin_residual_j_cm2,h%combined_residual_j_cm2
  call write_energy08_result(6,h%bare%soil)
  write(*,'(a,9(1x,es46.35e4))')'ORIGIN47',s%stock0,s%stock1,s%exterior,s%interval_residual, &
   s%candidate%energy_origin,s%candidate%energy_exterior,s%origin_residual,s%water_residual,s%candidate%vapor_export
 end subroutine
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
 include 'owner_probe_io.inc'
end program
