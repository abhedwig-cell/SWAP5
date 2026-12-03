module mod_macropore_reference_disc
  use,intrinsic::iso_fortran_env,only:real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  ! Conservative numerical range guard: products of two admitted operands
  ! remain well inside binary128's exponent range before result validation.
  real(real128),parameter::supported_range=2._real128**4000
  type,public::reference_disc_t
    real(real128)::c=0,r=0
    logical::valid=.false.
  end type
  public::reference_disc,reference_disc_power,reference_disc_upper,operator(+),operator(-),operator(*),operator(/)
  interface operator(+)
    module procedure add_dd,add_dr,add_rd
  end interface
  interface operator(-)
    module procedure negate_d,subtract_dd,subtract_dr,subtract_rd
  end interface
  interface operator(*)
    module procedure multiply_dd,multiply_dr,multiply_rd
  end interface
  interface operator(/)
    module procedure divide_dd,divide_dr,divide_rd
  end interface
contains
  pure function reference_disc(c,r) result(v)
    real(real128),intent(in)::c
    real(real128),intent(in),optional::r
    type(reference_disc_t)::v
    v%c=c;v%r=0
    if(present(r))v%r=r
    v%valid=all(ieee_is_finite([v%c,v%r]))
    if(v%valid)v%valid=v%r>=0.and.max(abs(v%c),v%r)<=supported_range
  end function
  pure logical function admitted(v)
    type(reference_disc_t),intent(in)::v
    admitted=.false.
    if(.not.v%valid)return
    if(.not.all(ieee_is_finite([v%c,v%r])))return
    admitted=v%r>=0.and.max(abs(v%c),v%r)<=supported_range
  end function
  pure function add_dd(a,b) result(v)
    type(reference_disc_t),intent(in)::a,b
    type(reference_disc_t)::v
    if(.not.admitted(a).or..not.admitted(b))return
    v=reference_disc(a%c+b%c,a%r+b%r+256*epsilon(1._real128)*max(abs(a%c),abs(b%c),a%r,b%r))
  end function
  pure function negate_d(a) result(v)
    type(reference_disc_t),intent(in)::a
    type(reference_disc_t)::v
    if(.not.admitted(a))return
    v=reference_disc(-a%c,a%r)
  end function
  pure function subtract_dd(a,b) result(v)
    type(reference_disc_t),intent(in)::a,b
    type(reference_disc_t)::v
    v=a+(-b)
  end function
  pure function multiply_dd(a,b) result(v)
    type(reference_disc_t),intent(in)::a,b
    type(reference_disc_t)::v
    real(real128)::c,r
    if(.not.admitted(a).or..not.admitted(b))return
    c=a%c*b%c;r=abs(a%c)*b%r+abs(b%c)*a%r+a%r*b%r
    v=reference_disc(c,r+512*epsilon(1._real128)*max(abs(c),r))
  end function
  pure function divide_dd(a,b) result(v)
    type(reference_disc_t),intent(in)::a,b
    type(reference_disc_t)::v,inverse
    real(real128)::c,r,gap
    if(.not.admitted(a).or..not.admitted(b))return
    gap=abs(b%c)-b%r
    if(gap<1/supported_range)return
    c=1/b%c;r=b%r/(abs(b%c)*gap)
    inverse=reference_disc(c,r+512*epsilon(1._real128)*max(abs(c),r))
    v=a*inverse
  end function
  pure function reference_disc_power(a,p) result(v)
    type(reference_disc_t),intent(in)::a
    real(real128),intent(in)::p
    type(reference_disc_t)::v
    real(real128)::c,r,gap
    if(.not.admitted(a).or..not.ieee_is_finite(p))return
    if(p<=0.or.p>1)return
    if(a%c==0.and.a%r==0)then
      v=reference_disc(0._real128);return
    endif
    gap=a%c-a%r
    if(gap<1/supported_range)return
    c=a%c**p;r=p*a%r*gap**(p-1)
    v=reference_disc(c,r+1024*epsilon(1._real128)*max(abs(c),r))
  end function
  pure real(real128) function reference_disc_upper(a)
    type(reference_disc_t),intent(in)::a
    reference_disc_upper=huge(1._real128)
    if(admitted(a))reference_disc_upper=abs(a%c)+a%r
  end function
  pure function add_dr(a,b) result(v)
    type(reference_disc_t),intent(in)::a
    real(real128),intent(in)::b
    type(reference_disc_t)::v
    v=a+reference_disc(b)
  end function
  pure function add_rd(a,b) result(v)
    real(real128),intent(in)::a
    type(reference_disc_t),intent(in)::b
    type(reference_disc_t)::v
    v=reference_disc(a)+b
  end function
  pure function subtract_dr(a,b) result(v)
    type(reference_disc_t),intent(in)::a
    real(real128),intent(in)::b
    type(reference_disc_t)::v
    v=a-reference_disc(b)
  end function
  pure function subtract_rd(a,b) result(v)
    real(real128),intent(in)::a
    type(reference_disc_t),intent(in)::b
    type(reference_disc_t)::v
    v=reference_disc(a)-b
  end function
  pure function multiply_dr(a,b) result(v)
    type(reference_disc_t),intent(in)::a
    real(real128),intent(in)::b
    type(reference_disc_t)::v
    v=a*reference_disc(b)
  end function
  pure function multiply_rd(a,b) result(v)
    real(real128),intent(in)::a
    type(reference_disc_t),intent(in)::b
    type(reference_disc_t)::v
    v=reference_disc(a)*b
  end function
  pure function divide_dr(a,b) result(v)
    type(reference_disc_t),intent(in)::a
    real(real128),intent(in)::b
    type(reference_disc_t)::v
    v=a/reference_disc(b)
  end function
  pure function divide_rd(a,b) result(v)
    real(real128),intent(in)::a
    type(reference_disc_t),intent(in)::b
    type(reference_disc_t)::v
    v=reference_disc(a)/b
  end function
end module
