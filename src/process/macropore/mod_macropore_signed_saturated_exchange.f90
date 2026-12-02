module mod_macropore_signed_saturated_exchange
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  ! Explicit single-domain P=1 configuration. No inferred anisotropy or
  ! reinterpretation of an unset legacy cdarcy coefficient is permitted.
  type,public::signed_saturated_config_t
    integer::swsep=0
    real(real64),allocatable::horizontal_conductivity(:),wet_wall_conductance(:)
  end type
  public::evaluate_signed_saturated_exchange
contains
  pure subroutine evaluate_signed_saturated_exchange(h,hp,height,wet,diameter,shape,kh,cdarcy,swsep,rate,valid, &
      physical_seepage_depth_cm)
    real(real64),intent(in)::h,hp,height,wet,diameter,shape,kh,cdarcy
    integer,intent(in)::swsep
    real(real64),intent(out)::rate
    logical,intent(out)::valid
    real(real64),intent(in),optional::physical_seepage_depth_cm
    real(real64)::intrinsic,dry,g,expected,seepage_depth
    valid=.false.;rate=0
    if(any(.not.ieee_is_finite([h,hp,height,wet,diameter,shape,kh,cdarcy])))return
    if(h<0.or.height<=0.or.wet<0.or.wet>height.or.diameter<=0.or.shape<=0.or.kh<0.or.cdarcy<0)return
    intrinsic=8*shape*kh/diameter**2;expected=intrinsic*height
    if(.not.ieee_is_finite(expected))return
    if(abs(cdarcy-expected)>16*epsilon(1d0)*max(abs(cdarcy),abs(expected)))return
    dry=height-wet
    ! A single-cell zone is the backwards-compatible component control.
    ! Composed physical zones must pass their actual complete depth, not
    ! silently restart vertical/radial resistance in every numerical cell.
    seepage_depth=dry
    if(present(physical_seepage_depth_cm))then
      if(.not.ieee_is_finite(physical_seepage_depth_cm))return
      if(physical_seepage_depth_cm<dry)return
      seepage_depth=physical_seepage_depth_cm
    endif
    if(swsep==1)then
      g=kh*dry/(diameter**2/8+seepage_depth**2+diameter*log(10d0)*seepage_depth/acos(-1d0))
    else
      g=16*shape*kh*dry/diameter**2
    endif
    rate=intrinsic*((hp-h)*wet-wet**2/2)-g*h
    valid=ieee_is_finite(rate)
  end subroutine
end module
