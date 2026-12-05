module mod_ppa_wu05a15_exchange_derivative
  use, intrinsic :: iso_fortran_env, only: real64
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  use mod_ppa_wu05a6_rate_bundle, only: macropore_rate_bundle_request_t, macropore_rate_bundle_result_t
  use mod_ppa_wu05a6_unsat_absorption_rate,only:evaluate_unsat_darcy_dqdh
  implicit none
  private

  real(real64),parameter :: RATE_THRESHOLD=1.0e-7_real64
  real(real64),parameter :: HEAD_DIFFERENCE_THRESHOLD=1.0e-14_real64

  type,public :: macropore_exchange_derivative_result_t
    logical :: valid=.false.
    logical :: perched_derivative_included=.false.
    real(real64),allocatable :: unsaturated_dqdh(:,:)
    real(real64),allocatable :: main_saturated_dqdh(:,:)
    real(real64),allocatable :: total_dqdh_node(:)
    real(real64),allocatable :: storage_left(:,:),storage_right(:,:),storage_diagonal_restore(:)
  end type macropore_exchange_derivative_result_t

  public :: evaluate_macropore_exchange_derivative

contains

  subroutine evaluate_macropore_exchange_derivative(request,rates,capacity,result,include_perched)
    type(macropore_rate_bundle_request_t),intent(in)::request
    type(macropore_rate_bundle_result_t),intent(in)::rates
    real(real64),intent(in)::capacity(:)
    type(macropore_exchange_derivative_result_t),intent(out)::result

    logical,intent(in),optional::include_perched
    logical::perched_enabled
    integer::nd,n,id,ic,ic_top,ic_bottom,rank_count
    real(real64)::qout,denom,hmp,delh,qexc,ddelh,inflow_total,local_inflow,limiter_factor,partial_fraction,partial_level_coefficient
    real(real64),allocatable::perched_dqdh(:,:),rank_left(:,:),rank_right(:,:)
    logical::partial_top
    logical::projection_ok

    result=macropore_exchange_derivative_result_t()
    perched_enabled=.false.
    if(present(include_perched))perched_enabled=include_perched
    if(.not.rates%valid)return
    if(.not.request%unsaturated%valid())return
    if(.not.request%matrix_sat%valid())return

    nd=request%unsaturated%sorptivity%num_domains
    n=request%unsaturated%sorptivity%num_nodes
    if(size(capacity)/=n)return
    if(any(.not.ieee_is_finite(capacity)))return
    if(any(capacity<0.0_real64))return

    if(.not.allocated(rates%qout_unsat_rate) .or. .not.allocated(rates%qout_sat_rate) .or. &
       .not.allocated(rates%qin_matrix_sat_rate))return
    if(any(shape(rates%qout_unsat_rate)/=[nd,n]) .or. &
       any(shape(rates%qout_sat_rate)/=[nd,n]) .or. &
       any(shape(rates%qin_matrix_sat_rate)/=[nd,n]))return

    allocate(result%unsaturated_dqdh(nd,n),result%main_saturated_dqdh(nd,n),result%total_dqdh_node(n))
    result%unsaturated_dqdh=0.0_real64
    result%main_saturated_dqdh=0.0_real64
    result%total_dqdh_node=0.0_real64
    allocate(perched_dqdh(nd,n));perched_dqdh=0.0_real64
    partial_level_coefficient=0.0_real64

    if(request%hydraulic_potential_wall)then
      ! Existing fraction projection is exact on its fixed-geometry interior
      ! branches for either limiter policy. Cross-domain redistribution needs
      ! its own coupled tangent; do not report an incomplete one as available.
      if(rates%limiter%redistributed_total_cm/=0d0)return
      if(.not.rates%hydraulic_wall_tangent%valid)return
      if(.not.allocated(rates%hydraulic_wall_tangent%upper_head).or. &
        .not.allocated(rates%hydraulic_wall_tangent%upper_theta).or. &
        .not.allocated(rates%hydraulic_wall_tangent%lower_head).or. &
        .not.allocated(rates%hydraulic_wall_tangent%incoming_head))return
      if(any(shape(rates%hydraulic_wall_tangent%upper_head)/=[nd,n]).or. &
        any(shape(rates%hydraulic_wall_tangent%upper_theta)/=[nd,n]).or. &
        any(shape(rates%hydraulic_wall_tangent%lower_head)/=[nd,n]).or. &
        any(shape(rates%hydraulic_wall_tangent%incoming_head)/=[nd,n]))return
      do id=1,nd
        result%unsaturated_dqdh(id,:)=rates%limiter%outflow_fraction(id)* &
          (rates%hydraulic_wall_tangent%upper_head(id,:)+rates%hydraulic_wall_tangent%upper_theta(id,:)*capacity)
        result%main_saturated_dqdh(id,:)=rates%limiter%outflow_fraction(id)* &
          rates%hydraulic_wall_tangent%lower_head(id,:)-rates%limiter%inflow_fraction(id)* &
          rates%hydraulic_wall_tangent%incoming_head(id,:)
      enddo
      result%total_dqdh_node=sum(result%unsaturated_dqdh+result%main_saturated_dqdh,dim=1)
      call project_conservative_storage_diagonal(request,rates,perched_dqdh,result,projection_ok)
      if(.not.projection_ok)return
      result%valid=all(ieee_is_finite(result%total_dqdh_node))
      return
    endif

    ! Exact B1.11 ABSORPTION(2), standard swabs=1 route.
    do id=1,nd
      ic_bottom=min(request%unsaturated%sorptivity%bottom_domain(id), &
           request%unsaturated%sorptivity%matrix_top_saturated_node-1)
      if(request%consistent_matrix_phase)ic_bottom=request%unsaturated%sorptivity%bottom_domain(id)
      if(request%unsaturated%sorptivity%swmbf==2 .and. id==1)then
        ic_top=request%unsaturated%sorptivity%top_node
      else
        ic_top=request%unsaturated%sorptivity%top_water_node(id)
      end if
      if(ic_bottom<ic_top)cycle

      do ic=ic_top,ic_bottom
        if(request%consistent_matrix_phase)then
          if(request%unsaturated%pressure_head(ic)>=0d0)cycle
        else if(request%unsaturated%sorptivity%perched_active)then
          if(ic>=request%unsaturated%sorptivity%perched_top_node .and. &
             ic<=request%unsaturated%sorptivity%perched_bottom_node)cycle
        end if

        qout=rates%qout_unsat_rate(id,ic)
        if(qout<=RATE_THRESHOLD)cycle

        if(rates%unsaturated%selected_by_sorptivity(id,ic))then
          denom=rates%unsaturated%seed_theta_ref(id,ic)-request%unsaturated%sorptivity%theta(ic)
          if(abs(denom)<=HEAD_DIFFERENCE_THRESHOLD)return
          result%unsaturated_dqdh(id,ic)= -qout*request%unsaturated%sorptivity%sorptivity_alpha(ic) / &
               denom*capacity(ic)
        else
          if(ic<=request%unsaturated%sorptivity%top_water_node(id).and..not.request%unsaturated%wet_wall_darcy)cycle
          call evaluate_unsat_darcy_dqdh(request%unsaturated,id,ic,capacity(ic),qout, &
            result%unsaturated_dqdh(id,ic),projection_ok)
          if(.not.projection_ok)return
        end if
      end do
    end do

    ! Exact B1.11 MACRORATE derivative section calls SATFLOW(4) only for the
    ! ordinary/main saturated matrix zone. Perched QInIntSat is deliberately
    ! absent from dFdhMp and therefore contributes zero here.
    do id=1,nd
      if(request%matrix_sat%bottom_domain(id)<request%matrix_sat%matrix_top_saturated_node .or. &
         request%matrix_sat%matrix_bottom_saturated_node<=0)cycle
      ic_bottom=min(request%matrix_sat%bottom_domain(id),request%matrix_sat%matrix_bottom_saturated_node)

      do ic=request%matrix_sat%matrix_top_saturated_node,ic_bottom
        hmp=request%matrix_sat%macro_reference_level(id)-request%matrix_sat%z(ic)
        if(hmp<1.0e-8_real64)hmp=0.0_real64
        delh=hmp-request%matrix_sat%matrix_head(ic)
        if(hmp<1.0e-8_real64 .and. delh>0.0_real64)delh=0.0_real64
        if(.not.request%matrix_sat%continuous_head_difference.and.abs(delh)<1.0e-8_real64)delh=0.0_real64
        if(request%matrix_sat%matrix_head(ic)<0.0_real64)delh=0.0_real64

        if(abs(delh)>HEAD_DIFFERENCE_THRESHOLD.or. &
          (request%matrix_sat%continuous_head_difference.and.delh/=0d0))then
          qexc=rates%qout_sat_rate(id,ic)-rates%qin_matrix_sat_rate(id,ic)
          result%main_saturated_dqdh(id,ic)= -qexc/delh
        else if(request%matrix_sat%continuous_head_difference.and.delh==0d0.and.hmp>0d0.and. &
          request%matrix_sat%matrix_head(ic)>=0d0)then
          if(rates%limiter%inflow_fraction(id)==1d0.and.rates%limiter%outflow_fraction(id)==1d0)then
            ! One admissible zero-difference branch: matrix to macro. For
            ! full wet contact both one-sided Darcy slopes are identical.
            partial_fraction=1d0
            if(ic==request%matrix_sat%matrix_top_saturated_node.and.request%matrix_sat%matrix_partial_top_active) &
              partial_fraction=(request%matrix_sat%matrix_level-request%matrix_sat%z(ic)+ &
                .5d0*request%matrix_sat%dz(ic))/request%matrix_sat%dz(ic)
            result%main_saturated_dqdh(id,ic)=-request%matrix_sat%flow_reduction * &
              request%matrix_sat%cdarcy(id,ic)*partial_fraction
          endif
        end if
      end do
    end do

    result%total_dqdh_node=sum(result%unsaturated_dqdh+result%main_saturated_dqdh,dim=1)
    result%perched_derivative_included=.false.
    ! Explicit numerical opt-in for local head dependence of
    ! matrix-to-macropore seepage in a perched saturated zone.
    ! The partial top includes the active water-level chain only for
    ! uncapped domains with an available recomputed level gradient.
    if(perched_enabled.and.request%unsaturated%sorptivity%perched_active)then
      if(.not.request%interflow_sat%valid().or..not.allocated(rates%qin_interflow_rate))return
      if(any(shape(rates%qin_interflow_rate)/=[nd,n]))return
      do id=1,nd
        if(request%interflow_sat%matrix_bottom_saturated_node<=0)cycle
        ic_top=request%interflow_sat%matrix_top_saturated_node
        ic_bottom=min(request%interflow_sat%bottom_domain(id),request%interflow_sat%matrix_bottom_saturated_node)
        do ic=ic_top,ic_bottom
          if(request%consistent_matrix_phase.and.request%interflow_sat%matrix_head(ic)>=0d0)then
            hmp=max(0d0,request%interflow_sat%macro_reference_level(id)-request%interflow_sat%z(ic))
            if(hmp<1d-8)hmp=0d0
            delh=hmp-request%interflow_sat%matrix_head(ic)
            if(hmp>0d0.and.delh>=0d0)then
              ! Disjoint perched infiltration has the same local Darcy slope.
              ! Its outflow stock factor is differentiated by the shared
              ! projection below, exactly once with the other local terms.
              partial_fraction=1d0
              if(ic==request%interflow_sat%top_macro_saturated_node(id)) &
                partial_fraction=request%interflow_sat%macro_saturated_fraction(id)
              perched_dqdh(id,ic)=-rates%limiter%outflow_fraction(id)*request%interflow_sat%flow_reduction * &
                request%interflow_sat%cdarcy(id,ic)*partial_fraction
              result%total_dqdh_node(ic)=result%total_dqdh_node(ic)+perched_dqdh(id,ic)
              result%perched_derivative_included=.true.
              cycle
            endif
          endif
          partial_top=ic==ic_top.and.request%interflow_sat%matrix_partial_top_active
          if(partial_top)then
            ! Differentiate only a qualified, uncapped active partial-top branch.
            if(.not.allocated(request%interflow_sat%matrix_level_gradient))cycle
            if(size(request%interflow_sat%matrix_level_gradient)/=n)return
            if(any(.not.ieee_is_finite(request%interflow_sat%matrix_level_gradient)))return
            if(.not.allocated(rates%limiter%inflow_fraction).or..not.allocated(rates%limiter%outflow_fraction))return
            if(rates%limiter%inflow_fraction(id)/=1d0.or.rates%limiter%outflow_fraction(id)/=1d0)cycle
            partial_fraction=(request%interflow_sat%matrix_level-request%interflow_sat%z(ic)+ &
              .5d0*request%interflow_sat%dz(ic))/request%interflow_sat%dz(ic)
            if(.not.ieee_is_finite(partial_fraction).or.partial_fraction<=0d0)cycle
          endif
          hmp=request%interflow_sat%macro_reference_level(id)-request%interflow_sat%z(ic)
          if(hmp<1.0e-8_real64)hmp=0.0_real64
          delh=hmp-request%interflow_sat%matrix_head(ic)
          if(request%interflow_sat%matrix_head(ic)<0.0_real64)cycle
          if(request%interflow_sat%continuous_head_difference)then
            if(delh>=0d0)cycle
          else
            if(delh>=-HEAD_DIFFERENCE_THRESHOLD)cycle
          endif
          if(rates%qin_interflow_rate(id,ic)<=0.0_real64)cycle
          limiter_factor=1.0_real64
          if(allocated(rates%limiter%inflow_fraction))then
            if(size(rates%limiter%inflow_fraction)/=nd)return
            if(any(.not.ieee_is_finite(rates%limiter%inflow_fraction)).or. &
               any(rates%limiter%inflow_fraction<0.0_real64).or. &
               any(rates%limiter%inflow_fraction>1.0_real64))return
            if(rates%limiter%inflow_fraction(id)<1.0_real64.and. &
               .not.request%limiter%conservative_storage_bounds)then
              ! A capped domain shares its available storage among all
              ! inflows. Differentiate this factor for a local interior
              ! perched inflow, retaining the existing diagonal solver.
              ! Cases with another local exchange remain on the prior
              ! Jacobian until their coupled derivative is qualified.
              if(rates%qout_unsat_rate(id,ic)/=0.0_real64.or.rates%qout_sat_rate(id,ic)/=0.0_real64.or. &
                 rates%qin_matrix_sat_rate(id,ic)/=0.0_real64)cycle
              if(.not.allocated(rates%saturated%qin_interflow_rate).or. &
                 .not.allocated(rates%saturated%qin_matrix_sat_rate))return
              if(.not.allocated(request%limiter%potential_top_vertical_cm).or. &
                 .not.allocated(request%limiter%potential_top_lateral_cm))return
              if(any(shape(rates%saturated%qin_interflow_rate)/=[nd,n]).or. &
                 any(shape(rates%saturated%qin_matrix_sat_rate)/=[nd,n]))return
              if(size(request%limiter%potential_top_vertical_cm)/=nd.or. &
                 size(request%limiter%potential_top_lateral_cm)/=nd)return
              inflow_total=request%limiter%potential_top_vertical_cm(id)+ &
                request%limiter%potential_top_lateral_cm(id)+request%interflow_sat%step_duration * &
                (sum(rates%saturated%qin_interflow_rate(id,:))+sum(rates%saturated%qin_matrix_sat_rate(id,:)))
              local_inflow=request%interflow_sat%step_duration*rates%saturated%qin_interflow_rate(id,ic)
              if(.not.ieee_is_finite(inflow_total).or.inflow_total<=0.0_real64.or. &
                 .not.ieee_is_finite(local_inflow).or.local_inflow<0.0_real64)return
              if(local_inflow>inflow_total+64.0_real64*epsilon(1.0_real64)*max(1.0_real64,inflow_total))return
              limiter_factor=max(0.0_real64,min(1.0_real64,1.0_real64-local_inflow/inflow_total))
            end if
          end if
          perched_dqdh(id,ic)=limiter_factor*rates%qin_interflow_rate(id,ic)/delh
          result%total_dqdh_node(ic)=result%total_dqdh_node(ic)+perched_dqdh(id,ic)
          if(partial_top)partial_level_coefficient=partial_level_coefficient+ &
            rates%qin_interflow_rate(id,ic)/(partial_fraction*request%interflow_sat%dz(ic))
          result%perched_derivative_included=.true.
        end do
      end do
    end if

    if(request%limiter%conservative_storage_bounds)then
      call project_conservative_storage_diagonal(request,rates,perched_dqdh,result,projection_ok)
      if(.not.projection_ok)return
    end if
    if(partial_level_coefficient/=0d0)then
      ! Dq=diag(local+restore)-left*right^T. The new rank includes its
      ! diagonal already; do not add it to local or diagonal_restore again.
      rank_count=0
      if(allocated(result%storage_left))rank_count=size(result%storage_left,2)
      allocate(rank_left(n,rank_count+1),rank_right(n,rank_count+1));rank_left=0d0;rank_right=0d0
      if(rank_count>0)then
        rank_left(:,1:rank_count)=result%storage_left;rank_right(:,1:rank_count)=result%storage_right
      endif
      rank_left(request%interflow_sat%matrix_top_saturated_node,rank_count+1)=partial_level_coefficient
      rank_right(:,rank_count+1)=request%interflow_sat%matrix_level_gradient
      call move_alloc(rank_left,result%storage_left);call move_alloc(rank_right,result%storage_right)
      if(.not.allocated(result%storage_diagonal_restore))then
        allocate(result%storage_diagonal_restore(n));result%storage_diagonal_restore=0d0
      endif
    endif
    result%valid=.true.
  end subroutine evaluate_macropore_exchange_derivative

  subroutine project_conservative_storage_diagonal(request,rates,perched_dqdh,result,ok)
    type(macropore_rate_bundle_request_t),intent(in)::request
    type(macropore_rate_bundle_result_t),intent(in)::rates
    real(real64),intent(in)::perched_dqdh(:,:)
    type(macropore_exchange_derivative_result_t),intent(inout)::result
    logical,intent(out)::ok
    real(real64)::dt,total,local_amount,factor
    integer::nd,n,id,ic
    ok=.false.;nd=request%limiter%num_domains;n=size(result%total_dqdh_node)
    if(.not.allocated(rates%limiter%inflow_fraction).or..not.allocated(rates%limiter%outflow_fraction))return
    if(size(rates%limiter%inflow_fraction)/=nd.or.size(rates%limiter%outflow_fraction)/=nd)return
    if(any(.not.ieee_is_finite(rates%limiter%inflow_fraction)).or. &
       any(.not.ieee_is_finite(rates%limiter%outflow_fraction)))return
    if(any(rates%limiter%inflow_fraction<0d0).or.any(rates%limiter%inflow_fraction>1d0).or. &
       any(rates%limiter%outflow_fraction<0d0).or.any(rates%limiter%outflow_fraction>1d0))return
    if(.not.allocated(rates%saturated%qin_interflow_rate).or. &
       .not.allocated(rates%saturated%qin_matrix_sat_rate).or. &
       .not.allocated(rates%saturated%qout_matrix_sat_rate).or. &
       .not.allocated(rates%unsaturated%selected_rate_cm_per_day))return
    if(any(shape(rates%saturated%qin_interflow_rate)/=[nd,n]).or. &
       any(shape(rates%saturated%qin_matrix_sat_rate)/=[nd,n]).or. &
       any(shape(rates%saturated%qout_matrix_sat_rate)/=[nd,n]).or. &
       any(shape(rates%unsaturated%selected_rate_cm_per_day)/=[nd,n]))return
    if(.not.allocated(request%limiter%potential_top_vertical_cm).or. &
       .not.allocated(request%limiter%potential_top_lateral_cm))return
    if(size(request%limiter%potential_top_vertical_cm)/=nd.or.size(request%limiter%potential_top_lateral_cm)/=nd)return
    allocate(result%storage_left(n,nd),result%storage_right(n,nd),result%storage_diagonal_restore(n))
    result%storage_left=0d0;result%storage_right=0d0;result%storage_diagonal_restore=0d0
    dt=request%matrix_sat%step_duration
    do id=1,nd
      if(request%hydraulic_potential_wall)then
        ! A clipped zero fraction has a constant inactive-side derivative;
        ! choose that admissible one-sided tangent at the clipping boundary.
        if(rates%limiter%inflow_fraction(id)==0d0.or.rates%limiter%outflow_fraction(id)==0d0)cycle
      endif
      if(rates%limiter%inflow_fraction(id)<1d0)then
        total=request%limiter%potential_top_vertical_cm(id)+request%limiter%potential_top_lateral_cm(id)+ &
          dt*sum(rates%saturated%qin_interflow_rate(id,:)+rates%saturated%qin_matrix_sat_rate(id,:))
      else if(rates%limiter%outflow_fraction(id)<1d0)then
        total=dt*sum(rates%saturated%qout_matrix_sat_rate(id,:)+rates%unsaturated%selected_rate_cm_per_day(id,:))
        if(id==1)total=total+rates%rapid%total_amount_cm
      else
        cycle
      end if
      if(.not.ieee_is_finite(total).or.total<=0d0)return
      do ic=1,n
        if(rates%limiter%inflow_fraction(id)<1d0)then
          local_amount=dt*(rates%saturated%qin_interflow_rate(id,ic)+rates%saturated%qin_matrix_sat_rate(id,ic))
        else
          local_amount=dt*(rates%saturated%qout_matrix_sat_rate(id,ic)+rates%unsaturated%selected_rate_cm_per_day(id,ic))
        end if
        if(.not.ieee_is_finite(local_amount).or.local_amount<0d0)return
        ! Differentiate the shared stock fraction. The numerator of an active
        ! inflow cap includes outgoing water; conversely an outflow cap includes
        ! incoming water. Hence the SAME local net-exchange derivative is
        ! multiplied by (1-local/total), including simultaneous local exchanges.
        ! Geometry, accepted storage and other-node heads are held fixed here.
        ! Component arrays retain frozen-fraction derivatives; only the total
        ! diagonal includes this limiter feedback. No process rate is changed.
        factor=max(0d0,min(1d0,1d0-local_amount/total))
        result%storage_left(ic,id)=1d0-factor
        result%storage_right(ic,id)=result%unsaturated_dqdh(id,ic)+result%main_saturated_dqdh(id,ic)+perched_dqdh(id,ic)
        result%storage_diagonal_restore(ic)=result%storage_diagonal_restore(ic)+ &
          result%storage_left(ic,id)*result%storage_right(ic,id)
        if(factor/=1d0)result%total_dqdh_node(ic)=result%total_dqdh_node(ic)+(factor-1d0)* &
          (result%unsaturated_dqdh(id,ic)+result%main_saturated_dqdh(id,ic)+perched_dqdh(id,ic))
      end do
    end do
    ok=all(ieee_is_finite(result%storage_left)).and.all(ieee_is_finite(result%storage_right)).and. &
      all(ieee_is_finite(result%storage_diagonal_restore))
  end subroutine project_conservative_storage_diagonal

end module mod_ppa_wu05a15_exchange_derivative
