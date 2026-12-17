! IO-only clone instrumentation. Never imported by production source.
module mod_bare05_profile_observer
 use iso_fortran_env,only:int64,real64
 implicit none
 private
 public::profile_scope_t,begin_profile,print_bare05_profile,note_geometry_memo
 integer,parameter::n=19,limit=512
 integer,save::depth=0,local_depth=0,eval_depth=0
 integer,save::slot(limit)=0,context(limit)=0
 integer(int64),save::started(limit)=0,child(limit)=0,calls(n)=0,total(n)=0,self(n)=0,outside(n)=0
 integer(int64),save::local_union=0,eval_union=0,outer_local=0,outer_eval=0,memo(3,3,2)=0
 logical,save::is_outside(limit)=.false.
 type profile_scope_t
  integer::frame=0
 contains
  final::end_profile
 end type
contains
 subroutine begin_profile(scope,kind,caller_context)
  type(profile_scope_t),intent(inout)::scope
  integer,intent(in)::kind
  integer,optional,intent(in)::caller_context
  integer(int64)::now
  if(depth>=limit.or.scope%frame/=0)error stop 'IO profiler stack entry'
  call system_clock(now)
  if(kind==19)then
   if(local_depth==0)outer_local=now
   local_depth=local_depth+1
  endif
  depth=depth+1;scope%frame=depth;slot(depth)=kind
  started(depth)=now;child(depth)=0;context(depth)=0
  if(present(caller_context))context(depth)=caller_context
  is_outside(depth)=local_depth>0.and.eval_depth==0.and.kind/=12
  calls(kind)=calls(kind)+1
  if(kind==12)then
   if(eval_depth==0)outer_eval=now
   eval_depth=eval_depth+1
  endif
 end subroutine
 subroutine end_profile(scope)
  type(profile_scope_t),intent(inout)::scope
  integer::k
  integer(int64)::now,elapsed,own
  if(scope%frame==0)return
  if(scope%frame/=depth)error stop 'IO profiler stack exit'
  call system_clock(now);k=slot(depth);elapsed=now-started(depth);own=max(0_int64,elapsed-child(depth))
  total(k)=total(k)+elapsed;self(k)=self(k)+own
  if(is_outside(depth))outside(k)=outside(k)+own
  if(k==12)then
   eval_depth=eval_depth-1
   if(eval_depth==0.and.local_depth>0)eval_union=eval_union+now-outer_eval
  endif
  if(k==19)then
   local_depth=local_depth-1
   if(local_depth==0)local_union=local_union+now-outer_local
  endif
  depth=depth-1
  if(depth>0)child(depth)=child(depth)+elapsed
  scope%frame=0
 end subroutine
 subroutine note_geometry_memo(hit)
  logical,intent(in)::hit
  integer::i,c,r
  c=0;r=1
  do i=depth,1,-1
   if(slot(i)==18)r=2
   if(slot(i)==5)r=3
   if(slot(i)==19)then
    c=context(i);exit
   endif
  enddo
  if(c>=1.and.c<=3)memo(c,r,merge(1,2,hit))=memo(c,r,merge(1,2,hit))+1
 end subroutine
 subroutine print_bare05_profile()
  character(32),parameter::names(n)=[character(32)::'geometry_memo','geometry_native_prepare','ground_context', &
   'material_factory','FULL_point_certificate','boundary_Pond_stage','native_Pond_trial','FULL_E13', &
   'Shared_trial_recursive','ground_wrapper','pool_impl','native_evaluate','unused13', &
   'sampled_segment_prepare','unused15','ground_seed','bare_Pond_interface','CURRENT_point_inspector','LOCAL_recursive']
  integer::k,c,r
  integer(int64)::rate
  call system_clock(count_rate=rate)
  if(depth/=0.or.local_depth/=0.or.eval_depth/=0)error stop 'IO profiler active at day output'
  write(*,*)'BARE05_PROFILE_UNION_LOCAL_EVAL_OUTSIDE',real(local_union,real64)/rate,real(eval_union,real64)/rate, &
   real(local_union-eval_union,real64)/rate
  write(*,*)'BARE05_PROFILE names calls inclusive_s self_s SELF_LOCAL_OUTSIDE_EVALUATE_s; inclusive nested OVERLAP'
  do k=1,n
   if(calls(k)>0)write(*,*)'BARE05_STAGE',trim(names(k)),calls(k),real(total(k),real64)/rate, &
    real(self(k),real64)/rate,real(outside(k),real64)/rate
  enddo
  write(*,*)'BARE05_MEMO context1initial2actual3proposal role1trial2inspector3certificate hits misses'
  do c=1,3
   do r=1,3
    if(sum(memo(c,r,:))>0)write(*,*)'BARE05_MEMO',c,r,memo(c,r,:)
   enddo
  enddo
  flush(6)
 end subroutine
end module
