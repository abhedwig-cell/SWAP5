module mod_macropore_reference_hyperbolic
  use,intrinsic::iso_fortran_env,only:real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_reference_disc,only:reference_disc_t,reference_disc
  implicit none
  private
  real(real128),parameter::supported_range=2._real128**4000,maximum_log=1000*log(2._real128)
  public::reference_hyperbolic_exp,reference_hyperbolic_sinh,reference_hyperbolic_cosh,reference_hyperbolic_asinh
contains
  pure logical function admitted(a)
    type(reference_disc_t),intent(in)::a
    admitted=.false.
    if(.not.a%valid.or..not.all(ieee_is_finite([a%c,a%r])))return
    admitted=a%r>=0.and.max(abs(a%c),a%r)<=supported_range
  end function
  pure logical function exponential_range(a)
    type(reference_disc_t),intent(in)::a
    exponential_range=.false.
    if(.not.admitted(a))return
    ! Each exponential is <=2**1000, leaving room for its square, the
    ! admitted binary64 physical scales and guarded disc products.
    exponential_range=abs(a%c)+a%r<=maximum_log
  end function
  pure function reference_hyperbolic_exp(a) result(v)
    type(reference_disc_t),intent(in)::a
    type(reference_disc_t)::v
    real(real128)::c,r
    if(.not.exponential_range(a))return
    c=exp(a%c);r=a%r*exp(a%c+a%r)
    v=reference_disc(c,r+4096*epsilon(1._real128)*max(1._real128,abs(c),r))
  end function
  pure function reference_hyperbolic_sinh(a) result(v)
    type(reference_disc_t),intent(in)::a
    type(reference_disc_t)::v
    real(real128)::c,r
    if(.not.exponential_range(a))return
    c=sinh(a%c);r=a%r*cosh(abs(a%c)+a%r)
    v=reference_disc(c,r+4096*epsilon(1._real128)*max(1._real128,abs(c),r))
  end function
  pure function reference_hyperbolic_cosh(a) result(v)
    type(reference_disc_t),intent(in)::a
    type(reference_disc_t)::v
    real(real128)::c,r
    if(.not.exponential_range(a))return
    ! |sinh(c+w)| <= sinh(|c|+|w|), by its power series and addition law.
    c=cosh(a%c);r=a%r*sinh(abs(a%c)+a%r)
    v=reference_disc(c,r+4096*epsilon(1._real128)*max(1._real128,abs(c),r))
  end function
  pure function reference_hyperbolic_asinh(a) result(v)
    type(reference_disc_t),intent(in)::a
    type(reference_disc_t)::v
    real(real128)::c,r,gap,guard
    if(.not.admitted(a))return
    ! Throughout the disc, |1+z*z| >= 1+c*c-2|c|r-r*r. Refuse
    ! branch/pole ambiguity; a real positive centre alone does not grant it.
    guard=4096*epsilon(1._real128)*max(1._real128,a%c*a%c,2*abs(a%c)*a%r,a%r*a%r)
    gap=1+a%c*a%c-2*abs(a%c)*a%r-a%r*a%r-guard
    if(gap<=0)return
    c=asinh(a%c);r=a%r/sqrt(gap)
    v=reference_disc(c,r+4096*epsilon(1._real128)*max(1._real128,abs(c),r))
  end function
end module
