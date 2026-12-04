module mod_macropore_reversal_kernel
  use,intrinsic::iso_fortran_env,only:real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_reference_disc
  implicit none
  private
  integer,parameter::degree=12
  type,public::reversal_kernel_t
    private
    logical::valid=.false.
    real(real128)::gamma2=0,beta=0,root_max=0,gamma2_error=0,beta_error=0
    type(reference_disc_t)::coeff(0:degree)
  end type
  type,public::reversal_kernel_report_t
    logical::available=.false.
    integer::status=0,work_used=0
    real(real128)::value=0,error_allowance=0
  end type
  public::prepare_reversal_kernel,evaluate_reversal_kernel
  public::reversal_geometry_status
contains
  pure integer function reversal_geometry_status(gamma2,beta,root_max,ge,be) result(status)
    real(real128),intent(in)::gamma2,beta,root_max,ge,be
    status=0
    if(.not.all(ieee_is_finite([gamma2,beta,root_max,ge,be])))return
    if(min(ge,be)<0.or.gamma2<=ge.or.beta<be)return
    if(gamma2-ge<2._real128**(-1000).or.gamma2+ge>2._real128**1000)return
    if(beta<=0.or.beta+be>2._real128**1000.or.root_max<=0.or.root_max>2._real128**500)return
    ! The same explicit geometric tail applies throughout z<1. The
    ! selected clipped original node2 requires z about.06383; return the
    ! actual larger tail, never relax the caller's reference error gate.
    if((beta+be)/(gamma2-ge)*root_max*root_max>=.07_real128)then
      status=3;return
    endif
    status=1
  end function
  subroutine prepare_reversal_kernel(gamma2,beta,root_max,kernel,result,work_limit,gamma2_error,beta_error)
    real(real128),intent(in)::gamma2,beta,root_max
    type(reversal_kernel_t),intent(out)::kernel
    type(reversal_kernel_report_t),intent(out)::result
    integer,intent(in)::work_limit
    real(real128),intent(in),optional::gamma2_error,beta_error
    type(reversal_kernel_t)::local
    type(reference_disc_t)::binom,power,ratio,root2,moment
    real(real128)::choose,ge,be
    integer::n,k
    kernel=reversal_kernel_t();result=reversal_kernel_report_t()
    if(work_limit<0.or.work_limit>20000)return
    ge=0;be=0
    if(present(gamma2_error))ge=gamma2_error
    if(present(beta_error))be=beta_error
    result%status=reversal_geometry_status(gamma2,beta,root_max,ge,be)
    if(result%status/=1)return
    local%gamma2=gamma2;local%beta=beta;local%root_max=root_max;local%gamma2_error=ge;local%beta_error=be
    binom=reference_disc(1._real128);power=binom
    ratio=reference_disc(beta,be)/reference_disc(gamma2,ge)
    root2=reference_disc_power(reference_disc(2._real128),.5_real128)
    do n=0,degree
      moment=reference_disc(0._real128);choose=1
      do k=0,n
        if(.not.pay(4))return
        moment=moment+choose*(real((-1)**(n-k),real128)+real((-1)**k,real128)*(root2*2._real128**k-1._real128))/real(2*k+1,real128)
        if(k<n)choose=choose*real(n-k,real128)/real(k+1,real128)
      enddo
      if(.not.pay(4))return
      local%coeff(n)=binom*moment*power
      if(.not.local%coeff(n)%valid)then
        result%status=4;return
      endif
      if(n<degree)then
        if(.not.pay(4))return
        binom=binom*(.5_real128-real(n,real128))/real(n+1,real128);power=power*ratio
      endif
    enddo
    local%valid=.true.;kernel=local;result%available=.true.;result%status=1
  contains
    logical function pay(fee)
      integer,intent(in)::fee
      pay=.false.
      if(result%work_used+fee>work_limit)then
        result%work_used=work_limit+1;result%status=2
      else
        result%work_used=result%work_used+fee;pay=.true.
      endif
    end function
  end subroutine
  subroutine evaluate_reversal_kernel(kernel,root,root_error,result,work_limit)
    type(reversal_kernel_t),intent(in)::kernel
    real(real128),intent(in)::root,root_error
    type(reversal_kernel_report_t),intent(out)::result
    integer,intent(in)::work_limit
    type(reference_disc_t)::R,P,V
    real(real128)::z,tail,upper,power,error
    integer::n
    result=reversal_kernel_report_t()
    if(work_limit<0.or.work_limit>20000)return
    result%work_used=1
    if(work_limit==0)then
      result%status=2;return
    endif
    if(.not.kernel%valid.or..not.all(ieee_is_finite([root,root_error])))return
    if(root_error<0.or.root<root_error.or.root+root_error>kernel%root_max)return
    if(root==0.and.root_error==0)then
      result%available=.true.;result%status=1;return
    endif
    ! Selected arithmetic range includes the qualified1e-200 endpoint.
    ! This is not authorization for a caller-supplied physical birth/map.
    if(root<2._real128**(-1000))then
      result%status=3;return
    endif
    R=reference_disc(root,root_error);P=reference_disc(0._real128)
    do n=degree,0,-1
      if(result%work_used==work_limit)then
        result%work_used=work_limit+1;result%status=2;return
      endif
      result%work_used=result%work_used+1
      P=P*R*R+kernel%coeff(n)
    enddo
    V=R*reference_disc_power(reference_disc(kernel%gamma2,kernel%gamma2_error),.5_real128)*P
    if(.not.V%valid)then
      result%status=4;return
    endif
    upper=abs(root)+root_error;z=(kernel%beta+kernel%beta_error)/(kernel%gamma2-kernel%gamma2_error)*upper*upper
    if(.not.ieee_is_finite(z).or.z>=1)then
      result%status=4;return
    endif
    power=z**(degree+1)
    tail=upper*sqrt(kernel%gamma2+kernel%gamma2_error)*sqrt(2._real128)*power/(1-z)
    ! For the admitted root range the arithmetic guard dominates any tail
    ! below the smallest positive real128 value, including z**13 underflow.
    error=V%r+tail+8192*epsilon(1._real128)*max(abs(V%c),V%r,upper*sqrt(kernel%gamma2))
    if(.not.ieee_is_finite(error))then
      result%status=4;return
    endif
    result%value=V%c;result%error_allowance=error;result%available=.true.;result%status=1
  end subroutine
end module
