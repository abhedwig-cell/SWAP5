program four_coordinate_driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_four_coordinate_step
 implicit none
 real(real64)::x(4),target(4),r(4),j(4,4),saved_j(4,4),cs(4),rs(4),lo(4),hi(4),direction(4),factor(4)
 type(b2_four_coordinate_step_t)::s
 integer::i
 x=[20d0,15d0,-2d-5,3d-5];target=[20.05d0,14.95d0,-3d-5,4d-5]
 j(1,:)=[1000d0,-100d0,2.4d6,-1d6]
 j(2,:)=[-40d0,800d0,-8d5,2d5]
 j(3,:)=[.002d0,-.003d0,-1d0,.2d0]
 j(4,:)=[-.001d0,.002d0,.1d0,-1d0]
 saved_j=j;cs=[1d0,1d0,1d-3,1d-3];rs=[1d-3,1d-3,1d-8,1d-8]
 lo=-huge(1d0);hi=huge(1d0);lo(1:2)=0;hi(1:2)=58
 direction=target-x;r=-matmul(j,direction)
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,2d0,s)
 call require(s%available,'indefinite coupled solve')
 call require(maxval(abs(s%candidate(1:2)-target(1:2)))<1d-12,'temperature root')
 call require(maxval(abs(s%candidate(3:4)-target(3:4)))<1d-17,'signed flux root')
 call require(maxval(abs(s%predicted_residual))<1d-8,'linear residual')
 call require(s%reciprocal_condition>0,'condition diagnostic')
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,.01d0,s)
 call require(s%available,'trust proposal')
 call require(maxval(abs(s%delta/cs))<=.010000000001d0,'unit-aware trust')
 call require(maxval(abs(s%delta-direction*s%step_fraction))<1d-12,'single ray trust')
 hi(1)=x(1)+direction(1)/4
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,2d0,s)
 call require(s%available.and.s%candidate(1)==hi(1),'bound endpoint')
 call require(maxval(abs(s%delta-direction*s%step_fraction))<1d-12,'single ray bound')
 hi(1)=58
 factor=[1d-100,1d100,1d-50,1d50]
 do i=1,4
  j(i,:)=j(i,:)*factor(i)
 enddo
 call trial_b2_four_coordinate_step(x,r*factor,j,cs,rs*factor,lo,hi,2d0,s)
 call require(s%available,'row units')
 call require(maxval(abs(s%candidate-target))<1d-11,'row-unit invariant root')
 j=saved_j;j(4,:)=j(3,:)
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,2d0,s)
 call require(.not.s%available,'singular refusal')
 j=saved_j;cs(3)=0
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,2d0,s)
 call require(.not.s%available,'invalid scale refusal')
 cs(3)=1d-3;j(2,3)=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,2d0,s)
 call require(.not.s%available,'NaN refusal')
 j=0;x=0;target=1d-300;cs=1d-300;rs=1;lo=-huge(1d0);hi=huge(1d0)
 do i=1,4
  j(i,i)=1d300
 enddo
 r=-matmul(j,target)
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,2d0,s)
 call require(s%available,'finite extreme units')
 call require(maxval(abs(s%candidate/target-1))<1d-12,'extreme root')
 r=0
 call trial_b2_four_coordinate_step(x,r,j,cs,rs,lo,hi,2d0,s)
 call require(.not.s%available,'no-motion refusal')
 print *,'FOUR_COORDINATE_HELPER_PASS'
contains
 subroutine require(ok,message)
  logical,intent(in)::ok
  character(*),intent(in)::message
  if(.not.ok)then
   print *,message
   error stop 'four-coordinate helper contract'
  endif
 end subroutine
end program
