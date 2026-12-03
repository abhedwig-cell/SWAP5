program science03_arrival15_policy_guards
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite,ieee_value,ieee_quiet_nan
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_material_codec,only:decode_macropore_material_words,encode_macropore_material_words
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_material_age_cache,only:material_age_cache_build_t
  use mod_macropore_arrival_source
  implicit none
  type(macropore_continuation_state_t)::owner,wrong
  type(macropore_history_reference_config_t)::ref,changed
  type(grown_arrival_context_t)::bound,exact,old,explicit_false,failed
  type(material_age_cache_build_t)::built
  type(arrival_source_result_t)::result,default_result,false_result
  integer(int64),allocatable::words(:),after(:)
  integer::bytes,u,i,ns,nq,case_id,limit
  logical::ok,boxed
  real(real64)::coeff(42),day,wet,dt,speed,A,alpha,Dcoef,mean_lower,pending_clock_upper,uniform_mean_error,rate_error
  real(real64)::midpoint,error,saved(9)
  real(real64),allocatable::flux_nodes(:),flux_weights(:)
  character(2048)::path
  call get_command_argument(1,path)
  open(newunit=u,file=trim(path),status='old',action='read');read(u,*)coeff;read(u,*)ns
  allocate(ref%source_nodes(ns),ref%source_weights(ns))
  do i=1,ns
    read(u,*)ref%source_nodes(i),ref%source_weights(i)
  enddo
  read(u,*)nq;allocate(flux_nodes(nq),flux_weights(nq))
  do i=1,nq
    read(u,*)flux_nodes(i),flux_weights(i)
  enddo
  close(u)
  ref%physics_identity=1001;ref%source_rule_identity=1002+ns
  ref%height_cm=[1d0,1d0];ref%diameter_cm=[10d0,10d0];ref%theta_s=[.405d0,.405d0];ref%theta_r=[.055d0,.055d0]
  ref%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  ref%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  ref%nominal_wall_fraction=reshape([1d0,1d0],[1,2])
  call get_command_argument(2,path);inquire(file=trim(path),size=bytes)
  if(bytes<=0.or.mod(bytes,8)/=0.or.bytes>8*4194304)error stop 'component bytes'
  allocate(words(bytes/8));open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',action='read')
  read(u)words;close(u);call decode_macropore_material_words(words,owner,ok)
  call require(ok,'literal native owner')
  day=owner%material_history%accepted_day+2d0**(-21);wet=.80012801081349372d0
  call prepare_grown_arrival_context(owner,ref,1,day,bound,built,20000,bound_only=.true.)
  call require(built%valid.and.built%work_used==1466,'original exact roots constructor')
  call query(bound,owner,ref,day,20000);call require(.not.result%valid.and.result%work_used==1,'absent physical plan')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD absent-plan ',result%valid,result%work_used
  failed=bound;call complete_grown_arrival_context(failed,built,2,retain_exact_prefix=.true.)
  call require(.not.built%valid.and.built%status==2.and.built%work_used==3,'real plan budget refusal')
  call query(failed,owner,ref,day,20000);call require(.not.result%valid.and.result%work_used==1,'failed completion atomic')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD failed-completion ',result%valid,result%work_used
  failed=bound;call complete_grown_arrival_context(failed,built,-1,retain_exact_prefix=.true.)
  call require(.not.built%valid.and.built%work_used==0,'negative completion limit')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD negative-limit ',built%valid,built%work_used
  failed=bound;call complete_grown_arrival_context(failed,built,20001,retain_exact_prefix=.true.)
  call require(.not.built%valid.and.built%work_used==0,'oversized completion limit')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD oversized-limit ',built%valid,built%work_used
  failed=bound;call complete_grown_arrival_context(failed,built,0,retain_exact_prefix=.true.)
  call require(.not.built%valid.and.built%status==2.and.built%work_used==1,'zero completion limit')
  call query(failed,owner,ref,day,20000);call require(.not.result%valid.and.result%work_used==1,'zero completion atomic')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD zero-limit ',result%valid,result%work_used
  exact=bound;call complete_grown_arrival_context(exact,built,20000,retain_exact_prefix=.true.)
  call require(built%valid.and.built%work_used==3589,'all physical plans charged')
  call query(exact,owner,ref,day,20000);call require(result%valid,'exact physical source')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD exact ',result%valid,result%work_used,result%rate,result%rate_error
  old=bound;call complete_grown_arrival_context(old,built,20000)
  call require(built%valid.and.built%work_used==13832,'default compressed completion')
  call query(old,owner,ref,day,20000);call require(result%valid,'default source');default_result=result
  explicit_false=bound;call complete_grown_arrival_context(explicit_false,built,20000,retain_exact_prefix=.false.)
  call require(built%valid.and.built%work_used==13832,'explicitfalse compressed completion')
  call query(explicit_false,owner,ref,day,20000);false_result=result
  call require(false_result%valid.and.false_result%rate==default_result%rate.and. &
    false_result%rate_error==default_result%rate_error.and.false_result%work_used==default_result%work_used,'default false bytevalues')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD default-false-exact ',result%valid,result%work_used
  call query(exact,owner,ref,nearest(day,1d0),20000);call require(.not.result%valid,'wrong horizon')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD wrong-horizon ',result%valid,result%work_used
  changed=ref;changed%sorptivity_alpha(1)=nearest(changed%sorptivity_alpha(1),1d0)
  call query(exact,owner,changed,day,20000);call require(.not.result%valid,'changed reference config')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD changed-config ',result%valid,result%work_used
  wrong=owner;wrong%water_domain_cp(1,1)=nearest(wrong%water_domain_cp(1,1),1d0)
  call query(exact,wrong,ref,day,20000);call require(.not.result%valid,'changed accepted owner')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD changed-owner ',result%valid,result%work_used
  call query(exact,owner,ref,day,1);call require(.not.result%valid.and.result%status==2.and.result%work_used==2,'source budget')
  write(*,*)'ARRIVAL15_CONTEXT_GUARD source-budget ',result%valid,result%work_used
  call encode_macropore_material_words(owner,after,ok)
  call require(ok.and.size(after)==size(words),'original owner encode');call require(all(after==words),'native owner unchanged')
  call get_command_argument(3,path);open(newunit=u,file=trim(path),status='old',action='read');read(u,*)saved;close(u)
  do case_id=1,12
    dt=saved(1);speed=saved(2);Dcoef=saved(3);A=saved(4);alpha=saved(5);mean_lower=saved(6)
    pending_clock_upper=saved(7);uniform_mean_error=saved(8);rate_error=saved(9)
    limit=20000;result=arrival_source_result_t()
    select case(case_id)
    case(2);mean_lower=0
    case(3);pending_clock_upper=mean_lower/2
    case(4);uniform_mean_error=-1
    case(5);dt=0
    case(6);speed=-speed
    case(7);A=-A
    case(8);Dcoef=0
    case(9);alpha=.5d0
    case(10);pending_clock_upper=1d6
    case(11);mean_lower=ieee_value(mean_lower,ieee_quiet_nan)
    case(12);limit=1
    end select
    call enclose_whole_young(midpoint,error,boxed)
    if(case_id==1)then
      call require(boxed.and.midpoint>0.and.error>0,'positive helper')
    else
      call require(.not.boxed.and.midpoint==0.and.error==0,'helper atomic negative')
    endif
    if(case_id==12)call require(result%status==2.and.result%work_used==2,'helper work gate')
    write(*,*)'ARRIVAL15_HELPER_GUARD ',case_id,boxed,midpoint,error,result%work_used,result%status
  enddo
contains
  subroutine require(condition,label)
    logical,intent(in)::condition
    character(*),intent(in)::label
    if(.not.condition)then
      write(*,*)'GUARD_FAIL ',label
      error stop 1
    endif
  end subroutine
  subroutine query(ctx,state,cfg,t,cap)
    type(grown_arrival_context_t),intent(in)::ctx
    type(macropore_continuation_state_t),intent(in)::state
    type(macropore_history_reference_config_t),intent(in)::cfg
    real(real64),intent(in)::t
    integer,intent(in)::cap
    call evaluate_grown_arrival_front_source(state,cfg,1,t,wet,1d0,1.5d0,flux_nodes,flux_weights, &
      result,cap,ctx,past_excess_policy=ARRIVAL_SOURCE_TWO_SIDED)
  end subroutine
  logical function tick() result(ok)
    result%work_used=result%work_used+1;ok=result%work_used<=limit
    if(.not.ok)result%status=2
  end function
  ! HELPER_INSERT
end program
