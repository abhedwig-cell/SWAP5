! Read-only observation of one actual typed Reference solve. No physical owner.
module mod_reference_water_energy_observer66
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract,only:soil_water_solve_request_t,soil_water_solve_result_t,SW_SOLVE_CONVERGED
 use mod_reference_richards_legacy_binding,only:reference_richards_legacy_workspace_t
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
 use mod_b110_default_mvg_provider,only:b110_default_mvg_provider_t
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t
 use mod_frozen_liquid_hydraulics75,only:frozen_liquid75_provider_t,inspect_frozen_binding75
 use mod_b110_source_sink_provider,only:b110_source_sink_provider_t
 use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
 use mod_b110_root_sink_provider,only:b110_root_sink_provider_t
 use mod_water_energy_observation66
 use mod_surface_water_observation71,only:surface_water71_t
 use mod_b110_dynamic_top_boundary_solver_adapter,only:b110_dynamic_top_boundary_solver_provider_t, &
  point_law_dynamic_top81_provider_t,inspect_point_law_dynamic_top81
 use mod_b110_dynamic_top_boundary_provider,only:B110_DYN_TOP_ATMOSPHERIC_HEAD_CM
 use mod_soil_water_solver_contract,only:SW_TOP_BOUNDARY_AVAILABLE,SW_TOP_BOUNDARY_REGIME_FLUX,SW_TOP_BOUNDARY_REGIME_HEAD
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 implicit none
 private
 real(real128),parameter::MASS_LIMIT=1e-12_real128

 public::observe_reference_water_energy66,observe_reference_water_energy70,observe_reference_water_energy71
 public::observe_reference_water_energy75,observe_reference_water_energy81
