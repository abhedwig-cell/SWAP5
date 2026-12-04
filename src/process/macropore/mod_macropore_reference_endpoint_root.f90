module mod_macropore_reference_endpoint_root
  use,intrinsic::iso_fortran_env,only:real128
  use mod_macropore_reference_disc
  implicit none
  private
  public::reference_disc_endpoint_root
contains
  ! Arithmetic expression only: the caller MUST separately prove exact
  ! divisibility of the physical age numerator by the endpoint factor.
  ! This function neither tests a residual nor grants physical eligibility.
  pure function reference_disc_endpoint_root(U,X,width,quotient,denominator,upper,multiplicity) result(root)
    type(reference_disc_t),intent(in)::U,X,width,quotient(2),denominator(2,2)
    logical,intent(in)::upper
    integer,intent(in)::multiplicity
    type(reference_disc_t)::root,V,rest,P
    integer::i
    if(multiplicity<1.or.multiplicity>2)return
    V=U
    if(upper)V=1._real128-U
    rest=(quotient(1)+quotient(2)*X)/ &
      ((denominator(1,1)+denominator(2,1)*X)*(denominator(1,2)+denominator(2,2)*X))
    P=35._real128+V*(-84._real128+V*(70._real128-20._real128*V))
    do i=1,multiplicity
      rest=rest*width*P
      if(upper)rest=-rest
    enddo
    root=reference_disc_power(rest,.5_real128)
    do i=1,multiplicity
      root=root*V*V
    enddo
  end function
end module
