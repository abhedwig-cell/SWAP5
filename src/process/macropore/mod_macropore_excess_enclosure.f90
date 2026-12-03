! Experimental arithmetic primitive. A caller must own a valid uniform
! Phi/Darcy ratio certificate; this module does not establish that physics.
! No runtime dispatch, accepted state, history, clock or codec is changed.
module mod_macropore_excess_enclosure
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  type,public::excess_enclosure_result_t
    logical::valid=.false.,selected=.false.
    integer::status=3,work_used=0
    real(real64)::upper=0,midpoint=0,error=0
  end type
  public::enclose_positive_past_excess
contains
  subroutine enclose_positive_past_excess(ratio,ratio_valid,speed,tau,span,base,dc,weights,dt,nframes, &
      prior_work,result,work_limit)
    real(real64),intent(in)::ratio,speed,tau,span,base,dc,weights(:),dt
    logical,intent(in)::ratio_valid
    integer,intent(in)::nframes,prior_work,work_limit
    type(excess_enclosure_result_t),intent(out)::result
    real(real64)::a,b,width,delta,total,value,pad,integrated,midpoint,error
    integer::i
    logical::arithmetic_ok
    result=excess_enclosure_result_t();arithmetic_ok=.true.
    if(work_limit<1.or.work_limit>20000)return
    if(.not.tick())return
    if(.not.ratio_valid.or.nframes<1.or.nframes>20000.or.prior_work<0.or.prior_work>20000)return
    if(.not.all(ieee_is_finite([ratio,speed,tau,span,base,dc,dt])))return
    if(ratio<1.or.ratio>=huge(1d0).or.min(speed,tau,span,dc,dt)<=0.or.base<0)return
    if(size(weights)<1.or.size(weights)>64)return
    total=0
    do i=1,size(weights)
      if(.not.tick())return
      if(.not.ieee_is_finite(weights(i)))return
      if(weights(i)<=0.or.weights(i)>huge(1d0)-total)return
      total=total+weights(i)
    enddo
    if(abs(total-2)>32*size(weights)*epsilon(1d0))return
    if(.not.tick())return
    if(tau>huge(1d0)-span)return
    a=sqrt(tau);b=sqrt(tau+span)
    if(a>huge(1d0)-b)return
    ! Stable full-support width, avoiding cancellation of two square roots.
    width=span/(a+b)
    if(width<tiny(1d0))return
    value=product(speed,span)
    if(.not.arithmetic_ok)return
    if(value>huge(1d0)-base)return
    delta=base+value
    value=product(ratio-1,speed)
    if(.not.arithmetic_ok)return
    value=product(value,width)
    if(.not.arithmetic_ok)return
    value=product(value,total)
    if(.not.arithmetic_ok)return
    ! sum(weights)/2 times 2bDdelta equals sum(weights)*bDdelta.
    value=product(value,b)
    if(.not.arithmetic_ok)return
    value=product(value,dc)
    if(.not.arithmetic_ok)return
    value=product(value,delta)
    if(.not.arithmetic_ok)return
    pad=(4096+8*real(prior_work+result%work_used,real64))*epsilon(1d0)
    value=product(value,1+pad)
    if(.not.arithmetic_ok)return
    integrated=product(value,dt)
    if(.not.arithmetic_ok)return
    if(.not.tick())return
    if(integrated>1d-15/real(nframes,real64))then
      result%valid=.true.;result%status=1
      return
    endif
    midpoint=value/2
    error=product(value/2,1+pad)
    if(.not.arithmetic_ok)return
    ! Publication is atomic. Unsupported/overflow/subnormal arithmetic leaves
    ! no selected midpoint; the caller must use the charged original route.
    result%upper=value;result%midpoint=midpoint;result%error=error
    result%valid=.true.;result%selected=.true.;result%status=1
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=work_limit
      if(.not.ok)then
        result%status=2;arithmetic_ok=.false.
      endif
    end function
    real(real64) function product(left,right) result(v)
      real(real64),intent(in)::left,right
      v=0
      if(.not.tick())return
      if(left==0.or.right==0)return
      ! Division guards themselves cannot overflow. Positive subnormal
      ! intermediates decline rather than fabricate an exact zero bound.
      if(right>1)then
        if(left>huge(1d0)/right)then
          arithmetic_ok=.false.;return
        endif
      else
        if(left<tiny(1d0)/right)then
          arithmetic_ok=.false.;return
        endif
      endif
      v=left*right
      if(.not.ieee_is_finite(v).or.v<tiny(1d0))arithmetic_ok=.false.
    end function
  end subroutine
end module
