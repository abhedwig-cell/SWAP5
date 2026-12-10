program owned_transition52_controls
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_transition52_owner
 use mod_transition52_codec
 use mod_terminal_explicit_soil52
 use mod_partial_phase_soil51
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 use mod_open_phase43_observer,only:save
 implicit none
 type(transition52_context_t)::context
 type(transition52_state_t)::state,sentinel
 type(transition52_trial_t)::trial,direct,bad,nonfinite
 type(soil_energy08_request_t)::r
 type(open_water33_forcing_t)::f,active,bad_f
 type(atmosphere39_forcing_t)::a,bad_a
 type(open_water33_state_t)::initial,caloric
 type(open_water33_result_t)::phase
 type(pure_water31_properties_t)::p
 integer(int64),allocatable::before(:),after(:),words(:),reference(:),mutant(:),discard(:)
 real(real128)::contact,qa
 real(real64)::dt,k,volume
 integer::i,j,status,code,calls,stage=0,serial=0,soil_serial=0,branch,u,parents,phase_log,unit,nbytes
 character(64)::identity
 character(128)::mode,path
 read(*,'(a)')identity;call get_command_argument(1,mode)
 call fixture()
 p=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'MANUFACTURED_E52_OWNER')
 call create_transition52(r,p,identity,context,status);if(status/=T52_OK)error stop 'OWNER52_CONTEXT'
 if(trim(mode)=='cold')then
  call load('checkpoint.bin',words);call decode_transition52(context,words,state,status)
 else
  initial=open_water33_state_t(pure_water31_state_t(1d0,1d0,0d0),.true.)
  call seed_transition52(context,r,initial,0d0,state,status)
 endif
 if(status/=T52_OK)error stop 'OWNER52_INITIAL_STATE'
 open(newunit=parents,file='SOIL_PARENT.txt',status='new',action='write')
 open(newunit=phase_log,file='PHASE_INPUT.txt',status='new',action='write')
 call encode_transition52(context,state,words,status);if(status/=C52_OK)error stop 'OWNER52_SEED_ENCODE'
 write(path,'(a,i0,a)')'STATE-',state%steps,'.bin';call store(trim(path),words)
 do i=state%steps+1,3
  dt=.001d0;if(i==2)dt=.002d0
  k=0d0;branch=i
  f=open_water33_forcing_t(0d0,0d0,0d0,10d0,0d0,0d0,1d0,.true.,.true.,.true.,'MANUFACTURED_E52_OWNER')
  a=atmosphere39_forcing_t(83395d0,0d0,86400d0*dt,0d0,0d0,5.67d-8,0d0,15d0,.true.,.true.,'MANUFACTURED_E52_OWNER')
  if(i==2)a%shortwave_j_m2=312885d0
  r%heat_into=0d0
  if(i<3)then
   stage=-1
   call preview_transition52(context,state,f,a,k,branch,phase,active,contact,qa,status)
   if(status/=0)error stop 'OWNER52_PREVIEW'
   caloric=open_water33_state_t(pure_water31_state_t(state%liquid,real(state%phase_mass_balance-real(state%liquid,real128),real64),0d0),.true.)
   call phase_observe(p,caloric,active,phase,1)
   volume=phase%liquid_export/10d0
  else
   f=open_water33_forcing_t();a=atmosphere39_forcing_t();volume=0d0;r%heat_into(1)=.125d0
  endif
  r%water0=state%water;r%temperature0=state%temperature;r%water1=state%water
  r%water1(1)=state%water(1)+volume/r%dz(1);r%water_face=[volume,0d0,0d0]
  r%gas_in=max(-r%dz*(r%water1-r%water0),0d0);r%gas_out=max(r%dz*(r%water1-r%water0),0d0)
  call encode_transition52(context,state,before,status);if(status/=C52_OK)error stop 'OWNER52_BEFORE'
  if(i==2)then
   stage=1;call trial_transition52(context,state,r,f,a,k,state%clock,dt,branch,direct,soil_observe,phase_observe)
   if(.not.direct%produced)error stop 'OWNER52_DIRECT'
   call encode_transition52(context,direct%candidate,reference,status);if(status/=C52_OK)error stop 'OWNER52_DIRECT_ENCODE'
   stage=2;bad_a=a;bad_a%shortwave_j_m2=1d9
   call trial_transition52(context,state,r,f,bad_a,k,state%clock,dt,branch,bad,soil_observe,phase_observe)
   if(bad%produced.or.bad%status/=T52_PARENT.or.bad%parent_status/=TE52_PHASE.or.bad%phase_status/=OW33_THERMAL) &
    error stop 'OWNER52_REAL_CALORIC_REFUSAL_REQUIRED'
   if(bad%candidate%ready.or.allocated(bad%candidate%water).or.bad%candidate%phase_mass_balance/=0)error stop 'OWNER52_PARTIAL_REFUSAL'
   call encode_transition52(context,bad%candidate,discard,status)
   if(status==C52_OK.or.size(discard)/=0)error stop 'OWNER52_REFUSED_ENCODABLE'
   stage=4;bad_f=f;bad_f%heat=ieee_value(0d0,ieee_quiet_nan)
   call trial_transition52(context,state,r,bad_f,a,k,state%clock,dt,branch,nonfinite,soil_observe,phase_observe)
   if(nonfinite%produced.or.nonfinite%status/=T52_PARENT.or.nonfinite%parent_status/=TE52_INPUT.or.nonfinite%phase_calls/=0) &
    error stop 'OWNER52_NONFINITE_REFUSAL'
   call encode_transition52(context,state,after,status)
   if(status/=C52_OK.or.size(before)/=size(after))error stop 'OWNER52_REFUSAL_CHANGED_SHAPE'
   if(any(before/=after))error stop 'OWNER52_ACCEPTED_PREFIX_MUTATION'
   call store('REFUSAL-BEFORE.bin',before);call store('REFUSAL-AFTER.bin',after)
   stage=3
  else if(i==3)then
   stage=1;call trial_transition52(context,state,r,f,a,k,state%clock,dt,branch,direct,soil_observe,phase_observe)
   if(.not.direct%produced)error stop 'OWNER52_BARE_DIRECT'
   call encode_transition52(context,direct%candidate,reference,status);if(status/=C52_OK)error stop 'OWNER52_BARE_DIRECT_ENCODE'
   bad_f=f;bad_f%rain=.001d0;stage=5
   call trial_transition52(context,state,r,bad_f,a,k,state%clock,dt,branch,bad,soil_observe,phase_observe)
   if(bad%produced.or.bad%status/=T52_BRANCH.or.bad%phase_calls/=0)error stop 'OWNER52_BARE_DROPPED_PHASE_DEMAND'
   call encode_transition52(context,state,after,status)
   if(status/=C52_OK.or.any(before/=after))error stop 'OWNER52_BARE_REFUSAL_MUTATION'
   call store('BARE-REFUSAL-BEFORE.bin',before);call store('BARE-REFUSAL-AFTER.bin',after)
   stage=3
  else
   stage=0
  endif
  call trial_transition52(context,state,r,f,a,k,state%clock,dt,branch,trial,soil_observe,phase_observe)
  if(.not.trial%produced)then
   write(*,'(a,4(1x,i0))')'OWNER52_REFUSAL',i,trial%status,trial%parent_status,trial%phase_status
   error stop 'OWNER52_VALID_TRIAL_REFUSED'
  endif
  call encode_transition52(context,trial%candidate,words,status);if(status/=C52_OK)error stop 'OWNER52_CANDIDATE_ENCODE'
  if(i>=2)then
   if(size(words)/=size(reference))error stop 'OWNER52_RETRY_SIZE'
   if(any(words/=reference))error stop 'OWNER52_DIRECT_RETRY_WITHOUT_RESTORE_CHANGED'
   write(path,'(a,i0,a)')'DIRECT-STEP',i,'.bin';call store(trim(path),reference)
   write(path,'(a,i0,a)')'RETRY-STEP',i,'.bin';call store(trim(path),words)
  endif
  write(*,'(a,2(1x,i0),6(1x,es52.35e4))')'OWNER52_ACCEPT',i,trial%status,trial%interval_energy,trial%origin_energy, &
   trial%origin_mass,trial%exterior_energy,trial%exterior_mass,trial%candidate%phase_mass_balance
  state=trial%candidate;write(path,'(a,i0,a)')'STATE-',i,'.bin';call store(trim(path),words)
  if(i==1.and.trim(mode)/='cold')call store('checkpoint.bin',words)
 enddo
 call encode_transition52(context,state,before,status);if(status/=C52_OK)error stop 'OWNER52_FINAL_ENCODE'
 do j=1,22
  mutant=before
  select case(j)
  case(1);mutant(1)=0
  case(2);mutant(2)=2
  case(3);mutant(3)=3
  case(4);mutant(4)=2
  case(5);mutant(5)=0
  case(6);mutant(13)=2
  case(7);mutant(14)=-1
  case(8);mutant(15)=transfer(ieee_value(0d0,ieee_quiet_nan),0_int64)
  case(9);mutant(16)=transfer(1d0,0_int64)
  case(10);mutant(17:18)=transfer(1._real128,[0_int64],2)
  case(11);mutant(19:20)=transfer(0._real128,[0_int64],2)
  case(12);mutant(21:22)=transfer(0._real128,[0_int64],2)
  case(13);mutant(23:24)=transfer(0._real128,[0_int64],2)
  case(14);mutant(25:26)=transfer(1._real128,[0_int64],2)
  case(15);mutant(27)=0
  case(16);mutant(28)=3
  case(17);mutant(29)=transfer(-1d0,0_int64)
  case(18);mutant(31)=0
  case(19);mutant(32)=3
  case(20);mutant(33)=transfer(-1d0,0_int64)
  case(21);mutant=before(:size(before)-1)
  case(22);mutant=[before,0_int64]
  end select
  sentinel=state;call decode_transition52(context,mutant,sentinel,status)
  if(status==C52_OK)error stop 'OWNER52_MALFORMED_IMPORT_ACCEPTED'
  call encode_transition52(context,sentinel,after,code)
  if(code/=C52_OK.or.size(before)/=size(after))error stop 'OWNER52_IMPORT_CHANGED_SHAPE'
  if(any(before/=after))error stop 'OWNER52_IMPORT_MUTATED_SENTINEL'
  write(path,'(a,i0,a)')'NEGATIVE-',j,'.bin';call store(trim(path),mutant)
  write(*,'(a,2(1x,i0))')'NATIVE52_REFUSAL',j,status
 enddo
 ! A separate actual non-dyadic full export must retain its signed rounding ledger.
 i=4;stage=7;k=.001d0;dt=.001d0
 r%water0=[.25d0,.25d0];r%water1=r%water0;r%temperature0=[15d0,15d0];r%heat_into=0d0
 r%water_face=0d0;r%gas_face=0d0;r%water_in=0d0;r%water_out=0d0;r%gas_in=0d0;r%gas_out=0d0
 initial=open_water33_state_t(pure_water31_state_t(.7d0,9.3d0,0d0),.true.)
 call seed_transition52(context,r,initial,0d0,state,status);if(status/=T52_OK)error stop 'OWNER52_ROUNDING_SEED'
 call encode_transition52(context,state,before,status);if(status/=C52_OK)error stop 'OWNER52_ROUNDING_SEED_CODEC'
 call store('ROUNDING-0.bin',before)
 f=open_water33_forcing_t(0d0,0d0,0d0,10d0,0d0,0d0,7d0/93d0,.true.,.true.,.true.,'MANUFACTURED_E52_ROUNDING')
 a=atmosphere39_forcing_t(4d6,0d0,86.4d0,0d0,0d0,5.67d-8,0d0,15d0,.true.,.true.,'MANUFACTURED_E52_ROUNDING')
 call preview_transition52(context,state,f,a,k,T52_TERMINAL,phase,active,contact,qa,status)
 if(status/=0)error stop 'OWNER52_ROUNDING_PREVIEW'
 volume=phase%liquid_export/10d0;r%water1(1)=state%water(1)+volume/r%dz(1);r%water_face(1)=volume
 r%gas_out=max(r%dz*(r%water1-r%water0),0d0)
 call trial_transition52(context,state,r,f,a,k,state%clock,dt,T52_TERMINAL,trial,soil_observe,phase_observe)
 if(.not.trial%produced.or..not.trial%candidate%phase_empty)error stop 'OWNER52_ROUNDING_TRIAL'
 if(trial%candidate%phase_mass_balance==0)error stop 'OWNER52_ROUNDING_DISCREPANCY_ERASED'
 call encode_transition52(context,trial%candidate,words,status);if(status/=C52_OK)error stop 'OWNER52_ROUNDING_CODEC'
 call store('ROUNDING-1.bin',words)
 write(*,'(a,6(1x,es52.35e4))')'OWNER52_ROUNDING',trial%interval_energy,trial%origin_energy, &
  trial%origin_mass,trial%exterior_energy,trial%exterior_mass,trial%candidate%phase_mass_balance
 close(parents);close(phase_log)
 write(*,'(a)')'OWNER52_PRIMARY_MASS_REFUSAL_RETRY_AND_TYPED_IMPORT_CONTROLS_EXECUTED_NOT_INDEPENDENTLY_QUALIFIED'
 contains
 subroutine fixture()
  integer::i,code
  allocate(r%material(2))
  do i=1,2
   call initialize_linear_mixture_sensible_storage_parameters(theta_sat=.45d0,solid_heat_capacity_j_cm3_k=1.4d0, &
    liquid_heat_capacity_j_cm3_k=4.18d0,gas_heat_capacity_j_cm3_k=.001212d0,reference_temperature_c=0d0,parameters=r%material(i),status=code)
   if(code/=0)error stop 'OWNER52_MATERIAL'
  enddo
  r%dz=[5d0,10d0];r%water0=[.25d0,.25d0];r%water1=r%water0;r%temperature0=[15d0,15d0];r%conductance=[.01d0]
  r%water_face=[0d0,0d0,0d0];r%gas_face=[0d0,0d0,0d0]
  r%water_in=[0d0,0d0];r%water_out=[0d0,0d0];r%gas_in=[0d0,0d0];r%gas_out=[0d0,0d0]
  r%water_source_t=[10d0,10d0];r%gas_source_t=[10d0,10d0]
  r%water_source_available=[.true.,.true.];r%gas_source_available=[.true.,.true.];r%heat_available=.true.
 end subroutine
 subroutine soil_observe(request,result)
  type(soil_energy08_request_t),intent(in)::request
  type(soil_energy08_result_t),intent(in)::result
  soil_serial=soil_serial+1
  write(parents,'(a,2(1x,i0))')'ENERGY08_STEP',soil_serial,1
  call write_energy08_request(parents,request);call write_energy08_result(parents,result)
  write(*,'(a,3(1x,i0))')'SOIL52_OWNER',i,stage,soil_serial
 end subroutine
 subroutine phase_observe(properties,prior,active,phase,calls)
  type(pure_water31_properties_t),intent(in)::properties
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::active
  type(open_water33_result_t),intent(in)::phase
  integer,intent(in)::calls
  serial=serial+1;write(path,'(a,i0,a)')'PHASE-',serial,'.bin';call save(trim(path),phase)
  write(phase_log,'(a,5(1x,i0))')'PHASE52_OWNER',i,stage,serial,calls,phase%status
  write(phase_log,'(13(es26.17e3,1x))')properties%ice_cp,properties%tmin,properties%tmax, &
   prior%water%liquid,prior%water%ice,prior%water%temperature,active%snow,active%rain,active%snow_t,active%rain_t, &
   active%heat,active%sublimation,active%retention
  write(phase_log,'(5(l1,1x))')properties%available,prior%temperature_available,active%available,active%snow_t_known,active%rain_t_known
 end subroutine
 subroutine store(path,body)
  character(*),intent(in)::path
  integer(int64),intent(in)::body(:)
  integer::u
  open(newunit=u,file=path,status='new',access='stream',form='unformatted');write(u)body;close(u)
 end subroutine
 subroutine load(path,body)
  character(*),intent(in)::path
  integer(int64),allocatable,intent(out)::body(:)
  integer::u,n
  inquire(file=path,size=n);if(mod(n,8)/=0.or.n<1.or.n>800000)error stop 'OWNER52_BAD_FILE_SIZE'
  allocate(body(n/8));open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end subroutine
end program
