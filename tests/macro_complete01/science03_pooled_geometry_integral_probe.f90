program science03_pooled_geometry_integral_probe
  use,intrinsic::iso_fortran_env,only:real128
  use mod_macropore_pooled_geometry_integral
  implicit none
  type(pooled_geometry_increment_t)::r
  real(real128)::a,b,v0,v1,tol
  integer::i
  do i=1,9
    a=0;b=1;v0=.08_real128;v1=.05_real128;tol=1e-27_real128
    select case(i)
    case(1)
      v1=v0
    case(3)
      v0=.05_real128;v1=.08_real128
    case(4)
      a=1e10_real128;b=a+1e-10_real128
    case(5)
      a=0;b=1e-25_real128
    case(6)
      v1=1-2._real128**(-60)
    case(7)
      v0=1-2._real128**(-50);v1=1-2._real128**(-60)
    case(8)
      a=.3_real128;b=.8_real128
    case(9)
      a=.3_real128;b=.8_real128;v0=.05_real128;v1=.08_real128
    end select
    call evaluate_pooled_geometry_increment(a,b,v0,v1,1._real128,10._real128,.5_real128,.98_real128, &
      .03_real128,tol,r,20000)
    write(*,'(A,I4,8ES47.35E4,3I8,L3)')'GEOMETRY_INCREMENT ',i,a,b,v0,v1,tol,r%value,r%error_allowance, &
      .03_real128*.2_real128/.98_real128,r%status,r%work_used,r%panels,r%available
  enddo
  call evaluate_pooled_geometry_increment(0._real128,1._real128,.08_real128,1-2._real128**(-60),1._real128, &
    10._real128,.5_real128,.98_real128,.03_real128,1e-27_real128,r,1)
  if(r%available.or.r%status/=2.or.r%work_used/=2)error stop 1
  write(*,*)'GEOMETRY_REAL_WORK_REFUSAL_PASS',r%work_used
  call evaluate_pooled_geometry_increment(0._real128,1._real128,.08_real128,.05_real128,1._real128, &
    10._real128,.5_real128,.98_real128,.03_real128,1e-40_real128,r,20000)
  if(r%available.or.r%status/=4)error stop 2
  write(*,*)'GEOMETRY_PRECISION_REFUSAL_PASS',r%work_used
  call evaluate_pooled_geometry_increment(0._real128,1._real128,0._real128,1-2._real128**(-110),1._real128, &
    10._real128,.5_real128,.98_real128,.03_real128,1e-27_real128,r,20000)
  if(r%available.or.r%status/=4)error stop 3
  write(*,*)'GEOMETRY_UNRESOLVED_VOID_REFUSAL_PASS',r%work_used
end program
