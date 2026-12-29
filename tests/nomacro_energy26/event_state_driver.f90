program event_state26
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_canopy_state24
 implicit none
 type(canopy_export26_trial)::trial,saved,completed
 character(len=64)::mode
 character(len=:),allocatable::before,caller_before
 integer::status,unit,k,kind,refusals,witness,nbytes
 real(real64)::s0,seen,loss,final_stock,nan,a,b,c,d,e
 logical::reject
 refusals=0;nan=ieee_value(0d0,ieee_quiet_nan)
 call get_command_argument(1,mode);reject=index(trim(mode),'refuse')>0
 s0=.005d0;if(trim(mode)=='overflow')s0=1e308_real64
 if(trim(mode)/='unknown-policy')then
  call configure_export26(EXPORT26_LIQUID,status);call ok(status)
 endif
 call configure_state24([0d0,80d0],18d0,status);call ok(status)
 call observe_inventory24(1d0,.025d0,s0,s0,0d0,0d0,0d0,max(.007d0,s0),status);call ok(status)
 call commit_inventory24(1d0,.025d0,18d0,status);call ok(status)
 call snapshot('INITIAL_OWNER.bin');write(*,'(a,i0)')'OWNER_BYTES26 ',len(owner_bytes())
 kind=EXPORT26_CAPACITY;seen=.0035d0;loss=.0015d0;final_stock=seen
 if(index(trim(mode),'harvest')>0)then
  kind=EXPORT26_HARVEST;seen=s0;loss=s0;final_stock=0d0
  if(index(trim(mode),'combined')>0)seen=.0035d0
 endif
 if(trim(mode)=='zero')then
  seen=s0;loss=0d0;final_stock=s0
 endif
 if(trim(mode)=='overflow')then
  before=owner_bytes();caller_before=trial_bytes(trial)
  call prepare_export26(2d0,kind,s0,0d0,trial,status)
  call refused(status,E26_EXPORT,before)
  if(trial_bytes(trial)/=caller_before)error stop 'overflow mutated caller result'
  call snapshot('FINAL_OWNER.bin');write(*,'(a)')'EVENT26_COMPONENT_PASS overflow';stop
 endif
 if(trim(mode)=='unknown-policy')then
  before=owner_bytes();caller_before=trial_bytes(trial)
  call prepare_export26(2d0,kind,loss,seen,trial,status);call refused(status,E26_EXPORT,before)
  if(trial_bytes(trial)/=caller_before)error stop 'unknown policy mutated caller result'
  call configure_export26(0,status);call refused(status,E26_EXPORT,before)
  call configure_export26(EXPORT26_LIQUID,status);call ok(status)
 endif
 if(trim(mode)=='pending-heat')then
  call observe_inventory24(1.5d0,.025d0,s0,s0,0d0,0d0,0d0,.007d0,status);call ok(status)
  before=owner_bytes();caller_before=trial_bytes(trial)
  call prepare_export26(2d0,kind,loss,seen,trial,status);call refused(status,E26_EXPORT,before)
  if(trial_bytes(trial)/=caller_before)error stop 'pending heat mutated caller result'
  call commit_inventory24(1.5d0,.025d0,18d0,status);call ok(status)
 endif
 if(reject)then
  do k=1,7
   before=owner_bytes();caller_before=trial_bytes(trial)
   select case(k)
   case(1);call prepare_export26(nan,kind,loss,seen,trial,status)
   case(2);call prepare_export26(2d0,0,loss,seen,trial,status)
   case(3);call prepare_export26(2d0,kind,-loss,seen,trial,status)
   case(4);call prepare_export26(2d0,kind,nan,seen,trial,status)
   case(5);call prepare_export26(2d0,kind,loss,nan,trial,status)
   case(6);call prepare_export26(2d0,kind,loss+.001d0,seen,trial,status)
   case(7);call prepare_export26(2d0,kind,loss,s0+.001d0,trial,status)
   end select
   call refused(status,E26_EXPORT,before)
   if(trial_bytes(trial)/=caller_before)error stop 'invalid prepare mutated caller result'
  enddo
 endif
 call prepare_export26(2d0,kind,loss,seen,trial,status);call ok(status);saved=trial
 if(trim(mode)=='cold'.or.trim(mode)=='stale')then
  call native_file('BEFORE_RESTORE.bin',.false.)
  call native_file('BEFORE_RESTORE.bin',.true.)
  before=owner_bytes();caller_before=trial_bytes(completed)
  call prepare_export26(2d0,kind,loss,seen,completed,status);call refused(status,E26_EXPORT,before)
  if(trial_bytes(completed)/=caller_before)error stop 'unbound native stock mutated caller'
  call bind_export_stock26(s0,.007d0,status);call ok(status)
  before=owner_bytes();call commit_export26(trial,final_stock,status);call refused(status,E26_EXPORT,before)
  call prepare_export26(2d0,kind,loss,seen,trial,status);call ok(status);saved=trial
 endif
 if(trim(mode)=='reconfigure')then
  call configure_state24([0d0,79d0],18d0,status);call ok(status)
  before=owner_bytes();call commit_export26(trial,final_stock,status);call refused(status,E26_EXPORT,before)
  call prepare_export26(2d0,kind,loss,seen,trial,status);call ok(status);saved=trial
 endif
 if(reject)then
  do k=1,7
   trial=saved;before=owner_bytes()
   select case(k)
   case(1);trial%generation=trial%generation+1
   case(2);trial%heat_sequence=trial%heat_sequence+1
   case(3);trial%heat=nan
   case(4);trial%temperature=trial%temperature+1d0
   case(5);trial%policy=0
   case(6);trial%epoch=trial%epoch+1
   case(7);trial%loss=trial%loss+.001d0
   end select
   if(saved%delayed)then
    call stage_export26(trial,status)
   else
    call commit_export26(trial,final_stock,status)
   endif
   call refused(status,E26_EXPORT,before)
  enddo
  trial=saved
 endif
 if(trial%delayed)then
  call stage_export26(trial,status);call ok(status)
  if(reject)then
   before=owner_bytes()
   call configure_state24([0d0,80d0],18d0,status);call refused(status,E24_STATE,before)
   call observe_inventory24(3d0,.025d0,s0,s0,0d0,0d0,0d0,.007d0,status);call refused(status,E24_STATE,before)
   call inventory24(1d0,.025d0,s0,a,b,c,d,e,witness,status);call refused(status,E24_STATE,before)
   call commit_inventory24(1d0,.025d0,18d0,status);call refused(status,E24_STATE,before)
   open(newunit=unit,status='scratch',access='stream',form='unformatted')
   call checkpoint_state24(unit,.false.,status);inquire(unit=unit,size=nbytes)
   if(nbytes/=0)error stop 'pending export wrote native temperature bytes'
   close(unit);call refused(status,E24_STATE,before)
   call configure_export26(EXPORT26_LIQUID,status);call refused(status,E26_EXPORT,before)
   call bind_export_stock26(s0,.007d0,status);call refused(status,E26_EXPORT,before)
   call stage_export26(trial,status);call refused(status,E26_EXPORT,before)
   caller_before=trial_bytes(completed)
   call finish_export26(3d0,0d0,completed,status);call refused(status,E26_EXPORT,before)
   call finish_export26(2d0,nan,completed,status);call refused(status,E26_EXPORT,before)
   call finish_export26(2d0,.001d0,completed,status);call refused(status,E26_EXPORT,before)
   if(trial_bytes(completed)/=caller_before)error stop 'invalid finish mutated caller result'
  endif
  call finish_export26(2d0,0d0,completed,status);call ok(status)
  if(trial_bytes(completed)/=trial_bytes(saved))error stop 'private staged candidate changed'
 else
  if(reject)then
   before=owner_bytes();call commit_export26(trial,nan,status);call refused(status,E26_EXPORT,before)
   call commit_export26(trial,final_stock+.001d0,status);call refused(status,E26_EXPORT,before)
  endif
  before=owner_bytes();call commit_export26(trial,final_stock,status);call ok(status);completed=trial
  if(loss==0d0.and.owner_bytes()/=before)error stop 'zero event changed owner'
 endif
 if(loss>0d0)then
  before=owner_bytes();caller_before=trial_bytes(completed)
  if(saved%delayed)then
   call finish_export26(2d0,0d0,completed,status)
  else
   call commit_export26(saved,final_stock,status)
  endif
  call refused(status,E26_EXPORT,before)
  if(trial_bytes(completed)/=caller_before)error stop 'duplicate event mutated caller result'
 endif
 call report(completed,final_stock)
 if(loss>0d0)then
  call observe_inventory24(3d0,.025d0,final_stock,final_stock,0d0,0d0,0d0,max(.007d0,final_stock),status);call ok(status)
  call commit_inventory24(3d0,.025d0,18d0,status);call ok(status)
 endif
 call native_file('FINAL_TEMPERATURE.bin',.false.)
 call snapshot('FINAL_OWNER.bin')
 write(*,'(a,a,1x,i0)')'EVENT26_COMPONENT_PASS ',trim(mode),refusals
