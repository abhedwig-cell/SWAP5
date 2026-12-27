module mod_macropore_standard_rate_adapter
  use, intrinsic :: iso_fortran_env, only: real64
  use mod_ppa_wu05a6_rapid_drain_rate, only: derive_rapid_volume_under_drain
  use mod_soil_water_solver_contract, only: soil_water_physical_state_t
  use mod_macropore_continuation_state, only: macropore_continuation_state_t
  use mod_ppa_wu05a5_multi_domain_process, only: macropore_geometry_result_t
  use mod_ppa_wu05a6_rate_bundle, only: macropore_rate_bundle_request_t
  use mod_ppa_wu05a6_sorptivity_history, only: sorptivity_history_update_request_t
  use mod_macropore_standard_storage, only: macropore_standard_storage_view_t
  use mod_macropore_matrix_zone_view, only: matrix_saturated_zone_view_t, matrix_perched_zone_view_t, &
       derive_matrix_saturated_zone_view, derive_matrix_perched_zone_view
  implicit none
  private
  ! Compatibility re-exports; enter the independent hydraulic view directly.
  public :: matrix_saturated_zone_view_t, matrix_perched_zone_view_t
  public :: derive_matrix_saturated_zone_view, derive_matrix_perched_zone_view

  public :: prepare_standard_macropore_rate_request
  public :: prepare_standard_sorptivity_history_request

