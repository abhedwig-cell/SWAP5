program science03_hyperbolic_probe
  use,intrinsic::iso_fortran_env,only:real128
  use mod_macropore_reference_disc
  use mod_macropore_reference_hyperbolic
  implicit none
  type(reference_disc_t)::a,v(4)
  real(real128),parameter::c(8)=[0._real128,.3_real128,6._real128,100._real128,-6._real128,1000._real128,0._real128,1._real128]
  real(real128),parameter::r(8)=[.3_real128,.1_real128,.6_real128,20._real128,.6_real128,0._real128,2._real128,-1._real128]
  integer::i,j
  do i=1,8
    a=reference_disc(c(i),r(i))
    v(1)=reference_hyperbolic_exp(a);v(2)=reference_hyperbolic_sinh(a)
    v(3)=reference_hyperbolic_cosh(a);v(4)=reference_hyperbolic_asinh(a)
    do j=1,4
      write(*,'(a,2i6,l3,4es46.36e4)')'HYPERBOLIC_DISC ',i,j,v(j)%valid,c(i),r(i),v(j)%c,v(j)%r
    enddo
  enddo
end program
