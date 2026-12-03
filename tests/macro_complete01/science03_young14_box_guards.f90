program science03_young14_box_guards
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_growing_history_exchange,only:macropore_growing_exchange_result_t
  implicit none
  type(macropore_growing_exchange_result_t)::result
  real(real64)::dt,speed,base,Dcoef,A,d,Tcurrent,M,reference_allowance,midpoint,error,alpha,now,saved(11)
  real(real64),allocatable::flux_weights(:)
  integer::nq,i,case_id,limit
  logical::full,boxed
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old');read(10,*)saved;read(10,*)nq
  allocate(flux_weights(nq));read(10,*)flux_weights;close(10)
  do case_id=1,9
    dt=saved(1);speed=saved(2);base=saved(3);Dcoef=saved(4);A=saved(5);d=saved(6);Tcurrent=saved(7)
    M=saved(8);alpha=saved(10);now=saved(11);reference_allowance=0;limit=20000
    result=macropore_growing_exchange_result_t();result%rate_cache_error_cm_per_day=saved(9)
    select case(case_id)
    case(2);M=M*1d12
    case(3);M=-M
    case(4);reference_allowance=-1d0
    case(5);dt=0
    case(6);speed=-speed
    case(7);Dcoef=-Dcoef
    case(8);base=0
    case(9);limit=1
    end select
    call enclose_current_young(M,reference_allowance,midpoint,error,full,boxed)
    write(*,*)'YOUNG_BOX_GUARD ',case_id,boxed,full,midpoint,error,result%work_used,result%status
    if(case_id==1)then
      if(.not.boxed.or..not.full.or.midpoint<=0.or.error<=0)error stop 'positive box'
    else
      if(boxed.or.full.or.midpoint/=0.or.error/=0)error stop 'negative box published value'
    endif
    if(case_id==9)then
      if(result%status/=2.or.result%work_used/=2)error stop 'material gate'
    endif
  enddo
contains
  logical function tick() result(ok)
    result%work_used=result%work_used+1;ok=result%work_used<=limit
    if(.not.ok)result%status=2
  end function
    subroutine enclose_current_young(M,reference_allowance,midpoint,error,full_support,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::M,reference_allowance
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::full_support,boxed
      real(real128)::eps,time_pad,E,cut,phi_lower,phi_upper,Dmax,gmin,W,lower,upper,amount_error,pad
      real(real64)::lower64,upper64
      integer::q
      midpoint=0;error=0;boxed=.false.;full_support=.false.
      if(.not.ieee_is_finite(M).or.M<0.or.reference_allowance<0.or..not.ieee_is_finite(reference_allowance))return
      if(dt<=0.or.speed<=0.or.base<=0.or.Dcoef<=0.or.A<=0.or.d<=0)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128);cut=sqrt(real(dt,real128))
      time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      E=max(8.e-15_real128,real(reference_allowance,real128))+2._real128*real(M,real128)*time_pad+ &
        256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
      phi_lower=real(A,real128)*max(0._real128,real(d,real128)-E)**real(alpha,real128)
      phi_upper=real(A,real128)*(real(d,real128)+real(M,real128)*real(dt,real128)+E)**real(alpha,real128)
      Dmax=2._real128*cut*real(Dcoef,real128)*(real(base,real128)+real(speed,real128)*real(dt,real128))
      pad=512._real128*eps*(abs(phi_lower)+abs(Dmax))
      gmin=max(0._real128,phi_lower-Dmax-pad)
      W=0
      do q=1,nq
        if(.not.tick())return
        W=W+real(flux_weights(q),real128)
      enddo
      lower=real(speed,real128)*cut*gmin*min(1._real128,W/2._real128)*(1._real128-512._real128*eps)
      upper=real(speed,real128)*cut*phi_upper*max(1._real128,W/2._real128)*(1._real128+512._real128*eps)
      if(.not.ieee_is_finite(lower).or..not.ieee_is_finite(upper).or.lower<0.or.upper<lower)return
      if(upper>=real(huge(1d0),real128))return
      lower64=max(0d0,nearest(real(lower,real64),-1d0));upper64=nearest(real(upper,real64),1d0)
      midpoint=real((real(lower64,real128)+real(upper64,real128))/2._real128,real64)
      error=max(midpoint-lower64,upper64-midpoint)+128*epsilon(1d0)*(abs(midpoint)+abs(upper64))
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      full_support=gmin>0;boxed=.true.
    end subroutine

end program
