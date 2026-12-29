module mod_macropore_hydraulic_wall_rates
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_hydraulic_wall_exchange,only:hydraulic_wall_request_t,hydraulic_wall_result_t, &
    evaluate_hydraulic_wall_exchange,hydraulic_unsaturated_wall_fraction
  use mod_ppa_wu05a6_unsat_absorption_rate,only:unsat_absorption_request_t,unsat_absorption_result_t
  use mod_ppa_wu05a6_sorptivity_rate,only:sorptivity_rate_request_t,sorptivity_rate_result_t, &
    evaluate_sorptivity_rate,evaluate_sorptivity_theta_tangent
  use mod_ppa_wu05a6_saturated_exchange_rate,only:saturated_exchange_request_t,saturated_dry_wall_conductance
  use mod_ppa_wu05a6_saturated_sources,only:saturated_sources_result_t
  implicit none
  private
  type,public::hydraulic_wall_tangent_t
    logical::valid=.false.
    real(real64),allocatable::upper_head(:,:),upper_theta(:,:),lower_head(:,:),incoming_head(:,:)
  end type
  public::evaluate_hydraulic_wall_rates
contains
  subroutine evaluate_hydraulic_wall_rates(unsat,sat,upper,lower,tangent)
    type(unsat_absorption_request_t),intent(in)::unsat
    type(saturated_exchange_request_t),intent(in)::sat
    type(unsat_absorption_result_t),intent(out)::upper
    type(saturated_sources_result_t),intent(out)::lower
    type(hydraulic_wall_tangent_t),intent(out)::tangent
    type(sorptivity_rate_request_t)::sorp_request
    type(sorptivity_rate_result_t)::sorp
    type(hydraulic_wall_request_t)::q
    type(hydraulic_wall_result_t)::r
    real(real64),allocatable::ds_dtheta(:,:)
    real(real64)::dt,deficit,power,dm_dtheta,delta,lower_derivative,lower_rate,upper_rate
    integer::n,nd,id,ic
    logical::ok
    upper=unsat_absorption_result_t();lower=saturated_sources_result_t();tangent=hydraulic_wall_tangent_t()
    if(.not.unsat%valid().or..not.sat%valid())return
    n=unsat%sorptivity%num_nodes;nd=unsat%sorptivity%num_domains;dt=unsat%sorptivity%step_duration
    if(sat%num_nodes/=n.or.sat%num_domains/=nd.or.sat%step_duration/=dt)return
    if(unsat%sorptivity%swmbf/=1.or.sat%flow_reduction/=unsat%sorptivity%flow_reduction)return
    sorp_request=unsat%sorptivity
    sorp_request%flow_reduction=1d0;sorp_request%matrix_top_saturated_node=n+1;sorp_request%perched_active=.false.
    ! Obtain the full-wall source law once. The reconstructed unsaturated
    ! contact fraction weights every cell, not only the top macro water cell.
    sorp_request%wet_fraction=1d0
    call evaluate_sorptivity_rate(sorp_request,sorp)
    call evaluate_sorptivity_theta_tangent(sorp_request,sorp,ds_dtheta,ok)
    if(.not.ok)return
    allocate(upper%sorptivity_amount_cm(nd,n),upper%darcy_amount_cm(nd,n),upper%selected_amount_cm(nd,n), &
      upper%selected_rate_cm_per_day(nd,n),upper%selected_by_sorptivity(nd,n),upper%end_event(nd,n))
    upper%sorptivity_amount_cm=0d0;upper%darcy_amount_cm=0d0;upper%selected_amount_cm=0d0
    upper%selected_rate_cm_per_day=0d0;upper%selected_by_sorptivity=.false.;upper%end_event=.true.
    upper%seed_sorptivity=sorp%seed_sorptivity;upper%seed_theta_ref=sorp%seed_theta_ref
    allocate(lower%qin_interflow_rate(nd,n),lower%qin_matrix_sat_rate(nd,n),lower%qout_matrix_sat_rate(nd,n), &
      lower%qexc_sat_to_matrix_rate(nd,n))
    lower%qin_interflow_rate=0d0;lower%qin_matrix_sat_rate=0d0;lower%qout_matrix_sat_rate=0d0
    lower%qexc_sat_to_matrix_rate=0d0
    allocate(tangent%upper_head(nd,n),tangent%upper_theta(nd,n),tangent%lower_head(nd,n),tangent%incoming_head(nd,n))
    tangent%upper_head=0d0;tangent%upper_theta=0d0;tangent%lower_head=0d0;tangent%incoming_head=0d0
    do ic=unsat%sorptivity%top_node,n
      deficit=max(0d0,unsat%sorptivity%theta_s(ic)-unsat%sorptivity%theta(ic))
      power=(deficit/(unsat%sorptivity%theta_s(ic)-unsat%sorptivity%theta_r(ic)))** &
        unsat%sorptivity%sorptivity_alpha(ic)
      q%unsaturated_mobility=unsat%sorp_fac_parallel(ic)+(1d0-unsat%sorp_fac_parallel(ic))*(1d0-power)
      dm_dtheta=0d0
      if(deficit>0d0)dm_dtheta=(1d0-unsat%sorp_fac_parallel(ic))*unsat%sorptivity%sorptivity_alpha(ic)*power/deficit
      q%matrix_head=unsat%pressure_head(ic);q%cell_elevation=unsat%elevation(ic)
      q%cell_thickness=unsat%sorptivity%dz(ic);q%flow_reduction=unsat%sorptivity%flow_reduction
      q%mobility_dhead=0d0;q%sorptivity_dhead=0d0
      do id=1,nd
        if(ic>unsat%sorptivity%bottom_domain(id))cycle
        q%macro_level=unsat%groundwater_level_domain(id)
        q%wet_conductance=unsat%shape_factor*8d0*unsat%sorptivity%domain_fraction(id,ic)* &
          unsat%sorptivity%dz(ic)*unsat%conductivity(ic)/unsat%sorptivity%diameter(ic)**2
        q%dry_conductance=saturated_dry_wall_conductance(sat,id,ic)
        q%full_wall_sorptivity_rate=sorp%rate_cm_per_day(id,ic)
        call evaluate_hydraulic_wall_exchange(q,r)
        if(.not.r%valid)return
        ! Match the exchange kernel: use local pressure before branch selection.
        delta=(q%macro_level-q%cell_elevation)-q%matrix_head
        lower_rate=q%flow_reduction*r%saturated_wet_darcy_rate
        upper_rate=q%flow_reduction*max(r%unsaturated_wet_darcy_rate,r%unsaturated_sorptivity_rate)
        upper%sorptivity_amount_cm(id,ic)=dt*r%unsaturated_sorptivity_rate
        upper%darcy_amount_cm(id,ic)=dt*r%unsaturated_wet_darcy_rate
        upper%selected_amount_cm(id,ic)=dt*upper_rate;upper%selected_rate_cm_per_day(id,ic)=upper_rate
        upper%selected_by_sorptivity(id,ic)=r%sorptivity_selected
        upper%end_event(id,ic)=.not.(r%sorptivity_selected.and.r%unsaturated_sorptivity_rate>1d-7)
        lower%qout_matrix_sat_rate(id,ic)=lower_rate;lower%qin_matrix_sat_rate(id,ic)=r%to_macro_rate
        lower%qexc_sat_to_matrix_rate(id,ic)=lower_rate-r%to_macro_rate
        lower_derivative=0d0
        if(delta>0d0)lower_derivative=q%flow_reduction*q%wet_conductance* &
          (-r%unsaturated_fraction_dhead*delta-(r%wet_fraction-r%unsaturated_wet_fraction))
        tangent%lower_head(id,ic)=lower_derivative
        tangent%upper_head(id,ic)=r%to_matrix_dhead-lower_derivative
        tangent%incoming_head(id,ic)=r%to_macro_dhead
        if(r%sorptivity_selected)then
          tangent%upper_theta(id,ic)=q%flow_reduction*r%unsaturated_wet_fraction*ds_dtheta(id,ic)
        else if(delta>0d0)then
          tangent%upper_theta(id,ic)=q%flow_reduction*q%wet_conductance*r%unsaturated_wet_fraction*delta*dm_dtheta
        endif
      enddo
    enddo
    upper%valid=.true.;lower%valid=.true.
    tangent%valid=all(ieee_is_finite(tangent%upper_head)).and.all(ieee_is_finite(tangent%upper_theta)).and. &
      all(ieee_is_finite(tangent%lower_head)).and.all(ieee_is_finite(tangent%incoming_head))
  end subroutine
end module
