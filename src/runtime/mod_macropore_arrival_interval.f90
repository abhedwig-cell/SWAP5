! Composition inside the existing native material architecture. This service
! is trial-only until the runtime/FMR adapter explicitly consumes its receipt.
module mod_macropore_arrival_interval
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_soil_water_solver_contract
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_signed_saturated_exchange,only:signed_saturated_config_t
  use mod_macropore_arrival_location
  use mod_macropore_arrival_preparation
  use mod_macropore_arrival_phase_path
  use mod_macropore_pooled_material_provider,only:pooled_material_step_t,execute_pooled_material_step
  implicit none
  private
  type,public::arrival_interval_t
    private
    logical::valid=.false.
    type(macropore_continuation_state_t)::macro
    type(soil_water_physical_state_t)::matrix
    type(arrival_preparation_t)::arrival
    type(arrival_phase_path_t)::phase_path
    real(real64)::begin_day=0,end_day=0,arrival_day=0,rate(2)=0,rows(2)=0,macro_row=0,inventory=0
  contains
    procedure::ready=>arrival_interval_ready
    procedure::snapshot=>arrival_interval_snapshot
    procedure::event_snapshots=>arrival_interval_event_snapshots
  end type
  type,public::arrival_interval_report_t
    logical::valid=.false.
    real(real64)::whole_source_error_cm=0
    integer::status=3,work_used=0,remainder_work=0,linear_solves=0
    character(48)::stage='interval-input'
    type(arrival_location_report_t)::location
    type(arrival_phase_path_report_t)::phase_path
    ! Genuine native diagnostics of the remainder only; never relabelled as
    ! an ordinary solve of the complete event-containing interval.
    type(soil_water_solver_diagnostics_t)::remainder_diagnostics
  end type
  public::execute_arrival_material_interval
