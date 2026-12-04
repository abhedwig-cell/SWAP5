module mod_macropore_root_age_density
  use,intrinsic::iso_fortran_env,only:real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_reference_disc
  implicit none
  private
  ! Arithmetic only. A source owner must independently certify the birth/front
  ! map and same-state gap. No free caller parameters authorize physical water.
  ! With normalized x and r in sqrt(day), outputs have units day**(-3/2).
  type,public::root_age_density_input_t
    real(real64)::wall=0,smax=0,alpha=0,theta_deficit=0,moisture_range=0,gap=0
    real(real64)::parallel=0,shape=0,nominal=0,conductivity=0,diameter=0,head_difference=0
    real(real128)::root_age=0,front_derivative=0
  end type
  type,public::root_age_density_error_t
    real(real128)::wall=0,theta_deficit=0,moisture_range=0,gap=0,head_difference=0,root_age=0,front_derivative=0
  end type
  type,public::root_age_density_result_t
    logical::available=.false.
    integer::status=0,work_used=0,winner=0
    real(real64)::phi=0,darcy=0,rate=0
    real(real128)::phi_error=0,darcy_error=0,rate_error=0
  end type
  public::evaluate_root_age_density
contains
  subroutine evaluate_root_age_density(q,e,result,work_limit)
    type(root_age_density_input_t),intent(in)::q
    type(root_age_density_error_t),intent(in)::e
    type(root_age_density_result_t),intent(out)::result
    integer,intent(in)::work_limit
    type(reference_disc_t)::wall,deficit,denom,gap,head,R,Fd,PhiD,DarcyD,moisture
    real(real64)::phi,darcy
    real(real128)::ep,ed
    result=root_age_density_result_t()
    if(work_limit<0.or.work_limit>20000)return
    result%work_used=1
    if(work_limit==0)then
      result%status=2;return
    endif
    if(.not.all(ieee_is_finite([q%wall,q%smax,q%alpha,q%theta_deficit,q%moisture_range,q%gap, &
      q%parallel,q%shape,q%nominal,q%conductivity,q%diameter,q%head_difference])))return
    if(.not.all(ieee_is_finite([q%root_age,q%front_derivative,e%wall,e%theta_deficit,e%moisture_range,e%gap, &
      e%head_difference,e%root_age,e%front_derivative])))return
    if(min(e%wall,e%theta_deficit,e%moisture_range,e%gap,e%head_difference,e%root_age,e%front_derivative)<0)return
    if(min(q%wall,q%smax,q%theta_deficit,q%gap,q%shape,q%nominal,q%conductivity)<0)return
    if(q%alpha<=0.or.q%alpha>1.or.q%moisture_range<=0.or.q%diameter<=0)return
    if(q%parallel<0.or.q%parallel>1.or.q%nominal>1)return
    if(real(q%wall,real128)<e%wall.or.real(q%theta_deficit,real128)<e%theta_deficit.or. &
      real(q%gap,real128)<e%gap.or.q%root_age<e%root_age.or.q%front_derivative<e%front_derivative)return
    if(real(q%moisture_range,real128)<=e%moisture_range)return
    if(real(q%theta_deficit,real128)+e%theta_deficit>real(q%moisture_range,real128)-e%moisture_range)return
    wall=reference_disc(real(q%wall,real128),e%wall);deficit=reference_disc(real(q%theta_deficit,real128),e%theta_deficit)
    denom=reference_disc(real(q%moisture_range,real128),e%moisture_range);gap=reference_disc(real(q%gap,real128),e%gap)
    head=reference_disc(real(q%head_difference,real128),e%head_difference)
    R=reference_disc(q%root_age,e%root_age);Fd=reference_disc(q%front_derivative,e%front_derivative)
    ! The exact positive Jacobian cancels the sorption 1/(2r) before
    ! evaluation. At r=0 this is the finite weighted limit, not a density.
    PhiD=wall*real(q%smax,real128)*reference_disc_power(gap/denom,real(q%alpha,real128))*Fd
    moisture=real(q%parallel,real128)+(1._real128-real(q%parallel,real128))* &
      (1._real128-reference_disc_power(deficit/denom,real(q%alpha,real128)))
    DarcyD=2._real128*R*Fd*(reference_disc(8._real128)*real(q%shape,real128)*real(q%nominal,real128)* &
      real(q%conductivity,real128)/(reference_disc(real(q%diameter,real128))*real(q%diameter,real128))* &
      moisture*head)
    if(.not.PhiD%valid.or..not.DarcyD%valid)then
      result%status=4;return
    endif
    if(max(abs(PhiD%c),abs(DarcyD%c))>real(huge(1d0),real128))then
      result%status=4;return
    endif
    phi=real(PhiD%c,real64);darcy=real(DarcyD%c,real64)
    ep=abs(real(phi,real128)-PhiD%c)+PhiD%r
    ed=abs(real(darcy,real128)-DarcyD%c)+DarcyD%r
    ep=ep+4096*epsilon(1._real128)*max(abs(real(phi,real128)),reference_disc_upper(PhiD))
    ed=ed+4096*epsilon(1._real128)*max(abs(real(darcy,real128)),reference_disc_upper(DarcyD))
    if(.not.all(ieee_is_finite([ep,ed])))then
      result%status=4;return
    endif
    result%phi=phi;result%darcy=darcy;result%rate=max(phi,darcy)
    result%phi_error=ep;result%darcy_error=ed;result%rate_error=max(ep,ed)*(1+4096*epsilon(1._real128))
    if(real(phi,real128)-ep>real(darcy,real128)+ed)result%winner=1
    if(real(darcy,real128)-ed>real(phi,real128)+ep)result%winner=2
    result%available=.true.;result%status=1
  end subroutine
end module
