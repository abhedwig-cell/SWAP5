! Qualification observer, linked to the ACTUAL original application owner objects.
! The zero-stock transaction below tests process ownership, not a water solve.
! Missing accounting is an injected invalid receipt after real owner execution.
module private_owner_probe10
 use iso_fortran_env,only:int8,int64,real64
 use mod_transaction_reference
 use private_process_state10
 use variables,only:qrot
 implicit none
 type,extends(transaction_state_t)::probe_state_t
  integer::ticket=0
 contains
  procedure::clone=>clone_state
 end type
 type,extends(transaction_attempt_context_t)::owner_context_t
  integer(int8),allocatable::bytes(:)
  real(real64),allocatable::public_qrot(:)
 end type
 type,extends(transaction_model_t)::owner_model_t
  logical::refuse=.false.
 contains
  procedure::advance=>advance_owner
  procedure::storage=>storage_owner
  procedure::temporal_error=>temporal_owner
  procedure::storage_accounting_status=>accounting_owner
  procedure::capture_attempt_context=>capture_owner
  procedure::restore_attempt_context=>restore_owner
 end type
contains
 subroutine clone_state(self,copy)
 class(probe_state_t),intent(in)::self
 class(transaction_state_t),allocatable,intent(out)::copy
 allocate(copy,source=self)
 end subroutine
 subroutine image(bytes)
 integer(int8),allocatable,intent(out)::bytes(:)
 integer::u,n
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call private_write(u)
 inquire(unit=u,size=n);allocate(bytes(n));read(u,pos=1)bytes;close(u)
 end subroutine
 subroutine save_image(name)
 character(*),intent(in)::name
 integer::u
 integer(int8),allocatable::bytes(:)
 call image(bytes)
 open(newunit=u,file=name,status='new',access='stream',form='unformatted')
 write(u)bytes;close(u)
 end subroutine
 subroutine actual_owners()
 use MOD_wofost,only:assimilation
 use MOD_cropdevelopment,only:cropdevelopment
 use MOD_rootextraction,only:RootExtraction
 use MOD_SoilTemperature,only:SoilTemperature
 use plant_interface,only:fl_cropemergence,croptype,icrop
 use MOD_swap_base,only:swcrop,swhea,swcropsnm,swcalt
 use variables,only:daynr
 integer::forcing_day
 if(swcropsnm/=0)error stop 'Nutrient process is a distinct owner outside this fixture'
 if(swcrop==1.and.fl_cropemergence)then
  if(croptype(icrop)==2)call assimilation()
  call cropdevelopment(3)
 end if
 if(swcrop==1)call RootExtraction(2)
 if(swhea>0)then
  ! Analytic heat has no integral memory beyond its parameters and profile.
  ! Evaluate the real next-day forcing so refusal must restore an actually
  ! changed temperature profile, then immediately return the forcing cursor.
  forcing_day=daynr
  if(swcalt==1)daynr=daynr+1
  call SoilTemperature(2)
  daynr=forcing_day
 end if
 end subroutine
 subroutine advance_owner(self,state,t0,t1,outcome)
 class(owner_model_t),intent(inout)::self
 class(transaction_state_t),intent(inout)::state
 real(real64),intent(in)::t0,t1
 type(trial_outcome_t),intent(out)::outcome
 call actual_owners()
 select type(state)
 type is(probe_state_t)
  state%ticket=state%ticket+1
 end select
 outcome=trial_outcome_t()
 outcome%solver_ok=.true.
 outcome%mass_in=0d0;outcome%mass_out=0d0
 outcome%mass_accounting_complete=.not.self%refuse
 outcome%missing_mass_contribution_mask=merge(TX_MASS_MISSING_UNSPECIFIED,TX_MASS_MISSING_NONE,self%refuse)
 outcome%temporal_certificate_available=.true.
 outcome%temporal_indicator=0d0
 end subroutine
 function storage_owner(self,state)result(value)
 class(owner_model_t),intent(in)::self
 class(transaction_state_t),intent(in)::state
 real(real64)::value
 value=0d0
 end function
 subroutine accounting_owner(self,state,complete,missing_mask)
 class(owner_model_t),intent(in)::self
 class(transaction_state_t),intent(in)::state
 logical,intent(out)::complete
 integer(int64),intent(out)::missing_mask
 complete=.true.;missing_mask=TX_MASS_MISSING_NONE
 end subroutine
 function temporal_owner(self,full_state,half_state)result(value)
 class(owner_model_t),intent(in)::self
 class(transaction_state_t),intent(in)::full_state,half_state
 real(real64)::value
 value=0d0
 end function
 subroutine capture_owner(self,context)
 class(owner_model_t),intent(inout)::self
 class(transaction_attempt_context_t),allocatable,intent(out)::context
 allocate(owner_context_t::context)
 select type(context)
 type is(owner_context_t)
  call image(context%bytes);context%public_qrot=qrot
 end select
 end subroutine
 subroutine restore_owner(self,context)
 class(owner_model_t),intent(inout)::self
 class(transaction_attempt_context_t),intent(in)::context
 integer::u
 logical::ok
 select type(context)
 type is(owner_context_t)
  open(newunit=u,status='scratch',access='stream',form='unformatted')
  write(u)context%bytes;rewind(u);call private_read(u,ok);close(u)
  if(.not.ok)error stop 'Valid original owner context refused'
  call private_apply();qrot=context%public_qrot
 class default
  error stop 'Foreign private owner context'
 end select
 end subroutine
 subroutine run_owner_probe10()
 use MOD_SoilTemperature,only:tsoil
 use MOD_wofost,only:s_act
 use plant_interface,only:fl_cropemergence,lai,rd,sw_drought
 use MOD_re_global,only:qrosum
 type(owner_model_t)::model
 type(transaction_policy_t)::policy
 type(transaction_result_t)::result
 class(transaction_state_t),allocatable::state
 integer(int8),allocatable::origin(:),restored(:),mutated(:)
 real(real64),allocatable::original_qrot(:)
 character(16)::mode
 integer::u,n
 logical::ok
 call get_environment_variable('PVT10_MODE',mode)
 print *,'PVT10_ACTIVE',fl_cropemergence,lai,rd,sw_drought,s_act%wlv,s_act%ilv,qrosum,sum(tsoil)
 if(.not.fl_cropemergence.or.lai<=0d0.or.s_act%wlv<=0d0)error stop 'Private probe requires actual active biomass'
 call image(origin);original_qrot=qrot;call save_image('owner-origin.bin')
 if(trim(mode)/='direct')then
  call private_capture();call actual_owners();call image(mutated);call save_image('owner-mutated.bin')
  if(all(origin==mutated))error stop 'Actual owner calls did not mutate private state'
  call private_rollback();qrot=original_qrot;call image(restored)
  if(size(origin)/=size(restored))error stop 'Private rollback resized owner image'
  if(any(origin/=restored))error stop 'Private rollback changed complete owner image'
  call save_image('owner-rollback.bin')
  ! Stage a deliberately truncated input. No owner may publish an early section.
  open(newunit=u,status='scratch',access='stream',form='unformatted')
  n=size(origin)-31;write(u)origin(:n);rewind(u);call private_read(u,ok);close(u)
  if(ok)error stop 'Truncated private owner image accepted'
  call image(restored)
  if(any(origin/=restored))error stop 'Partial staged read changed accepted owners'
  print *,'PVT10_CAPTURE_ROLLBACK_AND_TRUNCATED_READ_EXACT',size(origin),count(origin/=mutated)
 end if
 allocate(probe_state_t::state)
 policy%max_retries=0;policy%temporal_mode=TX_TEMPORAL_MODEL_CERTIFICATE
 policy%mass_tolerance=1d-10
 if(trim(mode)/='direct')then
  model%refuse=.true.
  call execute_reference_interval(model,state,0d0,1d0,policy,result)
  if(result%status/=TX_STATUS_RETRY_EXHAUSTED.or.result%mass_rejections/=1.or.result%commits/=0) &
    error stop 'Existing engine did not execute missing-accounting refusal'
  call image(restored)
  if(any(origin/=restored))error stop 'Real rejected trial changed private owners'
  if(any(qrot/=original_qrot))error stop 'Rejected trial changed public root rates'
  call save_image('owner-after-engine-refusal.bin')
  print *,'PVT10_REAL_ENGINE_REFUSAL',result%mass_rejections,result%rollbacks
 end if
 model%refuse=.false.
 call execute_reference_interval(model,state,0d0,1d0,policy,result)
 if(result%status/=TX_STATUS_ACCEPTED.or.result%commits/=1)error stop 'Immediate valid owner retry failed'
 call save_image('owner-end.bin')
 open(newunit=u,file='owner-public-qrot.bin',status='new',access='stream',form='unformatted')
 write(u)qrot;close(u)
 print *,'PVT10_VALID_ORIGINAL_OWNER_CONTINUATION',size(origin),result%commits
 if(trim(mode)/='direct')then
  call poison_owner_heaps10(1);call image(origin);call save_image('owner-heap-seed.bin')
  call private_capture();call poison_owner_heaps10(2);call image(mutated);call save_image('owner-heap-mutated.bin')
  if(size(origin)==size(mutated))error stop 'Heap control did not change allocation shapes/status'
  call private_rollback();call image(restored)
  if(size(origin)/=size(restored))error stop 'Heap rollback changed allocation shape/status'
  if(any(origin/=restored))error stop 'Heap rollback changed values or nonunit lower bounds'
  call save_image('owner-heap-rollback.bin')
 else
  open(newunit=u,file='../retry/owner-heap-seed.bin',status='old',access='stream',form='unformatted')
  call private_read(u,ok);close(u)
  if(.not.ok)error stop 'Independent cold heap image refused'
  call private_apply();call save_image('owner-heap-cold.bin')
 end if
 print *,'PVT10_ALL_DECLARED_HEAP_BOUNDS_STATUS_VALUES_PASS'
 stop 'PVT10_OBSERVER_COMPLETE'
 end subroutine
end module
