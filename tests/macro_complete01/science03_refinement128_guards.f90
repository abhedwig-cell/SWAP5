module mod_refine128_certificate_harness
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite,ieee_value,ieee_quiet_nan
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t,macropore_history_reference_result_t
  use mod_macropore_growing_history_exchange,only:macropore_growing_exchange_result_t
  implicit none
contains
  subroutine probe(original,cfg,parameters,case_id,boundary_Dcoef,frame_indices)
    type(macropore_continuation_state_t),intent(in)::original
    type(macropore_history_reference_config_t),intent(in)::cfg
    real(real64),intent(in)::parameters(28)
    integer,intent(in)::case_id
    real(real64),intent(inout)::boundary_Dcoef
    integer,intent(in),optional::frame_indices(:)
    type(macropore_continuation_state_t)::candidate
    type(macropore_history_reference_config_t)::config
    type(macropore_history_reference_result_t)::clock
    type(macropore_growing_exchange_result_t)::result
    real(real64)::matrix_head_cm,macro_head_bottom_cm,now,oldwet,d,alpha,normal,gamma,A,Dcoef,Tcurrent
    real(real64)::cell_height,diam,C,smax,initial_S0,global_old_clock
    real(real128)::eps,geom
    integer::node,domain,first,last,scan_count,limit
    logical::global_old_ready,certified
    candidate=original;config=cfg;node=1;domain=1
    first=frame_indices(1);last=frame_indices(size(frame_indices));scan_count=size(frame_indices)
    matrix_head_cm=parameters(1);macro_head_bottom_cm=parameters(2);now=parameters(4);oldwet=parameters(5)
    d=parameters(8);alpha=parameters(9);normal=parameters(10);gamma=parameters(11);A=parameters(12);Dcoef=parameters(13)
    Tcurrent=parameters(15);cell_height=parameters(21);diam=parameters(22);C=parameters(23);smax=parameters(28)
    initial_S0=smax*((config%theta_s(node)-candidate%material_history%frames(first)%theta_begin)/normal)**alpha
    clock%error_allowance=1d-15;result=macropore_growing_exchange_result_t();result%old_darcy_margin=-1
    global_old_ready=.false.;global_old_clock=0;limit=20000
    select case(case_id)
    case(2)
      candidate%material_history%frames(first)%wet_upper_begin_cm(1)= &
        candidate%material_history%frames(first)%wet_upper_begin_cm(1)-1d-5
    case(3);clock%error_allowance=-1
    case(4);clock%error_allowance=3d-15
    case(5);Dcoef=Dcoef*1d-5
    case(6);alpha=0
    case(7);now=candidate%material_history%frames(frame_indices(size(frame_indices)-1))%end_day
    case(8);limit=1
    case(9);Dcoef=boundary_Dcoef
    case(10);Dcoef=boundary_Dcoef*(1+1d-7)
    case(11);Dcoef=boundary_Dcoef*(1-1d-7)
    case(12);Dcoef=ieee_value(Dcoef,ieee_quiet_nan)
    case(13);limit=0
    case(14);candidate%material_history%frames(last)%theta_end=config%theta_s(1)
    end select
    call certify_old_by_clock(certified)
    if(case_id==1.or.case_id==10)then
      if(.not.certified.or..not.global_old_ready.or.result%old_darcy_margin<=0.or. &
        .not.result%refined_old_support_bound)error stop 'positive certificate'
    else
      if(certified.or.result%old_darcy_margin/=-1.or.result%refined_old_support_bound)error stop 'false certificate published'
    endif
    if(case_id==8.and.(result%status/=2.or.result%work_used/=2))error stop 'paid proof budget'
    if(case_id==13.and.(result%status/=2.or.result%work_used/=1))error stop 'zero proof budget'
    if(case_id==1)then
      eps=real(epsilon(1d0),real128)
      geom=real(macro_head_bottom_cm,real128)-real(matrix_head_cm,real128)-real(oldwet,real128)- &
        512._real128*eps*(abs(real(macro_head_bottom_cm,real128))+abs(real(matrix_head_cm,real128))+abs(real(oldwet,real128)))
      boundary_Dcoef=real(real(Dcoef,real128)-real(result%old_darcy_margin,real128)/geom,real64)
    endif
    write(*,*)'REFINE128_CERT_GUARD ',case_id,certified,global_old_ready,result%old_darcy_margin,result%work_used,result%status
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
    ! CERTIFICATE_INSERT
    ! COARSE_INSERT
    ! SHAPE_INSERT
  end subroutine
end module

program science03_refinement128_guards
  use mod_refine128_certificate_harness
  use mod_macropore_material_codec,only:decode_macropore_material_words,encode_macropore_material_words
  implicit none
  type(macropore_continuation_state_t)::owner
  type(macropore_history_reference_config_t)::ref
  integer(int64),allocatable::words(:),after(:)
  integer,allocatable::indices(:)
  real(real64)::params(28),coeff(42),boundary_Dcoef
  integer::i,u,bytes,nq,n,id
  logical::ok
  character(2048)::path
  call get_command_argument(1,path);open(newunit=u,file=trim(path),status='old',action='read')
  read(u,*)coeff;read(u,*)nq;allocate(ref%source_nodes(nq),ref%source_weights(nq))
  do i=1,nq
    read(u,*)ref%source_nodes(i),ref%source_weights(i)
  enddo
  close(u)
  ref%height_cm=[1d0,1d0];ref%diameter_cm=[10d0,10d0];ref%theta_s=[.405d0,.405d0];ref%theta_r=[.055d0,.055d0]
  ref%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  ref%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0];ref%nominal_wall_fraction=reshape([1d0,1d0],[1,2])
  call get_command_argument(2,path);inquire(file=trim(path),size=bytes)
  if(bytes<=0.or.mod(bytes,8)/=0.or.bytes>8*4194304)error stop 'component bytes'
  allocate(words(bytes/8));open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',action='read')
  read(u)words;close(u);call decode_macropore_material_words(words,owner,ok)
  if(.not.ok)error stop 'actual candidate decode'
  n=count([(owner%material_history%frames(i)%node==1.and.owner%material_history%frames(i)%activation_epoch== &
    owner%material_history%activation_epoch(1),i=1,size(owner%material_history%frames))]);allocate(indices(n));id=0
  do i=1,size(owner%material_history%frames)
    if(owner%material_history%frames(i)%node/=1.or.owner%material_history%frames(i)%activation_epoch/= &
      owner%material_history%activation_epoch(1))cycle
    id=id+1;indices(id)=i
  enddo
  call get_command_argument(3,path);open(newunit=u,file=trim(path),status='old',action='read');read(u,*)params;close(u)
  boundary_Dcoef=0
  do i=1,14
    call probe(owner,ref,params,i,boundary_Dcoef,indices)
  enddo
  call encode_macropore_material_words(owner,after,ok)
  if(.not.ok.or.size(after)/=size(words))error stop 'owner encode'
  if(any(words/=after))error stop 'original candidate changed'
end program
