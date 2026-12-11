! Read-only observation of one actual typed Reference solve. No physical owner.
module mod_reference_water_energy_observer66
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract,only:soil_water_solve_request_t,soil_water_solve_result_t,SW_SOLVE_CONVERGED
 use mod_reference_richards_legacy_binding,only:reference_richards_legacy_workspace_t
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
 use mod_b110_default_mvg_provider,only:b110_default_mvg_provider_t
 use mod_b110_source_sink_provider,only:b110_source_sink_provider_t
 use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
 use mod_b110_root_sink_provider,only:b110_root_sink_provider_t
 use mod_water_energy_observation66
 implicit none
 private
 real(real128),parameter::MASS_LIMIT=1e-12_real128

 public::observe_reference_water_energy66,observe_reference_water_energy70
contains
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
 subroutine observe_reference_water_energy70_core(q,r,w,packet,status,allow_ports)
  type(soil_water_solve_request_t),intent(in)::q
  type(soil_water_solve_result_t),intent(in)::r
  type(reference_richards_legacy_workspace_t),intent(in)::w
  type(water_energy_packet66_t),intent(out)::packet
  integer,intent(out)::status
  logical,intent(in)::allow_ports
  type(water_energy_packet66_t)::p
  integer::n,i
  real(real128)::storage,transport
  packet=water_energy_packet66_t();status=WE66_ROUTE
  if(r%status/=SW_SOLVE_CONVERGED.or..not.associated(q%parameters))return
  n=q%parameters%active_nodes
  ! Generic observation shape; selected physical routes retain explicit guards.
  if(n<1.or.n>256.or.q%physical%macropore_active.or.allocated(q%physical%matrix_area_fraction))return
  if(q%boundary%top_mode/=FSI_TOP_MODE_EXPLICIT_FLUX.or.q%boundary%bottom_mode/=2)return
  if(q%numerical%conductivity_implicit_mode/=0.or.q%numerical%reuse_trial_head)return
  if(q%numerical%consistent_provider_conductivity.or.q%numerical%picard_conductivity_iteration.or. &
     q%numerical%conductivity_mean_method/=1)return
  if(associated(q%evaluation%macropore))return
  if(.not.allow_ports.and.associated(q%evaluation%root_sink))return
  if(.not.associated(q%evaluation%constitutive).or..not.associated(q%evaluation%source_sink).or. &
     .not.associated(q%evaluation%top_boundary))return
  select type(hyd=>q%evaluation%constitutive)
  type is(b110_default_mvg_provider_t)
   if(.not.associated(hyd%parameters))return
   if(hyd%parameters%elastic_storage_active.or.hyd%parameters%ksatexm_extension_enabled.or. &
      hyd%parameters%conductivity_power_tail_enabled.or.hyd%parameters%continuous_saturation_conductivity)return
   if(hyd%parameters%active_nodes/=n.or.hyd%step_duration/=q%step_duration)return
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
  select type(top=>q%evaluation%top_boundary)
  type is(fixed_flux_top_boundary_provider_t)
  class default
   return
  end select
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
  if(r%top_flux/=w%state_binding%qtop.or.r%bottom_flux/=w%state_binding%qbot)return
  if(r%top_flux/=q%boundary%top_flux.or.r%bottom_flux/=q%boundary%bottom_flux)return
  if(any(.not.ieee_is_finite(q%parameters%dz)).or.any(q%parameters%dz<=0))return
  if(any(.not.ieee_is_finite([q%base_state%pressure_head,r%candidate_state%pressure_head, &
    q%base_state%water_content,r%candidate_state%water_content,r%top_flux,r%bottom_flux, &
    w%state_binding%kmean,w%richards%head_gradient(2:n),w%richards%residual(1:n), &
    w%richards%source(1:n),w%richards%sink(1:n)])))return
  if(.not.allow_ports)then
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
  p%ready=.true.;packet=p;status=WE66_OK
 end subroutine
end module
