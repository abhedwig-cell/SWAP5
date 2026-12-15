! Opt-in experimental composition, not the public production run_water route.
! All nonlinear trials start from the SAME committed soil, canopy and Boesten state.
module mod_b2_coupled_interval
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
 use mod_b110_root_sink_provider
 use mod_b110_source_sink_provider,only:b110_source_sink_provider_t
 use mod_fixed_flux_top_boundary_provider
 use mod_surface_evaporation_capacity_contract
 use mod_process_hydraulic_view,only:build_process_hydraulic_view
 use mod_b2_shared_surface_energy
 use mod_soil_energy08
 use mod_b2_soil_heat_response
 implicit none
 private
 integer,parameter,public::B2_INTERVAL_OK=0,B2_INTERVAL_INPUT=1,B2_INTERVAL_WATER=2, &
  B2_INTERVAL_ENERGY=3,B2_INTERVAL_COUPLING=4,B2_INTERVAL_DOMAIN=5
 type,public::b2_interval_result_t
  integer::status=B2_INTERVAL_INPUT,iterations=0
  logical::produced=.false.
  type(soil_water_solve_result_t)::water
  type(b2_surface_result_t)::surface
  type(soil_energy08_result_t)::heat
  real(real64)::water_residual_mm=0,root_endpoint_mismatch_mm=0,heat_interface_residual_w_m2=0
  real(real64)::full_water_residual_mm=0
 end type
 public::trial_b2_coupled_interval