contains

  subroutine prepare_standard_macropore_rate_request(template,accepted_macro,geometry,macro_view, &
       matrix,z,dz,step_duration,request,matrix_view,ok)
    type(macropore_rate_bundle_request_t),intent(in)::template
    type(macropore_continuation_state_t),intent(in)::accepted_macro
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_standard_storage_view_t),intent(in)::macro_view
    type(soil_water_physical_state_t),intent(in)::matrix
    real(real64),intent(in)::z(:),dz(:),step_duration
    type(macropore_rate_bundle_request_t),intent(out)::request
    type(matrix_saturated_zone_view_t),intent(out)::matrix_view
    logical,intent(out)::ok

    type(matrix_perched_zone_view_t)::perched_view
    integer::id,n,nd,topw
    real(real64)::volume_under_drain
    logical::rapid_view_ok

    ok=.false.
    if(.not.accepted_macro%ready() .or. .not.geometry%valid .or. .not.macro_view%valid)return
    n=accepted_macro%num_nodes
    nd=accepted_macro%num_domains
    if(matrix%active_nodes/=n .or. size(z)/=n .or. size(dz)/=n .or. step_duration<=0.0_real64)return

    ! Dynamic A9 top input and A10 rapid drainage are both composed from
    ! immutable configuration plus current accepted/candidate hydraulic views.

    call derive_matrix_saturated_zone_view(matrix,z,dz,matrix_view)
    if(.not.matrix_view%valid)return

    request=template

    request%unsaturated%sorptivity%step_duration=step_duration
    request%unsaturated%sorptivity%theta=matrix%water_content
    request%unsaturated%pressure_head=matrix%pressure_head
    request%unsaturated%sorptivity%history_sorptivity=accepted_macro%sorptivity
    request%unsaturated%sorptivity%history_theta_ref=accepted_macro%theta_sorption_ref
    request%unsaturated%sorptivity%history_absorption_time=accepted_macro%absorption_time
    request%unsaturated%sorptivity%bottom_domain=geometry%bottom_domain
    request%unsaturated%sorptivity%top_water_node=macro_view%top_water_node
    request%unsaturated%sorptivity%wet_fraction=macro_view%wet_fraction
    request%unsaturated%groundwater_level_domain=macro_view%water_level_cm

    perched_view=matrix_perched_zone_view_t()
    perched_view%valid=.true.
    if(template%perched_detection_enabled)then
      call derive_matrix_perched_zone_view(matrix,template%unsaturated%sorptivity%theta_s,z,dz,matrix_view, &
           template%critical_under_saturated_volume_cm,perched_view,template%perched_surface_connection)
      if(.not.perched_view%valid)return
    end if
    request%unsaturated%sorptivity%perched_active=perched_view%active
    request%unsaturated%sorptivity%perched_top_node=perched_view%top_node
    request%unsaturated%sorptivity%perched_bottom_node=perched_view%bottom_node
    if(matrix_view%active)then
      request%unsaturated%sorptivity%matrix_top_saturated_node=matrix_view%top_node
    else
      request%unsaturated%sorptivity%matrix_top_saturated_node=n+1
    end if
    request%interflow_sat%step_duration=step_duration
    if(perched_view%active)then
      request%interflow_sat%matrix_top_saturated_node=perched_view%top_node
      request%interflow_sat%matrix_bottom_saturated_node=perched_view%bottom_node
      request%interflow_sat%matrix_partial_top_active=perched_view%partial_top_active
      request%interflow_sat%matrix_level=perched_view%water_level_cm
      request%interflow_sat%matrix_level_gradient=perched_view%water_level_gradient
    else
      request%interflow_sat%matrix_top_saturated_node=1
      request%interflow_sat%matrix_bottom_saturated_node=0
      request%interflow_sat%matrix_partial_top_active=.false.
      request%interflow_sat%matrix_level=0.0_real64
      if(allocated(request%interflow_sat%matrix_level_gradient))deallocate(request%interflow_sat%matrix_level_gradient)
    end if
    request%interflow_sat%matrix_head=matrix%pressure_head
    request%interflow_sat%bottom_domain=geometry%bottom_domain

    request%matrix_sat%step_duration=step_duration
    request%matrix_sat%matrix_partial_top_active=.true.
    request%matrix_sat%matrix_level=matrix%groundwater_level
    request%matrix_sat%matrix_head=matrix%pressure_head
    request%matrix_sat%bottom_domain=geometry%bottom_domain
    if(matrix_view%active)then
      request%matrix_sat%matrix_top_saturated_node=matrix_view%top_node
      request%matrix_sat%matrix_bottom_saturated_node=matrix_view%bottom_node
    else
      request%matrix_sat%matrix_top_saturated_node=1
      request%matrix_sat%matrix_bottom_saturated_node=0
    end if

    do id=1,nd
      topw=macro_view%top_water_node(id)
      request%interflow_sat%top_macro_saturated_node(id)=topw
      request%interflow_sat%macro_saturated_fraction(id)=macro_view%wet_fraction(id,topw)
      request%interflow_sat%macro_reference_level(id)=macro_view%water_level_cm(id)
      request%matrix_sat%top_macro_saturated_node(id)=topw
      request%matrix_sat%macro_saturated_fraction(id)=macro_view%wet_fraction(id,topw)
      request%matrix_sat%macro_reference_level(id)=macro_view%water_level_cm(id)
    end do

    request%rapid%step_duration=step_duration
    request%rapid%bottom_domain_node=geometry%bottom_domain(1)
    request%rapid%top_water_node=macro_view%top_water_node(1)
    request%rapid%saturated_top_fraction=macro_view%wet_fraction(1,macro_view%top_water_node(1))
    request%rapid%water_level_cm=macro_view%water_level_cm(1)
    request%rapid%domain_bottom_cm=z(geometry%bottom_domain(1))-0.5_real64*dz(geometry%bottom_domain(1))
    if(matrix%ponding_depth < -1.0e-10_real64)return
    request%rapid%ponding_cm=max(0.0_real64,matrix%ponding_depth)
    request%rapid%water_storage_cm=sum(accepted_macro%water_domain_cp(1,:))
    request%rapid%volume_main_domain_cp=geometry%volume_domain_cp(1,:)
    if(request%rapid%enabled)then
      call derive_rapid_volume_under_drain(request%rapid%drain_level_cm,z,dz,geometry%volume_domain_cp(1,:), &
           geometry%top_node,geometry%bottom_domain(1),volume_under_drain,rapid_view_ok)
      if(.not.rapid_view_ok)return
      request%rapid%volume_under_drain_cm=volume_under_drain
    else
      request%rapid%volume_under_drain_cm=0.0_real64
    end if

    request%limiter%accepted_storage_cm=sum(accepted_macro%water_domain_cp,dim=2)
    request%limiter%maximum_storage_cm=sum(geometry%volume_domain_cp,dim=2)
    request%limiter%redistribution_capacity_cm=max(0.0_real64, &
         request%limiter%maximum_storage_cm-request%limiter%accepted_storage_cm)

    ok=request%unsaturated%valid() .and. request%interflow_sat%valid() .and. &
         request%matrix_sat%valid() .and. request%rapid%valid() .and. request%limiter%valid()
  end subroutine prepare_standard_macropore_rate_request



  subroutine prepare_standard_sorptivity_history_request(template,geometry,macro_view,matrix_view,step_duration,request,ok)
    type(sorptivity_history_update_request_t),intent(in)::template
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_standard_storage_view_t),intent(in)::macro_view
    type(matrix_saturated_zone_view_t),intent(in)::matrix_view
    real(real64),intent(in)::step_duration
    type(sorptivity_history_update_request_t),intent(out)::request
    logical,intent(out)::ok

    ok=.false.
    if(.not.geometry%valid .or. .not.macro_view%valid .or. step_duration<=0.0_real64)return
    request=template
    request%step_duration=step_duration
    request%bottom_domain=geometry%bottom_domain
    request%top_water_node=macro_view%top_water_node
    request%wet_fraction=macro_view%wet_fraction
    if(matrix_view%active)then
      request%matrix_top_saturated_node=matrix_view%top_node
    else
      request%matrix_top_saturated_node=geometry%num_nodes+1
    end if
    ok=request%valid()
  end subroutine prepare_standard_sorptivity_history_request

end module mod_macropore_standard_rate_adapter