contains
  pure logical function arrival_interval_ready(self) result(ok)
    class(arrival_interval_t),intent(in)::self
    ok=self%valid
  end function
  subroutine arrival_interval_snapshot(self,macro,matrix,rate,rows,macro_row,inventory,begin_day,end_day,arrival_day,ok)
    class(arrival_interval_t),intent(in)::self
    type(macropore_continuation_state_t),intent(out)::macro
    type(soil_water_physical_state_t),intent(out)::matrix
    real(real64),intent(out)::rate(2),rows(2),macro_row,inventory,begin_day,end_day,arrival_day
    logical,intent(out)::ok
    ok=self%valid;matrix=soil_water_physical_state_t();rate=0;rows=0;macro_row=0;inventory=0
    begin_day=0;end_day=0;arrival_day=0
    if(.not.ok)return
    macro=self%macro;matrix=self%matrix;rate=self%rate;rows=self%rows
    macro_row=self%macro_row;inventory=self%inventory
    begin_day=self%begin_day;end_day=self%end_day;arrival_day=self%arrival_day
  end subroutine
  subroutine arrival_interval_event_snapshots(self,left_macro,right_macro,initial_right,left_matrix,right_matrix, &
      rates,rows,right_rows,macro_row,inventory,ok)
    class(arrival_interval_t),intent(in)::self
    type(macropore_continuation_state_t),intent(out)::left_macro,right_macro
    type(soil_water_physical_state_t),intent(out)::initial_right,left_matrix,right_matrix
    real(real64),intent(out)::rates(2),rows(2),right_rows(2),macro_row,inventory
    logical,intent(out)::ok
    initial_right=soil_water_physical_state_t();left_matrix=soil_water_physical_state_t()
    right_matrix=soil_water_physical_state_t();rates=0;rows=0;right_rows=0;macro_row=0;inventory=0;ok=.false.
    if(.not.self%valid)return
    call self%arrival%snapshot(left_macro,right_macro,left_matrix,right_matrix,rates,rows,right_rows,macro_row,inventory,ok)
    if(.not.ok)return
    call self%phase_path%snapshot(initial_right,ok)
  end subroutine
  subroutine execute_arrival_material_interval(solver,workspace,request,accepted,geometry,config,inflow,shape,parallel,x,w, &
      saturated,interval,report,work_limit,past_excess_policy)
    class(soil_water_solver_t),intent(inout)::solver
    class(soil_water_solver_workspace_base_t),intent(inout)::workspace
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::inflow,shape(:),parallel(:),x(:),w(:)
    type(signed_saturated_config_t),intent(in)::saturated
    type(arrival_interval_t),intent(out)::interval
    type(arrival_interval_report_t),intent(out)::report
    integer,intent(in),optional::work_limit,past_excess_policy
    type(arrival_interval_t)::local
    type(macropore_continuation_state_t)::left,right
    type(soil_water_physical_state_t)::lm,rm
    type(soil_water_solve_request_t)::tail
    type(pooled_material_step_t)::remainder
    real(real64)::dt,first_dt,last_dt,begin,last,rates(2),rows(2),rrows(2),mr,inventory
    real(real64)::theta(2),k(2),cap(2),dk(2),inc(2),mass(2),G,drop,first_face,last_face,faces
    integer::limit,remaining
    logical::ok
    interval=arrival_interval_t();report=arrival_interval_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.accepted%ready())return
    if(.not.allocated(accepted%material_history))return
    begin=accepted%material_history%accepted_day;dt=request%step_duration;last=begin+dt
    if(.not.ieee_is_finite(last).or.dt<=0.or.last-begin/=dt)return
    call locate_static_prefix_arrival(request,accepted,geometry,config,inflow,shape,parallel,x,w,saturated, &
      local%arrival,report%location,limit,past_excess_policy=past_excess_policy)
    report%work_used=report%location%work_used;report%stage=report%location%stage;report%status=report%location%status
    report%linear_solves=report%location%pressure_solves+report%location%preparation%left_pressure_solves+ &
      report%location%preparation%right_diagnostics%linear_solves
    if(.not.report%location%valid)return
    call prepare_arrival_phase_path(request,accepted,config,saturated,shape,local%arrival,report%work_used, &
      local%phase_path,report%phase_path,limit)
    report%work_used=report%phase_path%work_used;report%stage=report%phase_path%stage;report%status=report%phase_path%status
    report%linear_solves=report%linear_solves+report%phase_path%linear_solves
    if(.not.report%phase_path%valid)return
    call local%arrival%snapshot(left,right,lm,rm,rates,rows,rrows,mr,inventory,ok)
    if(.not.ok)return
    report%whole_source_error_cm=report%location%preparation%left_source_error_cm
    first_dt=report%location%end_day-begin;last_dt=last-report%location%end_day
    if(first_dt<=0.or.last_dt<0.or.first_dt+last_dt/=dt)return
    local%macro=right;local%matrix=rm;local%rate=first_dt*rates
    report%status=3;report%stage='saturated-remainder'
    last_face=0
    if(last_dt>0)then
      remaining=limit-report%work_used
      if(remaining<=0)then
        ok=charge(1);return
      endif
      tail=request;tail%base_state=rm;tail%step_duration=last_dt
      call execute_pooled_material_step(solver,workspace,tail,right,geometry,config,inflow,shape,parallel,x,w, &
        remainder,remaining,saturated)
      report%work_used=report%work_used+remainder%work_used;report%remainder_work=remainder%work_used
      report%remainder_diagnostics=remainder%matrix%diagnostics
      report%linear_solves=report%linear_solves+report%remainder_diagnostics%linear_solves
      if(.not.remainder%valid)then
        report%status=remainder%status;report%stage=remainder%failure_stage;return
      endif
      if(.not.ieee_is_finite(remainder%rate_error))return
      if(remainder%rate_error<0)return
      report%whole_source_error_cm=report%whole_source_error_cm+last_dt*remainder%rate_error
      local%macro=remainder%macro;local%matrix=remainder%matrix%candidate_state
      local%rate=local%rate+last_dt*remainder%exchange_rate_node
    endif
    local%rate=local%rate/dt
    report%stage='fresh-whole-interval-gates'
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(local%matrix%pressure_head,theta,k,cap,dk)
    if(any(theta/=local%matrix%water_content).or.any(theta/=config%theta_s).or.any(k/=k(1)))return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate_water_content_increment(local%matrix%pressure_head, &
      request%base_state%pressure_head,theta,request%base_state%water_content,inc)
    if(any(.not.ieee_is_finite(inc)))return
    mass=accepted%material_history%matrix_reference_volume_cm*inc
    G=request%physical%matrix_area_fraction(1)*k(1)/request%parameters%node_distance(2)
    drop=request%parameters%z(1)-request%parameters%z(2)
    first_face=G*(lm%pressure_head(2)-lm%pressure_head(1)-drop)
    if(last_dt>0)last_face=G*(local%matrix%pressure_head(2)-local%matrix%pressure_head(1)-drop)
    faces=first_dt*first_face+last_dt*last_face
    local%rows=mass-[faces,-faces]-dt*local%rate
    local%macro_row=sum(local%macro%water_domain_cp-accepted%water_domain_cp)-dt*(inflow-sum(local%rate))
    local%inventory=sum(mass)+sum(local%macro%water_domain_cp-accepted%water_domain_cp)-dt*inflow
    if(maxval(abs(local%rows))>2d-15.or.abs(local%macro_row)>2d-15.or.abs(local%inventory)>2d-14)return
    ! Preserve the terminal-source uncertainty through the complete interval,
    ! as well as through the separate left preparation gate. It cancels in
    ! the independently reconstructed total inventory, not in each cell/CP.
    if(.not.ieee_is_finite(report%whole_source_error_cm))return
    if(report%whole_source_error_cm<0)return
    if(maxval(abs(local%rows))+report%whole_source_error_cm>2d-15.or. &
       abs(local%macro_row)+report%whole_source_error_cm>2d-15)return
    if(local%macro%material_history%accepted_day/=last.or.any(local%macro%material_history%activation_epoch/=0))return
    local%begin_day=begin;local%end_day=last;local%arrival_day=report%location%end_day
    local%valid=.true.;interval=local;report%valid=.true.;report%status=1;report%stage='composed-not-published'
  contains
    logical function charge(amount) result(alive)
      integer,intent(in)::amount
      alive=amount<=limit-report%work_used
      if(alive)then
        report%work_used=report%work_used+amount
      else
        report%work_used=limit+1;report%status=2;report%stage='work-limit'
      endif
    end function
  end subroutine
end module