contains
 subroutine ok(st)
  integer,intent(in)::st
  if(st/=0)then
   write(*,*)'UNEXPECTED_REFUSAL ',st;error stop 'expected valid state/event operation'
  endif
 end subroutine
 subroutine refused(st,expected,prior)
  integer,intent(in)::st,expected
  character(*),intent(in)::prior
  if(st/=expected)then
   write(*,*)'WRONG_REFUSAL ',st,expected;error stop 'wrong refusal status'
  endif
  if(owner_bytes()/=prior)error stop 'owner snapshot changed on refusal'
  refusals=refusals+1;write(*,'(a,i0,1x,i0)')'REFUSE26 ',refusals,st
 end subroutine
 function owner_bytes()result(bytes)
  character(len=:),allocatable::bytes
  integer::u,n
  open(newunit=u,status='scratch',access='stream',form='unformatted')
  call snapshot_export26(u);inquire(unit=u,size=n);allocate(character(len=n)::bytes)
  read(u,pos=1)bytes;close(u)
 end function
 function trial_bytes(t)result(bytes)
  type(canopy_export26_trial),intent(in)::t
  character(len=:),allocatable::bytes
  integer::u,n
  open(newunit=u,status='scratch',access='stream',form='unformatted')
  write(u)t%kind,t%policy,t%generation,t%heat_sequence,t%epoch,t%time,t%stock0,t%stock_seen,t%loss,t%temperature,t%heat,t%delayed
  inquire(unit=u,size=n);allocate(character(len=n)::bytes);read(u,pos=1)bytes;close(u)
 end function
 subroutine snapshot(name)
  character(*),intent(in)::name
  integer::u
  open(newunit=u,file=name,status='new',access='stream',form='unformatted')
  call snapshot_export26(u);close(u)
 end subroutine
 subroutine native_file(name,reading)
  character(*),intent(in)::name
  logical,intent(in)::reading
  integer::u,st
  if(reading)then
   open(newunit=u,file=name,status='old',access='stream',form='unformatted')
  else
   open(newunit=u,file=name,status='new',access='stream',form='unformatted')
  endif
  call checkpoint_state24(u,reading,st);close(u);call ok(st)
 end subroutine
 subroutine report(t,actual_stock)
  type(canopy_export26_trial),intent(in)::t
  real(real64),intent(in)::actual_stock
  real(real128)::r
  r=real(4.18d0,real128)*(real(actual_stock,real128)*real(t%temperature,real128)-real(t%stock0,real128)*real(t%temperature,real128))+real(t%heat,real128)
  write(*,'(a,1x,i0,1x,8(es26.17e3,1x))')'EXPORT26',t%kind,t%time,t%stock0,t%stock_seen,actual_stock,t%loss,t%temperature,t%heat,real(r,real64)
 end subroutine
end program
