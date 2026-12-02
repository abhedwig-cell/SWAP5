! Evidence for the declared material interpolation, not an exact ODE path.
module mod_macropore_arrival_phase_path
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_soil_water_solver_contract
  use mod_b110_default_mvg_provider,only:b110_default_mvg_provider_t
  use mod_b110_source_sink_provider,only:b110_source_sink_provider_t
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_arrival_preparation,only:arrival_preparation_t
  use mod_macropore_constitutive_phase
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,derive_actual_macropore_contact_view
  use mod_macropore_signed_saturated_exchange
  implicit none
  private
  type,public::arrival_phase_path_t
    private
    logical::valid=.false.
    type(soil_water_physical_state_t)::initial_right
    real(real64)::lower_pressure_bound=0,initial_row=0,projected_row=0
  contains
    procedure::ready=>phase_path_ready
    procedure::snapshot=>phase_path_snapshot
  end type
  type,public::arrival_phase_path_report_t
    logical::valid=.false.,declared_history_ordered=.false.
    integer::status=3,work_used=0,linear_solves=0
    character(48)::stage='phase-input'
    real(real64)::lower_pressure_bound=0,initial_row=0,projected_row=0
  end type
  public::prepare_arrival_phase_path
contains
  pure logical function phase_path_ready(self) result(ok)
    class(arrival_phase_path_t),intent(in)::self
    ok=self%valid
  end function
  subroutine phase_path_snapshot(self,initial_right,ok)
    class(arrival_phase_path_t),intent(in)::self
    type(soil_water_physical_state_t),intent(out)::initial_right
    logical,intent(out)::ok
    initial_right=soil_water_physical_state_t();ok=self%valid
    if(ok)initial_right=self%initial_right
  end subroutine
  subroutine prepare_arrival_phase_path(request,accepted,config,saturated,shape,prepared,prior_work,path,report,work_limit)
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    type(signed_saturated_config_t),intent(in)::saturated
    real(real64),intent(in)::shape(:)
    type(arrival_preparation_t),intent(in)::prepared
    integer,intent(in)::prior_work
    type(arrival_phase_path_t),intent(out)::path
    type(arrival_phase_path_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(arrival_phase_path_t)::local
    type(macropore_continuation_state_t)::left,right,prefix
    type(soil_water_physical_state_t)::lm,rm
    type(constitutive_phase_evidence_t)::phase
    type(macropore_standard_storage_view_t)::oldview,newview
    real(real64),allocatable::heads(:,:),oldheads(:,:)
    real(real64)::rates(2),rows(2),rrows(2),mr,inventory,theta(2),k(2),cap(2),dk(2),inc(2)
    real(real64)::a,ab,d0,hmin,den,drop,G,wet0,wet1,a0,a1,b,projected,source,face
    integer::limit,nf,remaining,view_work
    logical::ok
    path=arrival_phase_path_t();report=arrival_phase_path_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or.prior_work<0)return
    report%work_used=prior_work
    if(prior_work>=limit)then
      ok=charge(1);return
    endif
    if(.not.prepared%ready().or..not.accepted%ready())return
    if(.not.prepared%matches_origin(accepted,request))return
    if(accepted%num_nodes/=2.or.accepted%num_domains/=1.or..not.allocated(accepted%material_history))return
    if(.not.associated(request%evaluation%constitutive).or..not.associated(request%parameters))return
    if(.not.allocated(request%physical%matrix_area_fraction))return
    if(size(shape)/=2.or.saturated%swsep/=0)return
    if(.not.allocated(config%height_cm).or..not.allocated(config%diameter_cm))return
    if(size(config%height_cm)/=2.or.size(config%diameter_cm)/=2)return
    if(request%boundary%bottom_mode/=2.or.request%boundary%top_flux/=0.or.request%boundary%bottom_flux/=0)return
    if(associated(request%evaluation%root_sink).or.associated(request%evaluation%dynamic_top_boundary))return
    ! The all-path source-free statement needs the actual state-independent
    ! provider, not an inference from two zero endpoint samples.
    if(associated(request%evaluation%source_sink))then
      select type(s=>request%evaluation%source_sink)
      type is(b110_source_sink_provider_t)
        if(s%active_nodes/=2.or.s%drainage_levels<1)return
        if(.not.associated(s%drainage_flux_by_level).or..not.associated(s%subsurface_irrigation_source).or. &
           .not.associated(s%root_extraction_sink))return
        if(.not.charge(2*(s%drainage_levels+2)))return
        if(any(s%drainage_flux_by_level/=0).or.any(s%subsurface_irrigation_source/=0).or. &
           any(s%root_extraction_sink/=0))return
      class default
        return
      end select
    endif
    if(.not.allocated(saturated%horizontal_conductivity).or..not.allocated(saturated%wet_wall_conductance))return
    if(size(saturated%horizontal_conductivity)/=2.or.size(saturated%wet_wall_conductance)/=2)return
    call prepared%snapshot(left,right,lm,rm,rates,rows,rrows,mr,inventory,ok)
    if(.not.ok)return
    nf=size(accepted%material_history%frames)
    if(size(left%material_history%frames)/=nf+2)return
    ! Bind the prepared raw prefix to this exact accepted owner, rather than
    ! accepting an unrelated but numerically similar terminal receipt.
    prefix=left;prefix%water_domain_cp=accepted%water_domain_cp
    prefix%material_history%frames=left%material_history%frames(:nf)
    prefix%material_history%accepted_day=accepted%material_history%accepted_day
    prefix%material_history%revision=accepted%material_history%revision
    prefix%material_history%common_reference=accepted%material_history%common_reference
    if(.not.prefix%same_values(accepted))return
    if(any(left%material_history%frames(nf+1:nf+2)%theta_begin/=request%base_state%water_content))return
    if(left%material_history%accepted_day<=accepted%material_history%accepted_day)return
    report%stage='fresh-phase-endpoints'
    call point(request%base_state)
    if(report%status/=1)return
    report%status=3
    if(any(phase%phase/=[MACRO_PHASE_UNSATURATED,MACRO_PHASE_SATURATED]))return
    call point(lm)
    if(report%status/=1)return
    report%status=3
    if(any(phase%phase/=[MACRO_PHASE_BOUNDARY,MACRO_PHASE_SATURATED]))return
    call point(rm)
    if(report%status/=1)return
    if(any(phase%phase/=MACRO_PHASE_SATURATED))return
    report%status=3
    report%stage='actual-contact-path';remaining=limit-report%work_used
    if(remaining<=0)then
      ok=charge(1);return
    endif
    call derive_actual_macropore_contact_view(accepted,1,request%parameters%z,request%parameters%dz,oldview,oldheads, &
      ok,view_work,remaining)
    report%work_used=report%work_used+view_work
    if(.not.ok)then
      if(report%work_used>limit)call budget_failure()
      return
    endif
    remaining=limit-report%work_used
    if(remaining<=0)then
      ok=charge(1);return
    endif
    call derive_actual_macropore_contact_view(left,1,request%parameters%z,request%parameters%dz,newview,heads, &
      ok,view_work,remaining)
    report%work_used=report%work_used+view_work
    if(.not.ok)then
      if(report%work_used>limit)call budget_failure()
      return
    endif
    wet0=oldheads(1,1);wet1=heads(1,1)
    if(wet0<=0.or.wet1<wet0.or.wet1>=request%parameters%dz(1))return
    if(oldview%wet_fraction(1,2)/=1.or.newview%wet_fraction(1,2)/=1)return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(request%base_state%pressure_head,theta,k,cap,dk)
    if(any(theta/=request%base_state%water_content).or.any(k/=k(1)).or.any(k<=0))return
    drop=request%parameters%z(1)-request%parameters%z(2)
    if(drop/=request%parameters%node_distance(2).or.any(request%parameters%dz/=drop))return
    if(any(request%physical%matrix_area_fraction/=request%physical%matrix_area_fraction(1)))return
    G=request%physical%matrix_area_fraction(1)*k(1)/drop
    report%stage='rational-history-order'
    if(.not.charge(2))return
    select type(p=>request%evaluation%constitutive)
    type is(b110_default_mvg_provider_t)
      a=p%parameters%cofgen(41,1);ab=p%parameters%cofgen(42,1)
      d0=p%parameters%cofgen(2,1)-request%base_state%water_content(1)
      den=ab+a*d0
      if(d0<=0.or.ab<=0.or.den<=0.or..not.ieee_is_finite(den))return
      hmin=min(request%base_state%pressure_head(1),-d0/den)
      ! Both rational retention and Ksat must hold over the whole selected
      ! head range, not just at sampled endpoints. No constitutive switches.
      if(hmin<p%parameters%cofgen(9,1).or.hmin<1.05d0*p%parameters%cofgen(9,1))return
      if(any(p%parameters%cofgen(3,:)/=k(1)))return
    class default
      return
    end select
    report%stage='initial-sat-pressure'
    if(.not.charge(2))return
    call lower_source(0d0,a0,ok)
    if(.not.ok)return
    call lower_source(1d0,a1,ok)
    if(.not.ok)return
    b=a0-a1
    if(b<=0.or.G+b<=0)return
    local%lower_pressure_bound=(G*(hmin+drop)+a0)/(G+b)
    local%lower_pressure_bound=local%lower_pressure_bound-256*epsilon(1d0)*max(1d0,abs(local%lower_pressure_bound))
    if(local%lower_pressure_bound<=0)return
    ! The lower constraint is affine; one explicitly charged solve changes
    ! pressure only, with no elapsed time, stock, epoch or source-clock change.
    if(.not.charge(1))return
    projected=(G*(request%base_state%pressure_head(1)+drop)+a0)/(G+b)
    report%linear_solves=1
    local%initial_right=request%base_state;local%initial_right%pressure_head(2)=projected
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(local%initial_right%pressure_head,theta,k,cap,dk)
    if(any(theta/=request%base_state%water_content))return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate_water_content_increment(local%initial_right%pressure_head, &
      request%base_state%pressure_head,theta,request%base_state%water_content,inc)
    if(any(inc/=0))return
    if(.not.charge(1))return
    call lower_source(projected,source,ok)
    if(.not.ok)return
    face=G*(projected-request%base_state%pressure_head(1)-drop)
    local%projected_row=-face+source
    local%initial_row=-G*(request%base_state%pressure_head(2)-request%base_state%pressure_head(1)-drop)+ &
      a0-b*request%base_state%pressure_head(2)
    if(abs(local%projected_row)>2d-15)return
    local%valid=.true.;path=local;report%valid=.true.;report%status=1
    report%declared_history_ordered=.true.;report%stage='declared-history-phase-path'
    report%initial_row=local%initial_row;report%projected_row=local%projected_row
    report%lower_pressure_bound=local%lower_pressure_bound
  contains
    subroutine point(matrix)
      type(soil_water_physical_state_t),intent(in)::matrix
      integer::remaining
      remaining=limit-report%work_used
      if(remaining<=0)then
        ok=charge(1);return
      endif
      call evaluate_constitutive_phase(request%evaluation%constitutive,matrix%pressure_head,matrix%water_content,phase,remaining)
      report%work_used=report%work_used+phase%work_used;report%status=phase%status
      if(phase%status==2)call budget_failure()
    end subroutine
    subroutine lower_source(head,rate,valid)
      real(real64),intent(in)::head
      real(real64),intent(out)::rate
      logical,intent(out)::valid
      call evaluate_signed_saturated_exchange(head,oldheads(1,2),config%height_cm(2),config%height_cm(2), &
        config%diameter_cm(2),shape(2),saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,rate,valid)
    end subroutine
    logical function charge(amount) result(alive)
      integer,intent(in)::amount
      alive=amount<=limit-report%work_used
      if(alive)then
        report%work_used=report%work_used+amount
      else
        report%work_used=limit+1;call budget_failure()
      endif
    end function
    subroutine budget_failure()
      report%status=2;report%stage='work-limit'
    end subroutine
  end subroutine
end module
