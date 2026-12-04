module mod_macropore_material_point_bounds
  use,intrinsic::iso_fortran_env,only:real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_material_exchange,only:macropore_material_point_law_t,evaluate_material_point_law
  use mod_macropore_reference_disc
  implicit none
  private
  type,public::material_point_error_t
    real(real128)::wall=0,theta_deficit=0,moisture_range=0,age=0,gap=0,head_difference=0
  end type
  type,public::material_point_bound_t
    logical::available=.false.
    integer::status=0,work_used=0,winner=0
    real(real64)::phi=0,darcy=0,rate=0
    real(real128)::phi_error=0,darcy_error=0,rate_error=0
  end type
  public::evaluate_bounded_material_point
contains
  subroutine evaluate_bounded_material_point(q,errors,result,work_limit)
    type(macropore_material_point_law_t),intent(in)::q
    type(material_point_error_t),intent(in)::errors
    type(material_point_bound_t),intent(out)::result
    integer,intent(in)::work_limit
    type(reference_disc_t)::wall,deficit,denom,age,gap,head,PhiD,DarcyD,moisture,bulk
    real(real64)::phi,darcy
    real(real128)::ep,ed
    logical::ok
    result=material_point_bound_t()
    if(work_limit<0.or.work_limit>20000)return
    result%work_used=1
    if(work_limit==0)then
      result%status=2;return
    endif
    if(.not.all(ieee_is_finite([errors%wall,errors%theta_deficit,errors%moisture_range, &
        errors%age,errors%gap,errors%head_difference])))return
    if(min(errors%wall,errors%theta_deficit,errors%moisture_range,errors%age,errors%gap,errors%head_difference)<0)return
    if(q%alpha<=0.or.q%alpha>1)then
      result%status=3;return
    endif
    call evaluate_material_point_law(q,phi,darcy,ok)
    if(.not.ok)return
    wall=reference_disc(real(q%wall,real128),errors%wall)
    deficit=reference_disc(real(q%theta_deficit,real128),errors%theta_deficit)
    denom=reference_disc(real(q%moisture_range,real128),errors%moisture_range)
    age=reference_disc(real(q%age,real128),errors%age)
    gap=reference_disc(real(q%gap,real128),errors%gap)
    head=reference_disc(real(q%head_difference,real128),errors%head_difference)
    PhiD=wall*real(q%smax,real128)*reference_disc_power(gap/denom,real(q%alpha,real128))/ &
      (2._real128*reference_disc_power(age,.5_real128))
    moisture=real(q%parallel,real128)+(1._real128-real(q%parallel,real128))* &
      (1._real128-reference_disc_power(deficit/denom,real(q%alpha,real128)))
    bulk=reference_disc(8._real128)*real(q%shape,real128)*real(q%nominal,real128)*real(q%conductivity,real128)/ &
      (reference_disc(real(q%diameter,real128))*real(q%diameter,real128))*moisture
    DarcyD=bulk*head
    if(.not.PhiD%valid.or..not.DarcyD%valid)then
      result%status=4;return
    endif
    ep=abs(real(phi,real128)-PhiD%c)+PhiD%r
    ed=abs(real(darcy,real128)-DarcyD%c)+DarcyD%r
    ep=ep+4096*epsilon(1._real128)*max(abs(real(phi,real128)),reference_disc_upper(PhiD))
    ed=ed+4096*epsilon(1._real128)*max(abs(real(darcy,real128)),reference_disc_upper(DarcyD))
    if(.not.all(ieee_is_finite([ep,ed])))then
      result%status=4;return
    endif
    result%phi=phi;result%darcy=darcy;result%rate=max(phi,darcy)
    result%phi_error=ep;result%darcy_error=ed
    ! max is1-Lipschitz in the infinity norm, including an uncertain switch.
    result%rate_error=max(ep,ed)*(1+4096*epsilon(1._real128))
    if(real(phi,real128)-ep>real(darcy,real128)+ed)result%winner=1
    if(real(darcy,real128)-ed>real(phi,real128)+ep)result%winner=2
    result%available=.true.;result%status=1
  end subroutine
end module
