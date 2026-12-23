! New labelled two-interval owner composition, never an old model period.
program phase_bare49_driver
 use iso_fortran_env,only:int64,real64,real128
 use mod_phase_bare_owner49
 use mod_phase_bare49_codec
 use mod_phase_cache49_codec
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 use mod_open_phase43_observer,only:save
 use mod_terminal_liquid_soil49
 implicit none
 type(phase_bare49_context_t)::c
 type(phase_bare49_state_t)::seed,accepted,cold,final,invalid
 type(phase_bare49_trial_t)::phase,direct,bad,retry
 type(soil_energy08_request_t)::r,q
 type(pure_water31_properties_t)::p
 type(open_water33_state_t)::s
 type(open_water33_forcing_t)::of
 type(atmosphere39_forcing_t)::a,ba
 type(bare_surface15_forcing_t)::f
 type(phase_soil49_policy_t)::receiver
 type(terminal_liquid_soil49_result_t)::cache
 integer(int64),allocatable::before(:),after(:),words(:),canonical(:),mutant(:)
 integer::status,u,j,parent_unit,ordinal=0,stage=0,failure_word
 character(64)::mode,identity
 call get_command_argument(1,mode);call get_command_argument(2,identity)
 if(len_trim(identity)/=64)error stop 'BOUND_IDENTITY_REQUIRED'
 call fixture(r)
 p=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'LABELLED_CONTROL_NOT_HISTORICAL')
 s=open_water33_state_t(pure_water31_state_t(0d0,.001d0,-5d0),.true.)
 receiver=phase_soil49_policy_t(.true.,TLS49_SOIL_TOP_LIQUID,'LABELLED_INTERNAL_SOIL49_RECEIVER')
 a=atmosphere39_forcing_t(18000d0,25920d0,86.4d0,.15d0,.98d0,5.67d-8,432d0,15d0,.true.,.true.,'NEW_INTERNAL_RECEIVER49_NOT_HISTORICAL')
 of=open_water33_forcing_t(0d0,0d0,-5d0,15d0,0d0,0d0,0d0,.true.,.true.,.true.,'NEW_INTERNAL_RECEIVER49_NOT_HISTORICAL')
 call create_phase_bare49(r,p,receiver,identity,c,status)
 if(status/=O49_OK)error stop 'NEW_SHARED_CONTEXT'
 if(trim(mode)=='cache')then
  do j=1,2
   call load_words('CACHE49-'//achar(48+j)//'.bin',words)
   call decode_phase_cache49(words,2,cache,status,failure_word)
   write(*,*)'CACHE_DECODE',j,status,failure_word
   if(status/=PC49_OK)error stop 'INDEPENDENT_ORIGINAL_CACHE_REFUSED'
   call encode_phase_cache49(cache,2,canonical,status)
   if(status/=PC49_OK.or.size(canonical)/=size(words))error stop 'CACHE_CANONICAL_LENGTH'
   if(any(canonical/=words))error stop 'CACHE_CANONICAL_WORDS'
   call save('CACHE49-'//achar(48+j)//'-GNU.bin',cache%phase)
  enddo
  write(*,*)'CACHE49_ORIGINAL_WORDS_PASS_NO_MODEL_CALLS';stop
 endif
 ! This additional fresh-worker mode performs only codec operations.
 if(trim(mode)=='final-cold')then
  call load_words('BARE_COLD.bin',words)
  call decode_phase_bare49(c,words,.002d0,final,status)
  if(status/=C49_OK)error stop 'FRESH_FINAL_COLD_REFUSED'
  call capture(final,canonical);call equal(words,canonical,'FRESH_FINAL_COLD_WORDS')
  call persist('BARE_FRESH_ROUNDTRIP.bin',canonical)
  write(*,*)'FINAL_COLD49_FRESH_NO_MODEL_CALLS_PASS';stop
 endif
 f%soil_contact=1d-5;f%forcing_available=.true.;f%rain_temperature_available=.true.
 f%actual_water_fluxes=.true.;f%bare_massless_domain_declared=.true.
 open(newunit=parent_unit,file='BARE_PARENTS.txt',status='new',action='write')
 if(trim(mode)=='resume')then
  call load_words('PHASE_COLD.bin',words)
  call decode_phase_bare49(c,words,.001d0,accepted,status)
  if(status/=C49_OK)error stop 'FRESH_PHASE_COLD'
 else
  if(trim(mode)/='continuous')error stop 'UNKNOWN_MODE'
  call seed_phase_bare49(c,r,s,0d0,seed,status)
  if(status/=O49_OK)error stop 'NEW_SHARED_SEED'
  call capture(seed,before);call persist('SEED.bin',before)
  call trial_phase49(c,seed,r,of,a,1d-5,0d0,.001d0,phase)
  write(*,*)'ACTUAL_PHASE',phase%status,phase%parent_status,phase%parent_calls,phase%produced
  if(.not.phase%produced)error stop 'NEW_SHARED_PHASE_REFUSED'
  call capture(seed,after);call equal(before,after,'PHASE_CHANGED_ACCEPTED_SEED')
  accepted=phase%candidate;call capture(accepted,words);call persist('PHASE_COLD.bin',words)
  call save('OWNED_PHASE_GNU.bin',accepted%last_phase%phase)
  call encode_phase_cache49(accepted%last_phase,2,words,status)
  if(status/=PC49_OK)error stop 'OWNED_PHASE_CACHE_INVALID'
  call persist('OWNED_PHASE_CACHE.bin',words)
  call report('PHASE',r,phase)
 endif
 q=r;q%water0=accepted%water;q%water1=accepted%water;q%temperature0=accepted%temperature
 q%water_face=0d0;q%gas_in=0d0;q%gas_out=0d0
 q%water_boundary_available(1)=.true.;q%water_boundary_t(1)=15d0
 call capture(accepted,before)
 stage=0
 call trial_bare49(c,accepted,q,f,a,.001d0,.001d0,direct,observe)
 write(*,*)'ACTUAL_BARE',direct%status,direct%parent_status,direct%parent_calls,direct%produced
 if(.not.direct%produced)error stop 'NEW_SHARED_BARE_REFUSED'
 call capture(direct%candidate,words);call persist('BARE_DIRECT.bin',words)
 call report('BARE',q,direct)
 if(trim(mode)=='continuous')then
  ba=a;ba%shortwave_j_m2=10000000d0;stage=1
  call trial_bare49(c,accepted,q,f,ba,.001d0,.001d0,bad,observe)
  write(*,*)'ACTUAL_REFUSAL',bad%status,bad%parent_status,bad%physical_parent_status,bad%parent_calls,bad%produced
  if(bad%status/=O49_PARENT.or.bad%produced.or.bad%parent_calls<1)error stop 'REAL_PARENT_REFUSAL_REQUIRED'
  if(bad%candidate%ready.or.allocated(bad%candidate%water).or.allocated(bad%candidate%temperature))error stop 'REFUSAL_PARTIAL_OWNER'
  call capture(accepted,after);call equal(before,after,'REFUSAL_CHANGED_ACCEPTED_STATE')
  call persist('AFTER_REFUSAL.bin',after)
  stage=2
  call trial_bare49(c,accepted,q,f,a,.001d0,.001d0,retry,observe)
  if(.not.retry%produced)error stop 'DIRECT_RETRY_FAILED'
  call capture(retry%candidate,canonical);call equal(words,canonical,'DIRECT_RETRY_CHANGED_COMPLETE_STATE')
  call persist('BARE_RETRY.bin',canonical)
 endif
 close(parent_unit)
 call decode_phase_bare49(c,words,.002d0,final,status)
 if(status/=C49_OK)error stop 'FINAL_COLD_REFUSED'
 call capture(final,canonical);call equal(words,canonical,'FINAL_COLD_WORDS')
 call persist('BARE_COLD_ROUNDTRIP.bin',canonical)
 ! Every actual one-word mutation must fail or roundtrip to its literal input;
 ! typed selected structural/semantic mutations below must always be refused.
 do j=1,19
  mutant=words
  select case(j)
  case(1);mutant(1)=0
  case(2);mutant(2)=2
  case(3);mutant(3)=3
  case(4);mutant(4)=2
  case(5);mutant(5)=0
  case(6);mutant(6)=0
  case(7);mutant(14)=-1
  case(8);mutant(15)=0
  case(9);mutant(16)=0
  case(10);mutant(17)=0
  case(11);mutant(18)=0
  case(12);mutant(19)=0
  case(13);mutant(20)=3
  case(14);mutant(21)=int(z'7ff8000000000000',int64)
  case(15);mutant=words(:size(words)-1)
  case(16);mutant=[words,0_int64]
  case(17);mutant(34)=1 ! Empty bulk T must remain unavailable, no fake temperature.
  case(18);mutant(35:36)=transfer(0._real128,[0_int64],2) ! Lost combined origin.
  case(19);mutant(55)=0 ! Produced phase cache cannot masquerade as default.
  end select
  call decode_phase_bare49(c,mutant,.002d0,invalid,status)
  write(*,*)'CODEC_NEGATIVE',j,status
  if(status==C49_OK.or.invalid%ready.or.allocated(invalid%water))error stop 'TYPED_CODEC_MUTANT_PUBLISHED_STATE'
 enddo
 write(*,*)'OWNED49_LOCAL_COMPOSITION_PASS_BOUNDED_NOT_GLOBAL'
contains
 subroutine fixture(q)
  type(soil_energy08_request_t),intent(out)::q
  integer::i,status
  q=soil_energy08_request_t();allocate(q%material(2))
  do i=1,2
   call initialize_linear_mixture_sensible_storage_parameters(.5d0,1.1d0+real(i,real64)*.1d0,4.18d0,.001212d0,0d0,q%material(i),status)
   if(status/=0)error stop 'LABELLED_MATERIAL_INVALID'
  enddo
  q%dz=[5d0,10d0];q%water0=[.25d0,.25d0];q%water1=q%water0;q%temperature0=[15d0,15d0]
  q%conductance=[.00004d0];q%water_face=[0d0,0d0,0d0];q%gas_face=q%water_face
  q%water_in=[0d0,0d0];q%water_out=q%water_in;q%gas_in=q%water_in;q%gas_out=q%water_in
  q%water_source_t=[15d0,15d0];q%gas_source_t=q%water_source_t
  q%water_source_available=[.true.,.true.];q%gas_source_available=q%water_source_available
  q%water_boundary_t=[15d0,15d0];q%gas_boundary_t=q%water_boundary_t
  q%water_boundary_available=.true.;q%gas_boundary_available=.true.
  q%heat_available=.true.;q%contact_available=.true.;q%contact=[0d0,.00002d0];q%contact_t=[15d0,15d0]
  q%water1(1)=q%water0(1)+.0001d0/q%dz(1);q%water_face(1)=.0001d0
  q%gas_out=max(q%dz*(q%water1-q%water0),0d0)
  q%water_boundary_available(1)=.false.;q%water_boundary_t(1)=0d0
 end subroutine
 subroutine capture(value,w)
  type(phase_bare49_state_t),intent(in)::value
  integer(int64),allocatable,intent(out)::w(:)
  integer::code
  call encode_phase_bare49(c,value,w,code)
  if(code/=C49_OK)then
   write(*,*)'ENCODE_REFUSAL',code,value%steps,value%phase_steps,value%bare_steps
   error stop 'FULL_OWNED_CODEC_REFUSED'
  endif
 end subroutine
 subroutine persist(path,w)
  character(*),intent(in)::path
  integer(int64),intent(in)::w(:)
  integer::unit
  open(newunit=unit,file=path,status='new',access='stream',form='unformatted',action='write')
  write(unit)w;close(unit)
 end subroutine
 subroutine load_words(path,w)
  character(*),intent(in)::path
  integer(int64),allocatable,intent(out)::w(:)
  integer::unit,n
  inquire(file=path,size=n)
  if(n<0.or.mod(n,8)/=0.or.n>800000)error stop 'INVALID_WORD_FILE'
  allocate(w(n/8));open(newunit=unit,file=path,status='old',access='stream',form='unformatted',action='read')
  read(unit)w;close(unit)
 end subroutine
 subroutine equal(x,y,label)
  integer(int64),intent(in)::x(:),y(:)
  character(*),intent(in)::label
  if(size(x)/=size(y))then
   write(*,*)label;error stop 'FULL_STATE_WORD_LENGTH'
  endif
  if(any(x/=y))then
   write(*,*)label;error stop 'FULL_STATE_WORDS'
  endif
 end subroutine
 subroutine report(label,request,t)
  character(*),intent(in)::label
  type(soil_energy08_request_t),intent(in)::request
  type(phase_bare49_trial_t),intent(in)::t
  write(*,'(a,1x,a,5(1x,es52.35e4))')'OWNED_BUDGET',label,t%interval_energy,t%origin_energy,t%origin_water,t%exterior_energy,t%exterior_water
  call write_energy08_request(6,request)
  if(label=='PHASE')then
   call write_energy08_result(6,t%candidate%last_phase%soil)
  else
   write(*,'(a,1x,es26.17e3)')'BARE_SKIN',t%candidate%bare%last%bare%surface_temperature
   call write_energy08_result(6,t%candidate%bare%last%bare%soil)
  endif
 end subroutine
 subroutine observe(x,request,forcing,bare)
  real(real64),intent(in)::x
  type(soil_energy08_request_t),intent(in)::request
  type(bare_surface15_forcing_t),intent(in)::forcing
  type(bare_surface15_result_t),intent(in)::bare
  type(soil_energy08_request_t)::actual
  ordinal=ordinal+1
  write(parent_unit,'(a,3(1x,i0),1x,l1,1x,es26.17e3)')'ACTUAL_BARE_PARENT',ordinal,stage,bare%status,bare%produced,x
  write(parent_unit,'(a,8(1x,es26.17e3),4(1x,l1))')'FORCING',forcing%radiation,forcing%air_contact,forcing%air_temperature, &
   forcing%soil_contact,forcing%rain,forcing%rain_temperature,forcing%evaporation,forcing%runoff, &
   forcing%forcing_available,forcing%rain_temperature_available,forcing%actual_water_fluxes,forcing%bare_massless_domain_declared
  call write_energy08_request(parent_unit,request)
  if(bare%produced)then
   write(parent_unit,'(a,8(1x,es26.17e3))')'BARE',bare%surface_temperature,bare%air_energy,bare%rain_energy,bare%vapor_energy, &
    bare%runoff_energy,bare%surface_mass_residual,bare%surface_energy_residual,bare%combined_energy_residual
   actual=request;actual%contact(1)=forcing%soil_contact;actual%contact_t(1)=bare%surface_temperature
   actual%contact_available(1)=.true.;actual%water_boundary_t(1)=bare%surface_temperature;actual%water_boundary_available(1)=.true.
   call write_energy08_request(parent_unit,actual);call write_energy08_result(parent_unit,bare%soil)
  endif
 end subroutine
end program
