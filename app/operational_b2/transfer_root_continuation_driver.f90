program transfer_continuation_actual
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_atmospheric_transfer
 implicit none
 type(b2_transfer_parameters_t)::p
 type(b2_transfer_geometry_t)::g
 type(b2_transfer_result_t)::y,repeat
 real(real64)::t(5),q(5),anchors(3),lower,upper,anchor,factor,tvref,delta,a
 integer::i,j,status
 character(40)::mode
 p%canopy_active=.true.;p%bonan_ground_and_beta=.true.
 p%height_m=10;p%lai=8.6934000000000005d0;p%source_height_m=(2d0/3+.123d0)*10
 p%reference_height_m=32.527808538669532d0;p%wind_m_s=.87080504728149144d0
 p%blh_m=19.204833984375d0;p%leaf_width_m=.05d0
 p%ground_air_layer_reference_m=.25d0;p%beta_lower=.2d0;p%beta_upper=.5d0
 t=[17.974800482594848d0,17.974800479369446d0,17.974800482594848d0,17.974800482594848d0,17.974800482594848d0]
 q=[12.885976974941839d0,12.885977134925199d0,12.885976974941839d0+1d-7, &
  12.885976974941839d0-1d-7,12.885976974941839d0]
 call prepare_b2_transfer_geometry(p,g,status)
 if(status/=0)stop 1
 call get_command_argument(1,mode)
 if(trim(mode)=='disabled')then
  do i=1,5
   call trial_b2_atmospheric_transfer(p,28.443009246572558d0,.01015301700681448d0,t(i),q(i)/1000,y,g)
   call words(y)
  enddo
  stop
 endif
 ! All THREE equilibria exist on the SAME actual input. No stability label is
 ! assigned here. A fixed caller-selected anchor keeps each local branch.
 anchors=[1.2327834266156967d0,1.2592297418917564d0,7.3824304734056732d0]
 p%stability_root_continuation=.true.
 do j=1,3
  p%stability_root_anchor_inv_m=anchors(j)
  call prepare_b2_transfer_geometry(p,g,status)
  if(status/=0)stop 9
  call observe_b2_stability_segment(g,lower,upper,anchor,status)
  if(status/=0.or.lower>=anchors(j).or.upper<=anchors(j))stop 10
  print *,'native_segment',j,lower,upper,anchor
  do i=1,5
   call trial_b2_atmospheric_transfer(p,28.443009246572558d0,.01015301700681448d0,t(i),q(i)/1000,y,g)
   if(y%status/=0.or..not.y%produced)stop 2
   if(abs(y%inv_obukhov_m-anchors(j))>1d-4)stop 3
   if(abs(y%stability_residual)>1d-13*max(1d0/p%reference_height_m,abs(y%inv_obukhov_m)))stop 4
   tvref=(28.443009246572558d0+273.15d0)*(1+.609133d0*.01015301700681448d0)
   delta=(t(i)+273.15d0)*(1+.609133d0*q(i)/1000)-tvref
   factor=-.4d0*9.80665d0*delta/tvref;a=y%ustar**3*y%ra
   if(abs((y%inv_obukhov_m*a-factor)-y%stability_residual*a)> &
    128*epsilon(1d0)*max(abs(factor),abs(y%inv_obukhov_m*a)))stop 11
   call trial_b2_atmospheric_transfer(p,28.443009246572558d0,.01015301700681448d0,t(i),q(i)/1000,repeat,g)
   if(any(transfer(pack(y),[0_int64],21)/=transfer(pack(repeat),[0_int64],21)))stop 5
   print *,j,i,y%inv_obukhov_m,y%ra,y%stability_residual
  enddo
 enddo
 ! Moving the factor above the low-branch maximum must NOT jump to the high
 ! branch, even though the unchanged global native search still finds a root.
 p%stability_root_anchor_inv_m=anchors(1)
 call prepare_b2_transfer_geometry(p,g,status)
 if(status/=0)stop 12
 call trial_b2_atmospheric_transfer(p,28.443009246572558d0,.01015301700681448d0,t(1),q(1)/1000-1d-5,y,g)
 if(y%produced.or.y%status/=B2_TRANSFER_SOLVE)stop 7
 p%stability_root_continuation=.false.
 call prepare_b2_transfer_geometry(p,g,status)
 if(status/=0)stop 17
 call trial_b2_atmospheric_transfer(p,28.443009246572558d0,.01015301700681448d0,t(1),q(1)/1000-1d-5,repeat,g)
 if(.not.repeat%produced)stop 13
 p%stability_root_continuation=.true.
 ! Preserve the existing neutral band verbatim even with a nonzero anchor.
 p%stability_root_anchor_inv_m=anchors(3)
 call prepare_b2_transfer_geometry(p,g,status)
 if(status/=0)stop 18
 call trial_b2_atmospheric_transfer(p,20d0,.01d0,20d0+5d-13,.01d0,y,g)
 p%stability_root_continuation=.false.
 call prepare_b2_transfer_geometry(p,g,status)
 if(status/=0)stop 19
 call trial_b2_atmospheric_transfer(p,20d0,.01d0,20d0+5d-13,.01d0,repeat,g)
 if(any(transfer(pack(y),[0_int64],21)/=transfer(pack(repeat),[0_int64],21)))stop 8
 p%stability_root_continuation=.true.
 ! A stale descriptor cannot silently select another anchor/recipe.
 call trial_b2_atmospheric_transfer(p,20d0,.01d0,20d0,.01d0,y,g)
 if(y%produced.or.y%status/=B2_TRANSFER_INPUT)stop 20
 p%stability_root_anchor_inv_m=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_atmospheric_transfer(p,28.443009246572558d0,.01015301700681448d0,t(1),q(1)/1000,y,g)
 if(y%produced.or.y%status/=B2_TRANSFER_INPUT)stop 6
 ! Real first-day sparse geometry, constructed valid node query: ordinary
 ! root motion well outside the failed25%window remains on its native segment.
 p%stability_root_anchor_inv_m=.0019026964640318682d0
 p%lai=.4848d0;p%wind_m_s=3.2086524179949589d0
 p%reference_height_m=30.25113990697136d0;p%blh_m=137.546142578125d0
 call prepare_b2_transfer_geometry(p,g,status)
 if(status/=0)stop 14
 call trial_b2_atmospheric_transfer(p,8.1015640884726281d0,.0046211010776460171d0,7d0,.0048d0,y,g)
 if(.not.y%produced)stop 15
 if(abs(y%inv_obukhov_m-p%stability_root_anchor_inv_m)<=.25d0*p%stability_root_anchor_inv_m)stop 16
 print *,'ordinary_sparse_geometry_large_root_motion',p%stability_root_anchor_inv_m,y%inv_obukhov_m,y%stability_residual
 print *,'PASS actual root branches; exact repeat; original residual; invalid anchor refused'
contains
 function pack(y)result(v)
  type(b2_transfer_result_t),intent(in)::y
  real(real64)::v(21)
  v=[y%ra,y%rb,y%rf,y%ustar,y%inv_obukhov_m,y%beta,y%displacement_m,y%schmidt, &
   y%source_height_m,y%reference_height_m,y%stability_residual,y%above_scalar_resistance,y%inside_scalar_resistance, &
   y%canopy_top_wind_m_s,y%reference_zeta,y%blh_m,y%beta_unbounded,y%ground_layer_height_m,y%ground_layer_wind_m_s, &
   y%ground_log_resistance,y%ground_canopy_resistance]
 end function
 subroutine words(y)
  type(b2_transfer_result_t),intent(in)::y
  print '(2(i0,1x),7(i0,1x),21(z16.16,1x))',y%status,y%iterations, &
   merge(1,0,[y%produced,y%extended_stable,y%outside_hf_range,y%reference_within_blh, &
   y%bonan_ground_layer_active,y%beta_was_bounded,y%sparse_beta_extension]),transfer(pack(y),[0_int64],21)
 end subroutine
end program
