program owned_partial51_controls
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_partial_phase51_owner
 use mod_partial_phase51_codec
 use mod_partial_phase_soil51
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 use mod_open_phase43_observer,only:save
 implicit none
 type(partial51_context_t)::context
 type(partial51_state_t)::state,sentinel
 type(partial51_trial_t)::trial,direct,bad,nonfinite
 type(partial_phase51_proposal_t)::proposal
 type(soil_energy08_request_t)::r
 type(open_water33_forcing_t)::f,active,bad_f
 type(atmosphere39_forcing_t)::a,bad_a
 type(open_water33_state_t)::initial,caloric
 type(open_water33_result_t)::phase
 type(pure_water31_properties_t)::p
 integer(int64),allocatable::before(:),after(:),words(:),reference(:),mutant(:),discard(:)
 real(real128)::contact,qa
 real(real64)::dt,k,volume
 integer::i,j,status,code,calls,stage=0,serial=0,soil_serial=0,u,parents,phase_log,unit,nbytes
 character(64)::identity
 character(128)::mode,path
 read(*,'(a)')identity;call get_command_argument(1,mode)
 call fixture()
 p=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'MANUFACTURED_E51_OWNER')
 call create_partial51(r,p,identity,context,status);if(status/=O51_OK)error stop 'OWNER51_CONTEXT'
 if(trim(mode)=='cold')then
  call load('checkpoint.bin',words);call decode_partial51(context,words,state,status)
 else
  initial=open_water33_state_t(pure_water31_state_t(.7d0,9.3d0,0d0),.true.)
  call seed_partial51(context,r,initial,0d0,state,status)
 endif
 if(status/=O51_OK)error stop 'OWNER51_INITIAL_STATE'
 open(newunit=parents,file='SOIL_PARENT.txt',status='new',action='write')
 open(newunit=phase_log,file='PHASE_INPUT.txt',status='new',action='write')
 call encode_partial51(context,state,words,status);if(status/=C51_OK)error stop 'OWNER51_SEED_ENCODE'
 write(path,'(a,i0,a)')'STATE-',state%steps,'.bin';call store(trim(path),words)
 do i=state%steps+1,3
  dt=.001d0;if(i==2)dt=.002d0
  k=dt
  f=open_water33_forcing_t(0d0,0d0,0d0,10d0,0d0,0d0,7d0/93d0,.true.,.true.,.true.,'MANUFACTURED_E51_OWNER')
  if(i==2)then
   f%rain=.01d0;f%sublimation=.001d0
  endif
  a=atmosphere39_forcing_t(5d6*dt,0d0,86400d0*dt,0d0,0d0,5.67d-8,0d0,15d0,.true.,.true.,'MANUFACTURED_E51_OWNER')
  stage=-1;call preview_partial51(context,state,f,a,k,proposal,status)
  if(status/=PS51_OK)error stop 'OWNER51_PREVIEW'
  call inspect_partial_phase51(proposal,code,phase,active,contact,qa,calls)
  caloric=open_water33_state_t(pure_water31_state_t(state%liquid,real(state%phase_mass-real(state%liquid,real128),real64),0d0),.true.)
  call phase_observe(p,caloric,active,phase,calls)
  volume=phase%liquid_export/10d0
  r%water0=state%water;r%temperature0=state%temperature;r%water1=state%water
  r%water1(1)=state%water(1)+volume/r%dz(1);r%water_face=[volume,0d0,0d0]
  r%gas_in=max(-r%dz*(r%water1-r%water0),0d0);r%gas_out=max(r%dz*(r%water1-r%water0),0d0)
  call encode_partial51(context,state,before,status);if(status/=C51_OK)error stop 'OWNER51_BEFORE'
  if(i==2)then
   stage=1;call trial_partial51(context,state,r,f,a,k,state%clock,dt,direct,soil_observe,phase_observe)
   if(.not.direct%produced)error stop 'OWNER51_DIRECT'
   call encode_partial51(context,direct%candidate,reference,status);if(status/=C51_OK)error stop 'OWNER51_DIRECT_ENCODE'
   stage=2;bad_a=a;bad_a%shortwave_j_m2=1d9
   call trial_partial51(context,state,r,f,bad_a,k,state%clock,dt,bad,soil_observe,phase_observe)
   if(bad%produced.or.bad%status/=O51_PARENT.or.bad%parent_status/=PS51_PHASE.or.bad%phase_status/=OW33_THERMAL) &
    error stop 'OWNER51_REAL_CALORIC_REFUSAL_REQUIRED'
   if(bad%candidate%ready.or.allocated(bad%candidate%water).or.bad%candidate%phase_mass/=0)error stop 'OWNER51_PARTIAL_REFUSAL'
   call encode_partial51(context,bad%candidate,discard,status)
   if(status==C51_OK.or.size(discard)/=0)error stop 'OWNER51_REFUSED_ENCODABLE'
   stage=4;bad_f=f;bad_f%heat=ieee_value(0d0,ieee_quiet_nan)
   call trial_partial51(context,state,r,bad_f,a,k,state%clock,dt,nonfinite,soil_observe,phase_observe)
   if(nonfinite%produced.or.nonfinite%status/=O51_PARENT.or.nonfinite%parent_status/=PS51_INPUT.or.nonfinite%phase_calls/=0) &
    error stop 'OWNER51_NONFINITE_REFUSAL'
   call encode_partial51(context,state,after,status)
   if(status/=C51_OK.or.size(before)/=size(after))error stop 'OWNER51_REFUSAL_CHANGED_SHAPE'
   if(any(before/=after))error stop 'OWNER51_ACCEPTED_PREFIX_MUTATION'
   call store('REFUSAL-BEFORE.bin',before);call store('REFUSAL-AFTER.bin',after)
   stage=3
  else
   stage=0
  endif
  call trial_partial51(context,state,r,f,a,k,state%clock,dt,trial,soil_observe,phase_observe)
  if(.not.trial%produced)then
   write(*,'(a,4(1x,i0))')'OWNER51_REFUSAL',i,trial%status,trial%parent_status,trial%phase_status
   error stop 'OWNER51_VALID_TRIAL_REFUSED'
  endif
  call encode_partial51(context,trial%candidate,words,status);if(status/=C51_OK)error stop 'OWNER51_CANDIDATE_ENCODE'
  if(i==2)then
   if(size(words)/=size(reference))error stop 'OWNER51_RETRY_SIZE'
   if(any(words/=reference))error stop 'OWNER51_DIRECT_RETRY_WITHOUT_RESTORE_CHANGED'
   call store('DIRECT-STEP2.bin',reference);call store('RETRY-STEP2.bin',words)
  endif
  write(*,'(a,2(1x,i0),6(1x,es52.35e4))')'OWNER51_ACCEPT',i,trial%status,trial%interval_energy,trial%origin_energy, &
   trial%origin_mass,trial%exterior_energy,trial%exterior_mass,trial%candidate%phase_mass
  state=trial%candidate;write(path,'(a,i0,a)')'STATE-',i,'.bin';call store(trim(path),words)
  if(i==1.and.trim(mode)/='cold')call store('checkpoint.bin',words)
 enddo
 call encode_partial51(context,state,before,status);if(status/=C51_OK)error stop 'OWNER51_FINAL_ENCODE'
 do j=1,15
  mutant=before
  select case(j)
  case(1);mutant(1)=0
  case(2);mutant(2)=2
  case(3);mutant(3)=3
  case(4);mutant(4)=2
  case(5);mutant(5)=0
  case(6);mutant(13)=-1
  case(7);mutant(14)=transfer(ieee_value(0d0,ieee_quiet_nan),0_int64)
  case(8);mutant(15)=0
  case(9);mutant(16:17)=transfer(0._real128,[0_int64],2)
  case(10);mutant(18:19)=transfer(0._real128,[0_int64],2)
  case(11);mutant(26)=0
  case(12);mutant(27)=3
  case(13);mutant(28)=transfer(-1d0,0_int64)
  case(14);mutant=before(:size(before)-1)
  case(15);mutant=[before,0_int64]
  end select
  sentinel=state;call decode_partial51(context,mutant,sentinel,status)
  if(status==C51_OK)error stop 'OWNER51_MALFORMED_IMPORT_ACCEPTED'
  call encode_partial51(context,sentinel,after,code)
  if(code/=C51_OK.or.size(before)/=size(after))error stop 'OWNER51_IMPORT_CHANGED_SHAPE'
  if(any(before/=after))error stop 'OWNER51_IMPORT_MUTATED_SENTINEL'
  write(path,'(a,i0,a)')'NEGATIVE-',j,'.bin';call store(trim(path),mutant)
  write(*,'(a,2(1x,i0))')'NATIVE51_REFUSAL',j,status
 enddo
 close(parents);close(phase_log)
 write(*,'(a)')'OWNER51_PRIMARY_MASS_REFUSAL_RETRY_AND_TYPED_IMPORT_CONTROLS_EXECUTED_NOT_INDEPENDENTLY_QUALIFIED'
 contains
 subroutine fixture()
  integer::i,code
  allocate(r%material(2))
  do i=1,2
   call initialize_linear_mixture_sensible_storage_parameters(theta_sat=.45d0,solid_heat_capacity_j_cm3_k=1.4d0, &
    liquid_heat_capacity_j_cm3_k=4.18d0,gas_heat_capacity_j_cm3_k=.001212d0,reference_temperature_c=0d0,parameters=r%material(i),status=code)
   if(code/=0)error stop 'OWNER51_MATERIAL'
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
  write(*,'(a,3(1x,i0))')'SOIL51_OWNER',i,stage,soil_serial
 end subroutine
 subroutine phase_observe(properties,prior,active,phase,calls)
  type(pure_water31_properties_t),intent(in)::properties
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::active
  type(open_water33_result_t),intent(in)::phase
  integer,intent(in)::calls
  serial=serial+1;write(path,'(a,i0,a)')'PHASE-',serial,'.bin';call save(trim(path),phase)
  write(phase_log,'(a,5(1x,i0))')'PHASE51_OWNER',i,stage,serial,calls,phase%status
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
  inquire(file=path,size=n);if(mod(n,8)/=0.or.n<1.or.n>800000)error stop 'OWNER51_BAD_FILE_SIZE'
  allocate(body(n/8));open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end subroutine
end program
