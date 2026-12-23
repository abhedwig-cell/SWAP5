module mod_macropore_hydraulic_wall_exchange
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  type,public::hydraulic_wall_request_t
    real(real64)::matrix_head=0d0,cell_elevation=0d0,cell_thickness=0d0,macro_level=0d0
    real(real64)::wet_conductance=0d0,dry_conductance=0d0
    real(real64)::unsaturated_mobility=1d0,mobility_dhead=0d0
    real(real64)::full_wall_sorptivity_rate=0d0,sorptivity_dhead=0d0
    real(real64)::flow_reduction=1d0
  end type
  type,public::hydraulic_wall_result_t
    logical::valid=.false.,sorptivity_selected=.false.
    real(real64)::to_matrix_rate=0d0,to_macro_rate=0d0
    real(real64)::to_matrix_dhead=0d0,to_macro_dhead=0d0
    real(real64)::wet_fraction=0d0,unsaturated_wet_fraction=0d0,unsaturated_fraction_dhead=0d0
    real(real64)::saturated_wet_darcy_rate=0d0,unsaturated_wet_darcy_rate=0d0,unsaturated_sorptivity_rate=0d0
  end type
  public::evaluate_hydraulic_wall_exchange,hydraulic_unsaturated_wall_fraction
contains
  pure subroutine evaluate_hydraulic_wall_exchange(q,r)
    type(hydraulic_wall_request_t),intent(in)::q
    type(hydraulic_wall_result_t),intent(out)::r
    real(real64)::bottom,top,matrix_level,delta,wet_length,wet_top,dry_bottom,dry_length
    real(real64)::fu,fw,dfu,lower,upper,sorp,dlower,dupper,dsorp,dry_rate,dry_derivative
    ! The result's default initialization applies on entry through INTENT(OUT).
    ! Check the individual scalars without packing a temporary array per cell.
    if(.not.ieee_is_finite(q%matrix_head).or..not.ieee_is_finite(q%cell_elevation).or. &
       .not.ieee_is_finite(q%cell_thickness).or..not.ieee_is_finite(q%macro_level).or. &
       .not.ieee_is_finite(q%wet_conductance).or..not.ieee_is_finite(q%dry_conductance).or. &
       .not.ieee_is_finite(q%unsaturated_mobility).or..not.ieee_is_finite(q%mobility_dhead).or. &
       .not.ieee_is_finite(q%full_wall_sorptivity_rate).or..not.ieee_is_finite(q%sorptivity_dhead).or. &
       .not.ieee_is_finite(q%flow_reduction))return
    if(q%cell_thickness<=0d0.or.min(q%wet_conductance,q%dry_conductance,q%full_wall_sorptivity_rate)<0d0)return
    if(q%unsaturated_mobility<0d0.or.q%unsaturated_mobility>1d0)return
    if(q%flow_reduction<0d0.or.q%flow_reduction>1d0)return
    bottom=q%cell_elevation-.5d0*q%cell_thickness
    top=q%cell_elevation+.5d0*q%cell_thickness
    matrix_level=q%matrix_head+q%cell_elevation
    delta=q%macro_level-matrix_level
    wet_top=min(top,max(bottom,q%macro_level))
    wet_length=min(q%cell_thickness,max(0d0,wet_top-bottom))
    fw=wet_length/q%cell_thickness
    fu=min(fw,max(0d0,(wet_top-max(bottom,matrix_level))/q%cell_thickness))
    dfu=0d0
    if(matrix_level>bottom.and.matrix_level<wet_top)dfu=-1d0/q%cell_thickness
    r%wet_fraction=fw;r%unsaturated_wet_fraction=fu;r%unsaturated_fraction_dhead=dfu
    dry_bottom=wet_top
    dry_length=min(q%cell_thickness-wet_length,max(0d0,matrix_level-dry_bottom))
    dry_rate=q%dry_conductance*(dry_length/q%cell_thickness)*(matrix_level-dry_bottom-.5d0*dry_length)
    dry_derivative=q%dry_conductance*(dry_length/q%cell_thickness)
    if(delta>0d0)then
      lower=q%wet_conductance*(fw-fu)*delta
      upper=q%wet_conductance*fu*delta*q%unsaturated_mobility
      sorp=q%full_wall_sorptivity_rate*fu
      dlower=q%wet_conductance*(-dfu*delta-(fw-fu))
      dupper=q%wet_conductance*((dfu*delta-fu)*q%unsaturated_mobility+fu*delta*q%mobility_dhead)
      dsorp=q%sorptivity_dhead*fu+q%full_wall_sorptivity_rate*dfu
      r%saturated_wet_darcy_rate=lower
      r%unsaturated_wet_darcy_rate=upper
      r%unsaturated_sorptivity_rate=sorp
      r%sorptivity_selected=sorp>upper
      r%to_matrix_rate=lower+max(upper,sorp)
      r%to_matrix_dhead=dlower+merge(dsorp,dupper,r%sorptivity_selected)
      ! This branch cannot contain a saturated matrix dry seepage face.
      if(dry_rate/=0d0)return
    else
      ! At equal potentials choose the incoming one-sided generalized tangent.
      r%to_macro_rate=-q%wet_conductance*fw*delta+dry_rate
      r%to_macro_dhead=q%wet_conductance*fw+dry_derivative
    endif
    r%to_matrix_rate=q%flow_reduction*r%to_matrix_rate
    r%to_macro_rate=q%flow_reduction*r%to_macro_rate
    r%to_matrix_dhead=q%flow_reduction*r%to_matrix_dhead
    r%to_macro_dhead=q%flow_reduction*r%to_macro_dhead
    r%valid=ieee_is_finite(r%to_matrix_rate).and.ieee_is_finite(r%to_macro_rate).and. &
      ieee_is_finite(r%to_matrix_dhead).and.ieee_is_finite(r%to_macro_dhead)
    if(min(r%to_matrix_rate,r%to_macro_rate)<0d0)r%valid=.false.
  end subroutine
  pure real(real64)function hydraulic_unsaturated_wall_fraction(h,z,dz,macro_level)result(fraction)
    real(real64),intent(in)::h,z,dz,macro_level
    real(real64)::bottom,top,wet_top,wet_fraction
    fraction=-1d0
    if(.not.all(ieee_is_finite([h,z,dz,macro_level])).or.dz<=0d0)return
    bottom=z-.5d0*dz;top=z+.5d0*dz
    wet_top=min(top,max(bottom,macro_level))
    wet_fraction=min(1d0,max(0d0,(wet_top-bottom)/dz))
    fraction=min(wet_fraction,max(0d0,(wet_top-max(bottom,h+z))/dz))
  end function
end module