contains
 ! Strict opt-in frozen-liquid / dynamic-surface observation. No new solve.
 subroutine observe_reference_water_energy81(q,r,w,packet,surface,status)
  type(soil_water_solve_request_t),intent(in)::q
  type(soil_water_solve_result_t),intent(in)::r
  type(reference_richards_legacy_workspace_t),intent(in)::w
  type(water_energy_packet66_t),intent(out)::packet
  type(surface_water71_t),intent(out)::surface
  integer,intent(out)::status
  call observe_reference_water_energy70_core(q,r,w,packet,status,.false.,surface,.true.,.true.)
 end subroutine
 ! Separate strict opt-in route. The old entries never accept the frozen type.
 subroutine observe_reference_water_energy75(q,r,w,packet,status)
  type(soil_water_solve_request_t),intent(in)::q
  type(soil_water_solve_result_t),intent(in)::r
  type(reference_richards_legacy_workspace_t),intent(in)::w
  type(water_energy_packet66_t),intent(out)::packet
  integer,intent(out)::status
  call observe_reference_water_energy70_core(q,r,w,packet,status,.false.,frozen75=.true.)
 end subroutine
 subroutine observe_reference_water_energy66(q,r,w,packet,status)
  type(soil_water_solve_request_t),intent(in)::q
  type(soil_water_solve_result_t),intent(in)::r
  type(reference_richards_legacy_workspace_t),intent(in)::w
  type(water_energy_packet66_t),intent(out)::packet
  integer,intent(out)::status
  call observe_reference_water_energy70_core(q,r,w,packet,status,.false.)
 end subroutine
 subroutine observe_reference_water_energy70(q,r,w,packet,status)
  type(soil_water_solve_request_t),intent(in)::q
  type(soil_water_solve_result_t),intent(in)::r
  type(reference_richards_legacy_workspace_t),intent(in)::w
  type(water_energy_packet66_t),intent(out)::packet
  integer,intent(out)::status
  call observe_reference_water_energy70_core(q,r,w,packet,status,.true.)
 end subroutine
 subroutine observe_reference_water_energy71(q,r,w,packet,surface,status)
  type(soil_water_solve_request_t),intent(in)::q
  type(soil_water_solve_result_t),intent(in)::r
  type(reference_richards_legacy_workspace_t),intent(in)::w
  type(water_energy_packet66_t),intent(out)::packet
  type(surface_water71_t),intent(out)::surface
  integer,intent(out)::status
  call observe_reference_water_energy70_core(q,r,w,packet,status,.true.,surface)
 end subroutine
 subroutine observe_reference_water_energy70_core(q,r,w,packet,status,allow_ports,surface71,frozen75,frozen_surface81)
  type(soil_water_solve_request_t),intent(in)::q
  type(soil_water_solve_result_t),intent(in)::r
  type(reference_richards_legacy_workspace_t),intent(in)::w
  type(water_energy_packet66_t),intent(out)::packet
  integer,intent(out)::status
  logical,intent(in)::allow_ports
  type(surface_water71_t),optional,intent(out)::surface71
  logical,optional,intent(in)::frozen75,frozen_surface81
  logical::cold75,bound75,cold_surface81,point_bound81,point_ok81
  type(b110_default_mvg_parameters_t)::binding75
  real(real64)::dt75,atmospheric81,saturated81,expected_point81
  real(real64),allocatable::theta75(:),k75(:),cap75(:),dk75(:)
  type(surface_water71_t)::ps
  type(water_energy_packet66_t)::p
  integer::n,i
  real(real128)::storage,transport
  packet=water_energy_packet66_t();status=WE66_ROUTE
  cold75=.false.;if(present(frozen75))cold75=frozen75
  cold_surface81=.false.;if(present(frozen_surface81))cold_surface81=frozen_surface81
  ! Default reproduces the closed75 guard exactly; only entry81 sets this flag.
  if(cold75.and.allow_ports)return
  if(cold75.and.present(surface71).and..not.cold_surface81)return
  if(cold_surface81.and.(.not.cold75.or.allow_ports.or..not.present(surface71)))return
  if(present(surface71))surface71=surface_water71_t()
  if(r%status/=SW_SOLVE_CONVERGED.or..not.associated(q%parameters))return
  n=q%parameters%active_nodes
  ! Generic observation shape; selected physical routes retain explicit guards.
  if(n<1.or.n>256.or.q%physical%macropore_active.or.allocated(q%physical%matrix_area_fraction))return
  if(present(surface71))then
   if(n<2.or.q%boundary%top_mode/=FSI_TOP_MODE_DYNAMIC_PROVIDER.or.q%boundary%bottom_mode/=2)return
   if(any(.not.ieee_is_finite([q%step_duration,q%base_state%ponding_depth])))return
  else
   if(q%boundary%top_mode/=FSI_TOP_MODE_EXPLICIT_FLUX.or.q%boundary%bottom_mode/=2)return
  endif
  if(q%numerical%conductivity_implicit_mode/=0.or.q%numerical%reuse_trial_head)return
  if(q%numerical%consistent_provider_conductivity.or.q%numerical%picard_conductivity_iteration.or. &
     q%numerical%conductivity_mean_method/=1)return
  if(associated(q%evaluation%macropore))return
  if(.not.allow_ports.and.associated(q%evaluation%root_sink))return
  if(.not.associated(q%evaluation%constitutive).or..not.associated(q%evaluation%source_sink))return
  if(present(surface71))then
   if(.not.associated(q%evaluation%dynamic_top_boundary))return
  else
   if(.not.associated(q%evaluation%top_boundary))return
  endif
  select type(hyd=>q%evaluation%constitutive)
  type is(b110_default_mvg_provider_t)
   if(cold75)return
   if(.not.associated(hyd%parameters))return
   if(hyd%parameters%elastic_storage_active.or.hyd%parameters%ksatexm_extension_enabled.or. &
      hyd%parameters%conductivity_power_tail_enabled.or.hyd%parameters%continuous_saturation_conductivity)return
   if(hyd%parameters%active_nodes/=n.or.hyd%step_duration/=q%step_duration)return
  type is(frozen_liquid75_provider_t)
   if(.not.cold75)return
   call inspect_frozen_binding75(hyd,bound75,binding75,dt75)
   if(.not.bound75)return
   if(binding75%active_nodes/=n.or.dt75/=q%step_duration)return
  class default
   return
  end select
  select type(src=>q%evaluation%source_sink)
  type is(b110_source_sink_provider_t)
   if(src%active_nodes/=n)return
   if(.not.associated(src%root_extraction_sink))return
   if(any(src%root_extraction_sink/=0d0))return
  class default
   return
  end select
  if(associated(q%evaluation%root_sink))then
   select type(root=>q%evaluation%root_sink)
   type is(b110_root_sink_provider_t)
    if(root%active_nodes/=n.or..not.associated(root%root_extraction_sink))return
    if(size(root%root_extraction_sink)/=n)return
    if(any(.not.ieee_is_finite(root%root_extraction_sink)))return
    if(any(root%root_extraction_sink<0d0))return
   class default
    return
   end select
  endif
  if(present(surface71))then
   select type(top=>q%evaluation%dynamic_top_boundary)
   class is(b110_dynamic_top_boundary_solver_provider_t)
    select type(kind81=>top)
    type is(b110_dynamic_top_boundary_solver_provider_t)
     if(cold_surface81)return
    type is(point_law_dynamic_top81_provider_t)
     if(.not.cold_surface81)return
    class default
     return
    end select
    if(.not.associated(top%geometry,q%parameters).or..not.associated(top%hydraulics))return
    if(top%conductivity_mean_method/=1.or.top%implicit_conductivity.or.top%implicit_pond_evaporation)return
    if(top%matrix_source_area_partition.or.top%macropore_pond_donor_active)return
    if(any(.not.ieee_is_finite([top%step_duration,top%previous_ponding_depth])))return
    if(top%step_duration/=q%step_duration.or.top%previous_ponding_depth/=q%base_state%ponding_depth)return
    if(.not.ieee_is_finite(top%fixed_top_node_conductivity).or.top%fixed_top_node_conductivity<0)return
    select type(hyd=>q%evaluation%constitutive)
    type is(b110_default_mvg_provider_t)
     if(.not.associated(top%hydraulics,hyd%parameters))return
    end select
    if(cold_surface81)then
     ! Fixed top conductivity is the actual frozen provider at the accepted
     ! starting head. Never substitute unimpeded warm MvG conductivity.
     if(top%hydraulics%active_nodes/=n)return
     if(.not.allocated(top%hydraulics%cofgen))return
     if(any(shape(top%hydraulics%cofgen)/=shape(binding75%cofgen)))return
     if(any(.not.ieee_is_finite(top%hydraulics%cofgen)))return
     if(any(top%hydraulics%cofgen/=binding75%cofgen))return
     if(top%hydraulics%elastic_storage_active.or.top%hydraulics%ksatexm_extension_enabled.or. &
        top%hydraulics%conductivity_power_tail_enabled.or.top%hydraulics%continuous_saturation_conductivity)return
     if(.not.allocated(q%base_state%pressure_head))return
     if(size(q%base_state%pressure_head)/=n)return
     if(any(.not.ieee_is_finite(q%base_state%pressure_head)))return
     allocate(theta75(n),k75(n),cap75(n),dk75(n))
     call q%evaluation%constitutive%evaluate(q%base_state%pressure_head,theta75,k75,cap75,dk75)
     if(any(.not.ieee_is_finite(k75)))return
     if(top%fixed_top_node_conductivity/=k75(1))return
     if(.not.allocated(q%base_state%water_content))return
     if(size(q%base_state%water_content)/=n)return
     if(any(.not.ieee_is_finite(q%base_state%water_content)))return
     select type(point81=>top)
     type is(point_law_dynamic_top81_provider_t)
      call inspect_point_law_dynamic_top81(point81,point_bound81,atmospheric81,saturated81)
      if(.not.point_bound81)return
     class default
      return
     end select
     call q%evaluation%constitutive%evaluate_point_conductivity(1,B110_DYN_TOP_ATMOSPHERIC_HEAD_CM, &
      q%base_state%water_content(1),expected_point81,point_ok81)
     if(.not.point_ok81.or..not.ieee_is_finite(expected_point81))return
     if(expected_point81/=atmospheric81)return
     call q%evaluation%constitutive%evaluate_point_conductivity(1,0d0,q%base_state%water_content(1), &
      expected_point81,point_ok81)
     if(.not.point_ok81.or..not.ieee_is_finite(expected_point81))return
     if(expected_point81/=saturated81)return
     deallocate(theta75,k75,cap75,dk75)
    endif
    if(.not.w%gross_surface_sources_available)return
    if(any(.not.ieee_is_finite([w%precipitation_rate_cm_day,w%irrigation_rate_cm_day,w%snowmelt_rate_cm_day,w%runon_rate_cm_day, &
       top%precipitation_rate,top%irrigation_rate,top%snowmelt_rate,top%runon_rate])))return
    if(any([w%precipitation_rate_cm_day,w%irrigation_rate_cm_day,w%snowmelt_rate_cm_day,w%runon_rate_cm_day]/= &
       [top%precipitation_rate,top%irrigation_rate,top%snowmelt_rate,top%runon_rate]))return
    if(any([w%irrigation_rate_cm_day,w%snowmelt_rate_cm_day,w%runon_rate_cm_day]/=0d0))return
   class default
    return
   end select
  else
   select type(top=>q%evaluation%top_boundary)
   type is(fixed_flux_top_boundary_provider_t)
   class default
    return
   end select
  endif
  status=WE66_BINDING
  if(.not.ieee_is_finite(q%step_duration).or.q%step_duration<=0)return
  if(.not.allocated(q%parameters%dz))return
  if(.not.allocated(q%base_state%pressure_head).or..not.allocated(q%base_state%water_content))return
  if(.not.allocated(r%candidate_state%pressure_head).or..not.allocated(r%candidate_state%water_content))return
  if(size(q%parameters%dz)/=n.or.size(q%base_state%pressure_head)/=n.or.size(q%base_state%water_content)/=n)return
  if(size(r%candidate_state%pressure_head)/=n.or.size(r%candidate_state%water_content)/=n)return
  if(.not.allocated(w%state_binding%h).or..not.allocated(w%state_binding%hm1).or. &
     .not.allocated(w%state_binding%theta).or..not.allocated(w%state_binding%thetm1).or. &
     .not.allocated(w%state_binding%kmean))return
  if(size(w%state_binding%h)/=n.or.size(w%state_binding%hm1)/=n.or.size(w%state_binding%theta)/=n.or. &
     size(w%state_binding%thetm1)/=n.or.size(w%state_binding%kmean)/=n+1)return
  if(.not.allocated(w%richards%head_gradient).or..not.allocated(w%richards%residual).or. &
     .not.allocated(w%richards%source).or..not.allocated(w%richards%sink))return
  if(size(w%richards%head_gradient)<n.or.size(w%richards%residual)<n.or. &
     size(w%richards%source)<n.or.size(w%richards%sink)<n)return
  if(any(w%state_binding%h/=r%candidate_state%pressure_head).or. &
     any(w%state_binding%theta/=r%candidate_state%water_content).or. &
     any(w%state_binding%hm1/=q%base_state%pressure_head).or. &
     any(w%state_binding%thetm1/=q%base_state%water_content))return
  if(present(surface71))then
   if(any(.not.ieee_is_finite([r%top_flux,r%bottom_flux,w%state_binding%qtop,w%state_binding%qbot, &
      r%candidate_state%ponding_depth,w%state_binding%pond,w%state_binding%pondm1, &
      w%converged_surface_result%actual_top_flux,w%converged_surface_result%candidate_ponding_depth])))return
  endif
  if(r%top_flux/=w%state_binding%qtop.or.r%bottom_flux/=w%state_binding%qbot)return
  if(present(surface71))then
   if(r%bottom_flux/=q%boundary%bottom_flux)return
   if(w%converged_surface_result%status/=SW_TOP_BOUNDARY_AVAILABLE)return
   if(all(w%converged_surface_result%regime/=[SW_TOP_BOUNDARY_REGIME_FLUX,SW_TOP_BOUNDARY_REGIME_HEAD]))return
   if(.not.w%converged_surface_result%carries_surface_mass_terms.or..not.w%converged_surface_result%runoff_resolved)return
   if(r%top_flux/=w%converged_surface_result%actual_top_flux)return
   if(r%candidate_state%ponding_depth/=w%converged_surface_result%candidate_ponding_depth)return
   if(r%candidate_state%ponding_depth/=w%state_binding%pond.or.q%base_state%ponding_depth/=w%state_binding%pondm1)return
   ps%nodes=n;ps%regime=w%converged_surface_result%regime;ps%dt_day=q%step_duration
   ps%pond0_cm=q%base_state%ponding_depth;ps%pond1_cm=r%candidate_state%ponding_depth;ps%qtop_cm_day=r%top_flux
   ps%rain_cm_day=w%precipitation_rate_cm_day
   ps%bare_evaporation_cm_day=w%converged_surface_result%bare_soil_evaporation
   ps%pond_evaporation_cm_day=w%converged_surface_result%ponded_water_evaporation
   ps%runoff_cm=w%converged_surface_result%runoff_depth
   if(any(.not.ieee_is_finite([ps%pond0_cm,ps%pond1_cm,ps%qtop_cm_day,ps%rain_cm_day, &
      ps%bare_evaporation_cm_day,ps%pond_evaporation_cm_day,ps%runoff_cm])))return
   if(min(ps%pond0_cm,ps%pond1_cm,ps%rain_cm_day,ps%bare_evaporation_cm_day,ps%pond_evaporation_cm_day,ps%runoff_cm)<0)return
  else
   if(r%top_flux/=q%boundary%top_flux.or.r%bottom_flux/=q%boundary%bottom_flux)return
  endif
  if(any(.not.ieee_is_finite(q%parameters%dz)).or.any(q%parameters%dz<=0))return
  if(any(.not.ieee_is_finite([q%base_state%pressure_head,r%candidate_state%pressure_head, &
    q%base_state%water_content,r%candidate_state%water_content,r%top_flux,r%bottom_flux, &
    w%state_binding%kmean,w%richards%head_gradient(2:n),w%richards%residual(1:n), &
    w%richards%source(1:n),w%richards%sink(1:n)])))return
  if(.not.allow_ports)then
   if(cold75)then
    allocate(theta75(n),k75(n),cap75(n),dk75(n))
    call q%evaluation%constitutive%evaluate(q%base_state%pressure_head,theta75,k75,cap75,dk75)
    if(any(.not.ieee_is_finite(theta75)))return
    if(any(abs(10*real(q%parameters%dz,real128)*(real(theta75,real128)- &
     real(q%base_state%water_content,real128)))>MASS_LIMIT/16))return
    call q%evaluation%constitutive%evaluate(r%candidate_state%pressure_head,theta75,k75,cap75,dk75)
    if(any(.not.ieee_is_finite(theta75)))return
    if(any(abs(10*real(q%parameters%dz,real128)*(real(theta75,real128)- &
     real(r%candidate_state%water_content,real128)))>MASS_LIMIT/16))return
    ! Newton extensions are not admitted pore states. Never clip them.
    if(any(q%base_state%water_content>=binding75%cofgen(2,:)).or. &
       any(r%candidate_state%water_content>=binding75%cofgen(2,:)))return
   endif
   if(any(w%richards%source(1:n)/=0d0).or.any(w%richards%sink(1:n)/=0d0))return
  else
   if(any(w%richards%source(1:n)<0d0).or.any(w%richards%sink(1:n)<0d0))return
   allocate(p%root_sink_kg_m2(n));p%root_sink_kg_m2=0
   if(associated(q%evaluation%root_sink))then
    if(.not.allocated(w%richards%provider_root_sink))return
    if(size(w%richards%provider_root_sink)<n)return
    if(any(.not.ieee_is_finite(w%richards%provider_root_sink(1:n))))return
    if(any(w%richards%provider_root_sink(1:n)<0d0))return
    select type(root=>q%evaluation%root_sink)
    type is(b110_root_sink_provider_t)
     if(any(w%richards%provider_root_sink(1:n)/=root%root_extraction_sink))return
    end select
    p%root_sink_kg_m2=10d0*q%step_duration*w%richards%provider_root_sink(1:n)
   endif
  endif
  p%dt_day=q%step_duration;p%head_start_cm=q%base_state%pressure_head;p%head_end_cm=r%candidate_state%pressure_head
  p%theta_start=q%base_state%water_content;p%theta_end=r%candidate_state%water_content;p%dz_cm=q%parameters%dz
  p%actual_kmean_cm_day=w%state_binding%kmean;p%actual_head_gradient=w%richards%head_gradient(2:n)
  allocate(p%face_kg_m2(n+1),p%local_mass_kg_m2(n),p%native_local_mass_kg_m2(n))
  p%face_kg_m2(1)=-10d0*q%step_duration*r%top_flux
  p%face_kg_m2(n+1)=-10d0*q%step_duration*r%bottom_flux
  do i=2,n
   p%face_kg_m2(i)=10d0*q%step_duration*w%state_binding%kmean(i)*w%richards%head_gradient(i)
  enddo
  p%source_kg_m2=10d0*q%step_duration*w%richards%source(1:n)
  p%sink_kg_m2=10d0*q%step_duration*w%richards%sink(1:n)
  if(allow_ports)p%sink_kg_m2=p%sink_kg_m2+p%root_sink_kg_m2
  if(any(.not.ieee_is_finite(p%face_kg_m2)))return
  do i=1,n
   storage=10*real(p%dz_cm(i),real128)*(real(p%theta_end(i),real128)-real(p%theta_start(i),real128))
   transport=real(p%face_kg_m2(i),real128)-real(p%face_kg_m2(i+1),real128)+ &
    real(p%source_kg_m2(i),real128)-real(p%sink_kg_m2(i),real128)
   p%local_mass_kg_m2(i)=storage-transport
   p%native_local_mass_kg_m2(i)=10*real(q%step_duration,real128)*real(w%richards%residual(i),real128)
  enddo
  p%column_mass_kg_m2=sum(p%local_mass_kg_m2);status=WE66_MASS
  if(any(abs(p%local_mass_kg_m2)>MASS_LIMIT).or.abs(p%column_mass_kg_m2)>MASS_LIMIT)return
  if(any(abs(p%local_mass_kg_m2-p%native_local_mass_kg_m2)>MASS_LIMIT))return
  if(present(surface71))then
   ps%pond0_kg_m2=10d0*ps%pond0_cm;ps%pond1_kg_m2=10d0*ps%pond1_cm
   ps%rain_kg_m2=10d0*q%step_duration*ps%rain_cm_day
   ps%bare_evaporation_kg_m2=10d0*q%step_duration*ps%bare_evaporation_cm_day
   ps%pond_evaporation_kg_m2=10d0*q%step_duration*ps%pond_evaporation_cm_day
   ps%runoff_kg_m2=10d0*ps%runoff_cm
   ps%infiltration_kg_m2=p%face_kg_m2(1)+ps%bare_evaporation_kg_m2
   if(any(.not.ieee_is_finite([ps%pond0_kg_m2,ps%pond1_kg_m2,ps%rain_kg_m2,ps%bare_evaporation_kg_m2, &
      ps%pond_evaporation_kg_m2,ps%runoff_kg_m2,ps%infiltration_kg_m2])))return
   if(ps%infiltration_kg_m2<0)return
   ps%surface_mass_residual_kg_m2=10*(real(ps%pond1_cm,real128)-real(ps%pond0_cm,real128)) &
    -10*real(q%step_duration,real128)*(real(ps%rain_cm_day,real128)-real(ps%bare_evaporation_cm_day,real128) &
    -real(ps%pond_evaporation_cm_day,real128)+real(ps%qtop_cm_day,real128))+10*real(ps%runoff_cm,real128)
   if(abs(ps%surface_mass_residual_kg_m2)>MASS_LIMIT)return
   ps%ready=.true.;surface71=ps
  endif
  p%ready=.true.;packet=p;status=WE66_OK
 end subroutine
end module