contains
 subroutine trial_b2_coupled_interval(solver,workspace,request,atmosphere,heat_base,capacity,result)
  class(soil_water_solver_t),intent(inout)::solver
  class(soil_water_solver_workspace_base_t),intent(inout)::workspace
  type(soil_water_solve_request_t),intent(in)::request
  type(b2_surface_request_t),intent(in)::atmosphere
  type(soil_energy08_request_t),intent(in)::heat_base
  class(surface_evaporation_capacity_provider_t),intent(in)::capacity
  type(b2_interval_result_t),intent(out)::result
  type(soil_water_solve_request_t)::wr
  type(soil_water_solve_result_t)::water
  type(soil_water_physical_state_t)::guess
  type(b2_surface_request_t)::ar,endpoint_request
  type(b2_surface_result_t)::surface,endpoint
  type(surface_evaporation_capacity_result_t)::cap
  type(b110_root_sink_provider_t),target::roots
  type(fixed_flux_top_boundary_provider_t),target::top
  type(soil_energy08_request_t)::hr
  type(soil_energy08_result_t)::heat
  type(b2_soil_heat_response_t)::response
  real(real64),allocatable,target::sink(:)
  real(real64),allocatable::upward(:),source_probe(:),sink_probe(:)
  real(real64)::dt,seconds,gflux,flux_error,heat_error,root_error,water_error
  logical::ok
  integer::n,it,i
  result=b2_interval_result_t()
  if(.not.associated(request%parameters))return
  n=request%parameters%active_nodes;dt=request%step_duration;seconds=atmosphere%seconds
  if(.not.all(ieee_is_finite([dt,seconds,request%base_state%ponding_depth])))return
  if(n<1.or.dt<=0.or.seconds<=0)return
  if(abs(seconds-dt*86400d0)>1d-7)return
  if(request%base_state%active_nodes/=n)return
  if(atmosphere%root_parameters%active_nodes/=n)return
  if(.not.allocated(request%base_state%pressure_head).or..not.allocated(request%base_state%water_content))return
  if(.not.allocated(request%parameters%dz))return
  if(size(request%base_state%pressure_head)/=n.or.size(request%base_state%water_content)/=n)return
  if(size(request%parameters%dz)/=n)return
  if(any(.not.ieee_is_finite(request%base_state%pressure_head)).or. &
   any(.not.ieee_is_finite(request%base_state%water_content)).or.any(.not.ieee_is_finite(request%parameters%dz)))return
  if(any(request%parameters%dz<=0))return
  if(.not.allocated(heat_base%water0).or..not.allocated(heat_base%water1))return
  if(size(heat_base%water0)/=n.or.size(heat_base%water1)/=n)return
  if(.not.allocated(heat_base%dz))return
  if(size(heat_base%dz)/=n)return
  if(any(abs(heat_base%dz-request%parameters%dz)>1d-12))return
  if(any(abs(heat_base%water0-request%base_state%water_content)>1d-12))return
  result%status=B2_INTERVAL_DOMAIN
  if(request%physical%macropore_active.or.request%physical%prescribed_groundwater_active)return
  if(associated(request%evaluation%macropore))return
  if(allocated(request%physical%matrix_area_fraction))then
   if(size(request%physical%matrix_area_fraction)/=n)return
   if(any(.not.ieee_is_finite(request%physical%matrix_area_fraction)))return
   if(any(request%physical%matrix_area_fraction/=1d0))return
  endif
  if(request%base_state%ponding_depth>1d-10)return
  ! Existing energy observers own a different prescribed-demand receipt route.
  if(associated(request%evaluation%physical_trial_receipt))return
  if(atmosphere%frost.or.atmosphere%snow.or.atmosphere%ponding)return
  ! Only the incumbent immutable zero source provider has been inspected here.
  ! Unknown head-dependent sources cannot be inferred as internal water faces.
  if(.not.associated(request%evaluation%source_sink))return
  allocate(source_probe(n),sink_probe(n))
  select type(s=>request%evaluation%source_sink)
  type is(b110_source_sink_provider_t)
   call s%evaluate(request%base_state%pressure_head,request%base_state%water_content,source_probe,sink_probe)
   if(any(source_probe/=0d0).or.any(sink_probe/=0d0))return
  class default
   return
  end select
  allocate(sink(n),upward(n+1))
  wr=request;wr%numerical%reuse_trial_head=.false.
  wr%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX
  wr%evaluation%top_boundary=>top;nullify(wr%evaluation%dynamic_top_boundary)
  wr%evaluation%root_sink=>roots
  guess=request%base_state;ar=atmosphere;hr=heat_base
  ! Initial thermal guess is supplied as a fully accounted native request.
  call prepare_b2_soil_heat_response(hr,seconds,response)
  if(.not.response%ready)then
   result%status=B2_INTERVAL_ENERGY;return
  endif
  do it=1,40
   ar%heat_conductance=response%conductance_w_m2_k;ar%heat_intercept_c=response%intercept_c
   call capacity%evaluate(guess,cap)
   if(cap%status/=SURFACE_EVAP_CAPACITY_AVAILABLE)then
    result%status=B2_INTERVAL_DOMAIN;return
   endif
   ar%hydraulic_capacity_mm=max(0d0,cap%evaporation_capacity)*dt*10
   call build_process_hydraulic_view(guess,ar%hydraulic,ok)
   if(.not.ok)return
   call trial_b2_shared_surface(ar,surface)
   if(.not.surface%produced)then
    result%status=B2_INTERVAL_ENERGY;return
   endif
   sink=surface%root_sink_cm_day
   call bind_b110_root_sink_provider(roots,sink)
   wr%boundary%top_flux=(surface%soil_mm-surface%net_rain_mm)/(10*dt)
   ! wr%base_state is never replaced by a previous nonlinear candidate.
   call solver%solve(wr,workspace,water)
   if(water%status/=SW_SOLVE_CONVERGED)then
    result%status=B2_INTERVAL_WATER;result%water=water;return
   endif
   if(any(water%candidate_state%pressure_head>=0).or.water%candidate_state%ponding_depth>1d-10)then
    result%status=B2_INTERVAL_DOMAIN;return
   endif
   water_error=10*(sum((water%candidate_state%water_content-request%base_state%water_content)*request%parameters%dz) &
    -dt*(water%bottom_flux-water%top_flux-sum(sink)))
   if(abs(water_error)>1d-7)then
    result%status=B2_INTERVAL_WATER;result%water_residual_mm=water_error;return
   endif
   ! Reconstruct actual internal water transfers from the accepted local inventory.
   ! Only the declared root sink and top/bottom water exchanges are supported.
   upward(1)=water%top_flux
   do i=1,n
    upward(i+1)=upward(i)+(water%candidate_state%water_content(i)-request%base_state%water_content(i))* &
     request%parameters%dz(i)/dt+sink(i)
   enddo
   hr=heat_base;hr%water1=water%candidate_state%water_content
   hr%water_face=-upward*dt;hr%gas_face=-hr%water_face
   hr%water_in=0;hr%water_out=sink*dt
   hr%gas_in=sink*dt;hr%gas_out=0
   hr%gas_source_t=atmosphere%air_c;hr%gas_source_available=.true.
   hr%water_boundary_t=[atmosphere%air_c,heat_base%water_boundary_t(2)]
   hr%gas_boundary_t=[atmosphere%air_c,heat_base%gas_boundary_t(2)]
   hr%water_boundary_available=.true.;hr%gas_boundary_available=.true.
   call prepare_b2_soil_heat_response(hr,seconds,response)
   if(.not.response%ready)then
    result%status=B2_INTERVAL_ENERGY;return
   endif
   endpoint_request=ar
   call build_process_hydraulic_view(water%candidate_state,endpoint_request%hydraulic,ok)
   if(.not.ok)return
   call capacity%evaluate(water%candidate_state,cap)
   if(cap%status/=SURFACE_EVAP_CAPACITY_AVAILABLE)return
   endpoint_request%hydraulic_capacity_mm=max(0d0,cap%evaporation_capacity)*dt*10
   endpoint_request%heat_conductance=response%conductance_w_m2_k
   endpoint_request%heat_intercept_c=response%intercept_c
   call trial_b2_shared_surface(endpoint_request,endpoint)
   if(.not.endpoint%produced)then
    result%status=B2_INTERVAL_ENERGY;return
   endif
   root_error=maxval(abs(endpoint%root_sink_cm_day-sink))*dt*10
   flux_error=max(abs(endpoint%soil_mm-surface%soil_mm),abs(endpoint%net_rain_mm-surface%net_rain_mm),root_error)
   call trial_b2_soil_heat_response(response,surface%temperature(3),heat,gflux)
   if(.not.heat%produced)then
    result%status=B2_INTERVAL_ENERGY;return
   endif
   heat_error=abs(gflux-surface%g)
   if(flux_error<1d-8.and.heat_error<1d-4)then
    result%surface=surface;result%water=water;result%heat=heat
    result%iterations=it;result%water_residual_mm=water_error
    result%root_endpoint_mismatch_mm=root_error;result%heat_interface_residual_w_m2=heat_error
    result%full_water_residual_mm=10*sum((water%candidate_state%water_content-request%base_state%water_content)* &
     request%parameters%dz)+surface%storage_end_mm-atmosphere%storage_mm-atmosphere%rain_mm &
     +surface%interception_mm-surface%dew_mm+surface%soil_mm+surface%transpiration_mm-water%bottom_flux*dt*10
    if(abs(result%full_water_residual_mm)>1d-7)then
     result%status=B2_INTERVAL_WATER;return
    endif
    result%status=B2_INTERVAL_OK;result%produced=.true.;return
   endif
   guess=water%candidate_state
  enddo
  result%status=B2_INTERVAL_COUPLING
 end subroutine
end module
