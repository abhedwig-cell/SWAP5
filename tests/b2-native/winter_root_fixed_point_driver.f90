program test_root_fixed_point
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_root_fixed_point
 implicit none
 type(b2_root_fixed_point_t)::w,saved,again
 real(real64)::x(2),raw(2),next(2),other(2),omega,before,nan
 logical::ok,active
 integer::i
 nan=ieee_value(0d0,ieee_quiet_nan)
 call reset_b2_root_fixed_point(w)
 x=[0d0,2d0];raw=[1d0,3d0]
 call advance_b2_root_fixed_point(x,raw,2,1d-3,w,next,ok)
 if(.not.ok.or.any(next/=raw))error stop 'reference initial guess'
 saved=w
 call advance_b2_root_fixed_point(x,[nan,3d0],2,1d-3,w,next,ok)
 if(ok)error stop 'nonfinite accepted'
 call advance_b2_root_fixed_point(x,raw,3,1d-3,w,next,ok)
 if(ok)error stop 'invalid rooted shape accepted'
 call advance_b2_root_fixed_point(x,raw,2,-1d0,w,next,ok)
 if(ok)error stop 'negative defect accepted'
 call advance_b2_root_fixed_point(raw,x,2,1d-3,w,next,ok)
 if(.not.ok)error stop 'postrejection'
 call advance_b2_root_fixed_point(raw,x,2,1d-3,saved,other,ok)
 if(.not.ok.or.any(next/=other))error stop 'rejected workspace mutation'
 call inspect_b2_root_fixed_point(w,active,omega)
 if(.not.active.or.omega<=0.or.omega>.5d0)error stop 'alternation not bounded'
 ! Numerical-workspace check: a linear map with raw derivative -2 diverges
 ! unrelaxed. Aitken must converge to its unchanged exact fixed point.
 call reset_b2_root_fixed_point(w);x=0
 do i=1,30
  raw=1-2*x
  call advance_b2_root_fixed_point(x,raw,2,abs(sum(raw-x)),w,next,ok)
  if(.not.ok)error stop 'linear iteration'
  x=next
 enddo
 if(maxval(abs(x-1d0/3))>1d-12)error stop 'fixed point moved'
 call inspect_b2_root_fixed_point(w,active,omega)
 if(.not.active)error stop 'linear control inactive'
 call reset_b2_root_fixed_point(w)
 call inspect_b2_root_fixed_point(w,active,before)
 if(active.or.before/=1)error stop 'workspace reset'
 print *,'ROOT_NUMERICAL_WORKSPACE=PASS',omega,maxval(abs(x-1d0/3))
end program
