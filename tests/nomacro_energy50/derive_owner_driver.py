"""One new three-interval manufactured caller and actual parent recorder."""
import hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];T=ROOT/'tests/nomacro_energy50'
component=(T/'driver.f90').read_text();old=subprocess.check_output(['git','show','87ae2ecb690497088b19fc9ff2b67ad4a9599ed4:tests/nomacro_energy49/owner_driver.f90'],cwd=ROOT).decode()
def unit(text,start):
 a=text.index(start);b=text.index(' end subroutine',a)+len(' end subroutine');return text[a:b]+'\n'
helpers=unit(component,' subroutine observe(')+unit(component,' subroutine fixture(')
for name in ['capture','persist','load_words','equal']:
 s=unit(old,' subroutine '+name+'(').replace('phase_bare49','phase_storage50').replace('C49','C50');helpers+=s
head='''! Three new persistent-phase intervals, actual physical refusal, full cold words.
program persistent_phase50_owner_driver
 use iso_fortran_env,only:int64,real64,real128
 use mod_phase_storage_owner50
 use mod_phase_storage50_codec
 use mod_phase_cache50_codec
 use mod_persistent_phase_soil50
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 use mod_open_phase43_observer,only:save,save_initial=>initial_packet
 implicit none
 type(phase_storage50_context_t)::c
 type(phase_storage50_state_t)::accepted,seed,final,invalid
 type(phase_storage50_trial_t)::trial,bad
 type(phase_storage50_policy_t)::boundary
 type(soil_energy08_request_t)::r,q
 type(pure_water31_properties_t)::p
 type(open_water33_state_t)::s
 type(open_water33_forcing_t)::of
 type(atmosphere39_forcing_t)::a,active
 integer(int64),allocatable::before(:),after(:),words(:),direct(:),mutant(:),canonical(:)
 integer::status,index=0,u,j,first,step,soil_unit,role_unit,forcing_unit,ordinal=0,phase_serial=0
 character(128)::filename
 character(64)::mode,identity
 call get_command_argument(1,mode);call get_command_argument(2,identity)
 if(len_trim(identity)/=64)error stop 'ACTUAL_BOUND_IDENTITY_REQUIRED'
 call fixture(0,r)
 p=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'LABELLED_CONTROL_NOT_HISTORICAL')
 s=open_water33_state_t(pure_water31_state_t(0d0,10d0,-.5d0),.true.)
 boundary=phase_storage50_policy_t(.true.,PS50_NO_LIQUID_EXPORT,'LABELLED_PERSISTENT_PHASE50')
 a=atmosphere39_forcing_t(18000d0,25920d0,86.4d0,.15d0,.98d0,5.67d-8,432d0,15d0,.true.,.true.,'PERSISTENT_PHASE50_NOT_HISTORICAL')
 of=open_water33_forcing_t(0d0,0d0,-5d0,15d0,0d0,0d0,7d0/93d0,.true.,.true.,.true.,'PERSISTENT_PHASE50_NOT_HISTORICAL')
 call create_phase_storage50(r,p,boundary,identity,c,status)
 if(status/=O50_OK)error stop 'PERSISTENT_CONTEXT_REFUSED'
 if(trim(mode)=='final-cold')then
  call load_words('STATE3.bin',words)
  call decode_phase_storage50(c,words,.003d0,final,status)
  if(status/=C50_OK)error stop 'FRESH_FINAL_PERSISTENT_COLD_REFUSED'
  call capture(final,canonical);call equal(words,canonical,'FRESH_FINAL_PERSISTENT_WORDS')
  call persist('FRESH_FINAL.bin',canonical)
  write(*,*)'PERSISTENT50_FRESH_FINAL_CODEC_ONLY_PASS';stop
 endif
 open(newunit=soil_unit,file='SOIL_PARENT.txt',status='new',action='write')
 open(newunit=role_unit,file='PARENT_ROLES.txt',status='new',action='write')
 open(newunit=forcing_unit,file='OPEN_FORCING.txt',status='new',action='write')
 if(trim(mode)=='resume')then
  call load_words('STATE1.bin',words)
  call decode_phase_storage50(c,words,.001d0,accepted,status)
  if(status/=C50_OK)error stop 'FRESH_PERSISTENT_PHASE_COLD_REFUSED'
  call capture(accepted,canonical);call equal(words,canonical,'COLD_IMPORT_WORDS')
  call persist('COLD_IMPORT.bin',canonical);first=2
 else
  if(trim(mode)/='continuous')error stop 'UNKNOWN_PERSISTENT_MODE'
  call seed_phase_storage50(c,r,s,0d0,seed,status)
  if(status/=O50_OK)error stop 'PERSISTENT_SEED_REFUSED'
  accepted=seed;call capture(seed,words);call persist('SEED.bin',words);first=1
 endif
 do step=first,3
  q=r;q%water0=accepted%water;q%water1=accepted%water;q%temperature0=accepted%temperature
  index=step;if(step==3)index=5
  active=a;call execute(q,active,trial)
  if(.not.trial%produced)error stop 'PERSISTENT_VALID_STEP_REFUSED'
  call capture(trial%candidate,words)
  if(step==2.and.trim(mode)=='continuous')then
   direct=words;call capture(accepted,before)
   index=3;active=a;active%shortwave_j_m2=10000000d0;call execute(q,active,bad)
   if(bad%status/=O50_PARENT.or.bad%produced.or.bad%parent_calls<1)error stop 'REAL_PERSISTENT_PARENT_REFUSAL_REQUIRED'
   if(bad%candidate%ready.or.allocated(bad%candidate%water).or.allocated(bad%candidate%temperature))error stop 'REFUSAL_PARTIAL_OWNER'
   if(any([bad%candidate%energy_origin,bad%candidate%energy_exterior,bad%candidate%water_origin,bad%candidate%water_exterior]/=0))error stop 'REFUSAL_PARTIAL_PREFIX'
   call capture(accepted,after);call equal(before,after,'PHYSICAL_REFUSAL_CHANGED_ACCEPTED_WORDS')
   call persist('AFTER_REFUSAL.bin',after)
   index=4;active=a;call execute(q,active,trial)
   if(.not.trial%produced)error stop 'PERSISTENT_VALID_RETRY_REFUSED'
   call capture(trial%candidate,words);call equal(direct,words,'PERSISTENT_DIRECT_RETRY_FULL_WORDS')
  endif
  accepted=trial%candidate;write(filename,'(a,i0,a)')'STATE',step,'.bin';call persist(trim(filename),words)
 enddo
 close(soil_unit);close(role_unit);close(forcing_unit)
 call decode_phase_storage50(c,words,.003d0,final,status)
 if(status/=C50_OK)error stop 'FINAL_PERSISTENT_COLD_REFUSED'
 call capture(final,canonical);call equal(words,canonical,'FINAL_PERSISTENT_WORDS')
 call persist('FINAL_ROUNDTRIP.bin',canonical)
 if(trim(mode)=='continuous')then
  do j=1,19
   mutant=words
   select case(j)
   case(1);mutant(1)=0
   case(2);mutant(2)=2
   case(3);mutant(3)=3
   case(4);mutant(4)=2
   case(5);mutant(5)=1
   case(6);mutant(6)=0
   case(7);mutant(14)=-1
   case(8);mutant(15)=0
   case(9);mutant(16)=1
   case(10);mutant(17)=0
   case(11);mutant(18)=0
   case(12);mutant(19)=0
   case(13);mutant(20)=3
   case(14);mutant(21)=int(z'7ff8000000000000',int64)
   case(15);mutant=words(:size(words)-1)
   case(16);mutant=[words,0_int64]
   case(17);mutant(34)=0
   case(18);mutant(35:36)=transfer(0._real128,[0_int64],2)
   case(19);mutant(55)=0
   end select
   call decode_phase_storage50(c,mutant,.003d0,invalid,status)
   write(*,*)'CODEC_NEGATIVE',j,status
   if(status==C50_OK.or.invalid%ready.or.allocated(invalid%water))error stop 'TYPED_PERSISTENT_CODEC_MUTANT_PUBLISHED_STATE'
  enddo
 endif
 write(*,*)'PERSISTENT50_LOCAL_COMPOSITION_PASS_BOUNDED_NOT_GLOBAL'
contains
 subroutine execute(request,forcing,t)
  type(soil_energy08_request_t),intent(in)::request
  type(atmosphere39_forcing_t),intent(in)::forcing
  type(phase_storage50_trial_t),intent(out)::t
  integer(int64),allocatable::prior_words(:),after_words(:),candidate_words(:),cache_words(:)
  integer::code
  character(128)::path
  call capture(accepted,prior_words);write(path,'(a,i0,a)')'PRIOR-',index,'.bin';call persist(trim(path),prior_words)
  call trial_storage50(c,accepted,request,of,forcing,1d-5,accepted%clock,.001d0,t,observe)
  call capture(accepted,after_words);call equal(prior_words,after_words,'TRIAL_MUTATED_ACCEPTED_STATE')
  write(*,'(a,6(1x,i0),1x,l1,2(1x,es26.17e3))')'OWNER50_CALL',index,step,t%status,t%parent_status,t%physical_parent_status,t%parent_calls,t%produced,accepted%clock,.001d0
  call write_energy08_request(6,request)
  if(t%produced)then
   write(*,'(a,5(1x,es52.35e4))')'OWNED_BUDGET',t%interval_energy,t%origin_energy,t%origin_water,t%exterior_energy,t%exterior_water
   call write_energy08_result(6,t%candidate%last_phase%soil)
   call capture(t%candidate,candidate_words);write(path,'(a,i0,a)')'CANDIDATE-',index,'.bin';call persist(trim(path),candidate_words)
   call encode_phase_cache50(t%candidate%last_phase,2,cache_words,code)
   if(code/=PC50_OK)error stop 'ACTUAL_PERSISTENT_CACHE_REFUSED'
   write(path,'(a,i0,a)')'CACHE-',index,'.bin';call persist(trim(path),cache_words)
   write(path,'(a,i0,a)')'PHASE-',index,'.bin';call save(trim(path),t%candidate%last_phase%phase)
  endif
 end subroutine
'''
s=head+helpers+'end program\n';(T/'owner_driver.f90').write_text(s)
(T/'OWNER_DRIVER_DERIVATION_V1.json').write_text(json.dumps(dict(schema='SWAP5_ENERGY50_PROSPECTIVE_THREE_PHASE_INTERVAL_CALLER_V1',actual_source_before_generation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),new_control_body=True,unchanged_helpers_from_component=['observe','fixture'],unchanged_primitive_helpers_from_accepted49=['capture','persist','load_words','equal'],helper_source_sha256=hashlib.sha256(component.encode()).hexdigest(),caller_sha256=hashlib.sha256(s.encode()).hexdigest(),actual_call_roles={1:'first accepted phase',2:'direct second accepted phase',3:'genuine excessive-heat refusal after first acceptance',4:'valid second phase retry without owned restore',5:'third accepted phase'},inherited_initial_open_record_filenames_are_only_new_local_container_labels=True,compiler_executions=0,model_executions=0),indent=2)+chr(10));print('new multi-interval owner caller fixed before compile/execution')
