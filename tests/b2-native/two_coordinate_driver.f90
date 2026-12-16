program two_coordinate_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_two_coordinate_step
 implicit none
 real(real64)::x(2),r(2),j(2,2),sx(2),sr(2),lo(2),hi(2),solution(2),before(2)
 type(b2_two_coordinate_step_t)::p,q
 integer::i
 x=[20d0,18d0];solution=[19d0,17d0];sx=1;sr=1;lo=-50;hi=50
 do i=1,5
  select case(i)
  case(1);j(1,:)=[2d0,1d0];j(2,:)=[1d0,3d0]
  case(2);j(1,:)=[-4d0,-1d0];j(2,:)=[-2d0,-5d0]
  case(3);j(1,:)=[1d0,4d0];j(2,:)=[-3d0,2d0]
  case(4);j(1,:)=[0d0,2d0];j(2,:)=[1d0,0d0]
  case(5);j(1,:)=[1d0,1d0];j(2,:)=[1d0,1d0+2d0**(-40)]
  end select
  r=matmul(j,x-solution);before=x
  call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,10d0,p)
  call valid(p)
  if(any(x/=before).or.any(p%candidate/=solution).or.maxval(abs(p%predicted_residual))>1d-12)error stop 'linear exact root'
  call trial_b2_two_coordinate_step(x,r,j,[1d-3,1d3],[.3d0,.7d0],lo,hi,1d6,q)
  call valid(q)
  if(any(q%candidate/=p%candidate))error stop 'units changed root'
  call emit(i,p)
 enddo
 ! Nonsymmetric indefinite Newton direction, one UNIFORM trust factor.
 x=0;j=0;j(1,1)=1;j(2,2)=1;r=[-2d0,-4d0];sx=[1d0,2d0];sr=1
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,p);call valid(p)
 if(any(p%candidate/=[1d0,2d0]).or.p%step_fraction/=.5d0)error stop 'uniform trust'
 call emit(6,p)
 sx=1;hi=[1d0,3d0]
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,100d0,p);call valid(p)
 if(any(p%candidate/=[1d0,2d0]))error stop 'independent coordinate clipping'
 call emit(7,p)
 x=1;r=[2d0,1d0];lo=0;hi=10
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,100d0,p);call valid(p)
 if(any(p%candidate/=[0d0,.5d0]))error stop 'exact boundary ray endpoint'
 call emit(8,p)
 ! Ordinary mixed-unit numerical coordinates; caller owns T/chi semantics.
 x=[20d0,.5d0];solution=[19d0,.6d0];j(1,:)=[-1200d0,35000d0];j(2,:)=[240d0,-50000d0]
 r=matmul(j,x-solution);lo=[-50d0,0d0];hi=[50d0,1d0]
 call trial_b2_two_coordinate_step(x,r,j,[1d0,.1d0],[1000d0,5000d0],lo,hi,10d0,p);call valid(p)
 if(maxval(abs(p%candidate-solution))>2d-15)error stop 'mixed numerical units'
 call emit(9,p)
 ! Exact singularity must survive arbitrary row/column scaling.
 x=0;r=1;j(1,:)=[1d0,2d0];j(2,:)=[2d0,4d0];lo=-10;hi=10
 call trial_b2_two_coordinate_step(x,r,j,[3d0,7d0],[.3d0,.7d0],lo,hi,1d0,p)
 call refused(p,B2_TWO_STEP_SINGULAR)
 ! Very large finite raw direction can be safely trust-limited without
 ! overflow. An unrepresentable reported factor instead refuses explicitly.
 j=0;j(1,1)=1d-100;j(2,2)=1d-100;r=[1d100,-1d100];sx=1;sr=1
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,p);call valid(p)
 if(any(p%candidate/=[-1d0,1d0]))error stop 'large finite direction'
 call emit(10,p)
 j=0;j(1,1)=1d-300;j(2,2)=1d-300;r=1d300
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,p);call refused(p,B2_TWO_STEP_NUMERIC)
 j=0;j(1,1)=1;j(2,2)=1;x=0;r=0
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,p);call refused(p,B2_TWO_STEP_NO_MOVE)
 r=[1d0,-1d0];lo=0
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,p);call refused(p,B2_TWO_STEP_NO_MOVE)
 lo=-10;r=1
 call trial_b2_two_coordinate_step(x(:1),r,j,sx,sr,lo,hi,1d0,p);call refused(p,B2_TWO_STEP_INPUT)
 call trial_b2_two_coordinate_step(x,r,j(:1,:),sx,sr,lo,hi,1d0,p);call refused(p,B2_TWO_STEP_INPUT)
 call trial_b2_two_coordinate_step(x,r,j,sx,[0d0,1d0],lo,hi,1d0,p);call refused(p,B2_TWO_STEP_INPUT)
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,0d0,p);call refused(p,B2_TWO_STEP_INPUT)
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,hi,lo,1d0,p);call refused(p,B2_TWO_STEP_INPUT)
 j(1,1)=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,p);call refused(p,B2_TWO_STEP_INPUT)
 ! A rejected trial has no history to poison a repeated valid proposal.
 j(1,1)=1
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,p);call valid(p)
 call trial_b2_two_coordinate_step(x,r,j,sx,sr,lo,hi,1d0,q);call valid(q)
 if(any(p%candidate/=q%candidate).or.any(p%delta/=q%delta).or. &
  any(p%predicted_residual/=q%predicted_residual).or.p%step_fraction/=q%step_fraction)error stop 'repeat changed'
 write(*,'(a)')'B2_TWO_COORDINATE_NUMERICAL_STEP=PASS'
contains
 subroutine valid(p)
  type(b2_two_coordinate_step_t),intent(in)::p
  if(.not.p%available.or.p%status/=B2_TWO_STEP_OK)then
   write(*,*)'STATUS',p%status;error stop 'proposal unavailable'
  endif
  if(p%step_fraction<=0.or.p%step_fraction>1)error stop 'step fraction'
  if(p%reciprocal_condition<0.or.p%reciprocal_condition>1)error stop 'condition'
 end subroutine
 subroutine refused(p,expected)
  type(b2_two_coordinate_step_t),intent(in)::p
  integer,intent(in)::expected
  if(p%available.or.p%status/=expected)then
   write(*,*)'REFUSAL',p%status,expected;error stop 'wrong numerical refusal'
  endif
  if(any(p%candidate/=0).or.any(p%delta/=0).or.any(p%predicted_residual/=0))error stop 'refusal published proposal'
 end subroutine
 subroutine emit(i,p)
  integer,intent(in)::i
  type(b2_two_coordinate_step_t),intent(in)::p
  write(*,'(a,1x,i0,8(1x,z16.16))')'NUMERICAL_WORDS',i,transfer([p%candidate,p%delta,p%predicted_residual, &
   p%step_fraction,p%reciprocal_condition],[0_int64],8)
 end subroutine
end program
