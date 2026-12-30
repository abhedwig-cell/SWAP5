! Experimental publication of an already solved native B2 interval through
! existing F-KT reference-floor ownership. NO temporal accuracy certificate is
! fabricated. All physical solve/energy guards remain native B2's owners.
module mod_b2_kernel_state_adapter
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_transaction_reference,only:transaction_state_t,trial_outcome_t,TX_MASS_MISSING_NONE
 use mod_canonical_contracts
 use mod_kernel_transactions
 use mod_b2_interval_state
 use mod_b2_coupled_interval,only:b2_interval_result_t,B2_INTERVAL_OK
 use mod_b2_shared_surface_energy,only:b2_surface_request_t,B2_LIQUID_CP
 use mod_linear_mixture_sensible_storage,only:linear_mixture_sensible_storage_parameters_t
 use mod_crop_b111_pressure_head_average,only:compute_b111_pressure_head_average,CROP_HAVG_OK
 use mod_b2_winter_state
 use mod_b2_seasonal_coupled_interval,only:b2_seasonal_result_t,b2_seasonal_numerics_t,bind_b2_seasonal_numerics
 use mod_pure_water_phase31,only:PW31_FUSION,PW31_LIQUID_CP
 implicit none
 private
 type,extends(transaction_state_t)::b2_kernel_physical_t
  type(b2_interval_state_t)::value
  real(real64),allocatable::dz_cm(:)
  type(linear_mixture_sensible_storage_parameters_t),allocatable::material(:)
  real(real64)::day_offset=0d0
  type(b2_winter_state_t),allocatable::winter,canopy
  real(real64)::pool_ice_cp=0
 contains
  procedure::clone=>clone_physical
 end type
 type,extends(kernel_parameters_t)::b2_publication_parameters_t
 end type
 type,extends(canonical_forcing_t)::b2_publication_forcing_t
  type(b2_interval_state_t)::candidate
  type(b2_interval_result_t)::result
  type(b2_surface_request_t)::atmosphere
  type(b2_seasonal_result_t),allocatable::seasonal
  type(b2_winter_state_t),allocatable::next_canopy
  real(real64)::snow_mm=0
  real(real64)::whole_energy_abs_j=.02d0,whole_energy_w=1d-4
 end type
 type,extends(kernel_model_t)::b2_publication_model_t
  type(b2_publication_forcing_t)::forcing
  logical::bound=.false.
 contains
  procedure::configure_parameters=>configure
  procedure::execution_admitted=>admitted
  procedure::prepare_interval=>prepare
  procedure::advance=>advance
  procedure::storage=>storage
  procedure::temporal_error=>temporal_unavailable
  procedure::storage_accounting_status=>storage_status
 end type
 public::initialize_b2_kernel_state,commit_b2_kernel_candidate,snapshot_b2_kernel_state
 public::sample_b2_kernel_germination_head
 public::commit_b2_seasonal_kernel_candidate
 public::restore_b2_kernel_state
contains
 subroutine restore_b2_kernel_state(initial,dz_cm,material,lineage_id,initial_day,committed,status,winter,canopy,pool_ice_cp)
  type(b2_interval_state_t),intent(in)::initial
  real(real64),intent(in)::dz_cm(:),initial_day,pool_ice_cp
  type(linear_mixture_sensible_storage_parameters_t),intent(in)::material(:)
  integer(int64),intent(in)::lineage_id
  type(kernel_committed_state_t),intent(out)::committed
  integer,intent(out)::status
  type(b2_winter_state_t),intent(in)::winter,canopy
  type(kernel_committed_state_t)::temporary
  class(transaction_state_t),allocatable::physical
  logical::available
  status=1
  call initialize_b2_kernel_state(initial,dz_cm,material,lineage_id,initial_day,temporary,status,winter,canopy,pool_ice_cp)
  if(status/=0)return
  call temporary%snapshot(physical,available);if(.not.available)then;status=1;return;endif
  ! Revision is the retained, CRC-checked native accepted-step counter. Never
  ! reconstruct provenance from time-series products or inferred crop totals.
  call kernel_reconstruct_committed_state_trusted(committed,lineage_id,initial%accepted_steps,physical, &
   initial_day,.true.,available,status)
  if(.not.available)status=1
 end subroutine
 subroutine clone_physical(self,copy)
  class(b2_kernel_physical_t),intent(in)::self
  class(transaction_state_t),allocatable,intent(out)::copy
  allocate(b2_kernel_physical_t::copy)
  select type(copy)
  type is(b2_kernel_physical_t)
   copy%value=self%value;copy%dz_cm=self%dz_cm;copy%material=self%material;copy%day_offset=self%day_offset
   if(allocated(self%winter))copy%winter=self%winter
   if(allocated(self%canopy))copy%canopy=self%canopy
   copy%pool_ice_cp=self%pool_ice_cp
  end select
 end subroutine
 subroutine initialize_b2_kernel_state(initial,dz_cm,material,lineage_id,initial_day,committed,status,winter,canopy,pool_ice_cp)
  type(b2_interval_state_t),intent(in)::initial
  real(real64),intent(in)::dz_cm(:),initial_day
  type(linear_mixture_sensible_storage_parameters_t),intent(in)::material(:)
  integer(int64),intent(in)::lineage_id
  type(kernel_committed_state_t),intent(out)::committed
  integer,intent(out)::status
  type(b2_winter_state_t),optional,intent(in)::winter,canopy
  real(real64),optional,intent(in)::pool_ice_cp
  class(transaction_state_t),allocatable::physical
  logical::ok
  integer::n,i
  status=1
  if(.not.validate_b2_interval_state(initial))return
  n=initial%water%active_nodes
  if(size(dz_cm)/=n.or.size(material)/=n.or.any(.not.ieee_is_finite(dz_cm)).or.any(dz_cm<=0))return
  if(.not.ieee_is_finite(initial_day))return
  do i=1,n
   if(.not.material(i)%ready())return
   if(material(i)%reference_temperature_c/=0d0)return
   if(initial%water%water_content(i)>material(i)%theta_sat)return
  enddo
  if(present(winter).neqv.present(canopy))return
  if(present(winter))then
   if(.not.present(pool_ice_cp))return
   if(.not.ieee_is_finite(pool_ice_cp).or.pool_ice_cp<=0)return
   if(.not.validate_b2_winter_state(winter).or..not.validate_b2_winter_state(canopy))return
   if(winter%identity/=initial%identity.or.canopy%identity/=initial%identity)return
   if(winter%time_seconds/=initial%time_seconds.or.canopy%time_seconds/=initial%time_seconds)return
   if(winter%accepted_steps/=initial%accepted_steps.or.canopy%accepted_steps/=initial%accepted_steps)return
   if(size(winter%liquid_theta)/=n.or.size(canopy%liquid_theta)/=n)return
   if(any(abs(winter%liquid_theta+winter%ice_theta-initial%water%water_content)>1d-12))return
   if(any(winter%liquid_theta/=canopy%liquid_theta).or.any(winter%ice_theta/=canopy%ice_theta))return
  endif
  allocate(b2_kernel_physical_t::physical)
  select type(physical)
  type is(b2_kernel_physical_t)
   physical%value=initial;physical%dz_cm=dz_cm;physical%material=material
   physical%day_offset=initial_day-initial%time_seconds/86400d0
   if(present(winter))then
    physical%winter=winter;physical%canopy=canopy;physical%pool_ice_cp=pool_ice_cp
   endif
  end select
  call committed%initialize(lineage_id,physical,ok,initial_time=initial_day)
  if(ok)status=0
 end subroutine
 subroutine commit_b2_seasonal_kernel_candidate(committed,staged,next_canopy,result,atmosphere,snow_mm,before,status,numerical_mode)
  type(kernel_committed_state_t),intent(inout)::committed
  type(b2_interval_state_t),intent(in)::staged
  type(b2_winter_state_t),intent(in)::next_canopy
  type(b2_seasonal_result_t),intent(in)::result
  type(b2_surface_request_t),intent(in)::atmosphere
  real(real64),intent(in)::snow_mm
  type(kernel_checkpoint_t),intent(out)::before
  integer,intent(out)::status
  character(*),optional,intent(in)::numerical_mode
  type(b2_seasonal_numerics_t)::numerical
  type(b2_publication_model_t),target::model
  type(b2_publication_parameters_t)::parameters
  type(b2_publication_forcing_t)::forcing
  type(kernel_executor_t)::executor
  type(kernel_reference_floor_result_t)::receipt
  type(kernel_reference_floor_candidate_t)::candidate
  type(kernel_diagnostics_t)::diagnostics
  type(kernel_committed_state_t)::pending
  real(real64)::t0,t1
  logical::ok
  class(transaction_state_t),allocatable::physical
  status=1
  if(present(numerical_mode))then
   call bind_b2_seasonal_numerics(numerical_mode,numerical,status)
   if(status/=0)return
   status=1
  endif
  forcing%whole_energy_abs_j=numerical%whole_energy_abs_j;forcing%whole_energy_w=numerical%whole_energy_w
  call committed%capture_checkpoint(before,ok);if(.not.ok)return
  call committed%current_time(t0,ok);if(.not.ok)return
  if(.not.ieee_is_finite(atmosphere%seconds).or.atmosphere%seconds<=0)return
  call committed%snapshot(physical,ok);if(.not.ok)return
  select type(physical)
  type is(b2_kernel_physical_t)
   t1=physical%day_offset+staged%time_seconds/86400d0
  class default
   return
  end select
  forcing%candidate=staged;forcing%seasonal=result;forcing%next_canopy=next_canopy
  forcing%atmosphere=atmosphere;forcing%snow_mm=snow_mm
  call executor%bind_model(model)
  call executor%sample_reference_floor_interval(parameters,committed,forcing,t0,t1, &
   1d-7,receipt,candidate,diagnostics)
  if(.not.receipt%sample_valid.or..not.candidate%ready())return
  pending=committed
  call executor%commit_reference_floor_candidate(pending,candidate,diagnostics,ok);if(.not.ok)return
  committed=pending;status=0
 end subroutine
 subroutine snapshot_b2_kernel_state(committed,state,available)
  type(kernel_committed_state_t),intent(in)::committed
  type(b2_interval_state_t),intent(out)::state
  logical,intent(out)::available
  class(transaction_state_t),allocatable::physical
  state=b2_interval_state_t()
  call committed%snapshot(physical,available);if(.not.available)return
  available=.false.
  select type(physical)
  type is(b2_kernel_physical_t)
   state=physical%value;available=.true.
  end select
 end subroutine
 subroutine sample_b2_kernel_germination_head(committed,depth_cm,head,status)
  type(kernel_committed_state_t),intent(in)::committed
  real(real64),intent(in)::depth_cm
  real(real64),intent(out)::head
  integer,intent(out)::status
  class(transaction_state_t),allocatable::physical
  logical::available
  integer::code
  head=0;status=1
  if(.not.committed%ready().or..not.committed%time_is_bound())return
  call committed%snapshot(physical,available);if(.not.available)return
  select type(physical)
  type is(b2_kernel_physical_t)
   call compute_b111_pressure_head_average(depth_cm,physical%dz_cm,physical%value%water%pressure_head,head,code)
   if(code/=CROP_HAVG_OK)return
   status=0
  end select
 end subroutine
 subroutine commit_b2_kernel_candidate(committed,staged,result,atmosphere,before,status)
  type(kernel_committed_state_t),intent(inout)::committed
  type(b2_interval_state_t),intent(in)::staged
  type(b2_interval_result_t),intent(in)::result
  type(b2_surface_request_t),intent(in)::atmosphere
  type(kernel_checkpoint_t),intent(out)::before
  integer,intent(out)::status
  type(b2_publication_model_t),target::model
  type(b2_publication_parameters_t)::parameters
  type(b2_publication_forcing_t)::forcing
  type(kernel_executor_t)::executor
  type(kernel_reference_floor_result_t)::receipt
  type(kernel_reference_floor_candidate_t)::candidate
  type(kernel_diagnostics_t)::diagnostics
  type(kernel_committed_state_t)::pending
  real(real64)::t0,t1
  logical::ok
  class(transaction_state_t),allocatable::physical
  status=1
  call committed%capture_checkpoint(before,ok);if(.not.ok)return
  call committed%current_time(t0,ok);if(.not.ok)return
  if(.not.ieee_is_finite(atmosphere%seconds).or.atmosphere%seconds<=0)return
  call committed%snapshot(physical,ok);if(.not.ok)return
  select type(physical)
  type is(b2_kernel_physical_t)
   t1=physical%day_offset+staged%time_seconds/86400d0
  class default
   return
  end select
  forcing%candidate=staged;forcing%result=result;forcing%atmosphere=atmosphere
  call executor%bind_model(model)
  call executor%sample_reference_floor_interval(parameters,committed,forcing,t0,t1,1d-7,receipt,candidate,diagnostics)
  if(.not.receipt%sample_valid.or..not.candidate%ready())return
  pending=committed
  call executor%commit_reference_floor_candidate(pending,candidate,diagnostics,ok)
  if(.not.ok)return
  committed=pending;status=0
 end subroutine
 subroutine configure(self,parameters)
  class(b2_publication_model_t),intent(inout)::self
  class(kernel_parameters_t),intent(in)::parameters
  self%bound=.false.
 end subroutine
 logical function admitted(self,parameters,numerical_config)result(ok)
  class(b2_publication_model_t),intent(in)::self
  class(kernel_parameters_t),intent(in)::parameters
  type(canonical_numerical_config_t),intent(in)::numerical_config
  ok=.false.
  select type(parameters)
  type is(b2_publication_parameters_t)
   ok=numerical_config%max_committed_substeps==1.and.numerical_config%transaction%max_retries==0
  end select
 end function
 subroutine prepare(self,forcing,interval,config)
  class(b2_publication_model_t),intent(inout)::self
  class(canonical_forcing_t),intent(in)::forcing
  type(canonical_interval_t),intent(in)::interval
  type(canonical_numerical_config_t),intent(in)::config
  self%bound=.false.
  select type(forcing)
  type is(b2_publication_forcing_t)
   self%forcing=forcing;self%bound=.true.
  end select
 end subroutine
 subroutine advance(self,state,t0,t1,outcome)
  class(b2_publication_model_t),intent(inout)::self
  class(transaction_state_t),intent(inout)::state
  real(real64),intent(in)::t0,t1
  type(trial_outcome_t),intent(out)::outcome
  type(b2_interval_state_t)::next
  real(real64)::dt,seconds,external,stock0,stock1,energy0,energy1,root_mm,bottom_mm
  integer::s,n
  outcome=trial_outcome_t();if(.not.self%bound)return
  select type(state)
  type is(b2_kernel_physical_t)
   if(allocated(self%forcing%seasonal))then
    call advance_seasonal(state,t0,t1,self%forcing,outcome)
    return
   endif
   associate(f=>self%forcing,r=>self%forcing%result,a=>self%forcing%atmosphere)
    n=state%value%water%active_nodes;dt=t1-t0;seconds=a%seconds
    if(abs(t0-state%day_offset-state%value%time_seconds/86400d0)>1d-10)return
    if(abs(dt*86400d0-seconds)>1d-5)return
    if(.not.r%produced.or.r%status/=B2_INTERVAL_OK.or..not.r%whole_caloric_available)return
    if(.not.a%caloric_mode.or..not.a%caloric_inputs_available)return
    ! Phase stocks are not members of this warm carrier. Future seasonal owner
    ! must extend the state before publishing freezing/pool intervals here.
    if(a%ground_phase_active.or.a%canopy_phase_active)return
    if(state%value%water%ponding_depth/=0.or.f%candidate%water%ponding_depth/=0)return
    if(a%storage_mm/=state%value%canopy_storage_mm)return
    if(a%canopy_water_temperature0_c/=state%value%canopy_temperature_c)return
    next=state%value
    call accept_b2_interval_candidate(next,f%candidate,state%value%accepted_steps,s)
    if(s/=B2_STATE_OK)return
    if(abs(next%time_seconds-state%value%time_seconds-seconds)>1d-7)return
    if(.not.allocated(r%water%candidate_state%pressure_head).or..not.allocated(r%water%candidate_state%water_content))return
    if(.not.allocated(r%heat%temperature).or..not.allocated(r%surface%root_sink_cm_day))return
    if(size(r%water%candidate_state%pressure_head)/=n.or.size(r%water%candidate_state%water_content)/=n)return
    if(size(r%heat%temperature)/=n.or.size(r%surface%root_sink_cm_day)/=n)return
    if(any(next%water%pressure_head/=r%water%candidate_state%pressure_head))return
    if(any(next%water%water_content/=r%water%candidate_state%water_content))return
    block
     integer::i
     do i=1,n
      if(next%water%water_content(i)>state%material(i)%theta_sat)return
     enddo
    end block
    if(any(next%soil_temperature_c/=r%heat%temperature))return
    if(next%canopy_storage_mm/=r%surface%storage_end_mm)return
    if(next%canopy_temperature_c/=r%surface%canopy_water_temperature1_c)return
    if(next%boesten%spev/=r%surface%boesten_candidate%spev.or.next%boesten%saev/=r%surface%boesten_candidate%saev)return
    if(.not.all(ieee_is_finite([r%full_water_residual_mm,r%whole_caloric_residual_j_m2, &
     r%root_endpoint_mismatch_mm,r%heat_interface_residual_w_m2,r%root_enthalpy_mismatch_w_m2, &
     r%top_liquid_mismatch_w_m2,r%water%bottom_flux,a%rain_mm,r%surface%interception_mm,r%surface%dew_mm, &
     r%surface%soil_mm,r%surface%transpiration_mm,r%whole_external_j_m2])))return
    if(abs(r%full_water_residual_mm)>1d-7.or.r%root_endpoint_mismatch_mm>=1d-8)return
    if(abs(r%heat_interface_residual_w_m2)>=1d-4.or.abs(r%root_enthalpy_mismatch_w_m2)>=1d-5.or. &
     abs(r%top_liquid_mismatch_w_m2)>=1d-5)return
    if(abs(r%whole_caloric_residual_j_m2)>=max(.01d0,seconds*1d-4))return
    root_mm=sum(r%surface%root_sink_cm_day)*dt*10
    if(abs(root_mm-r%surface%transpiration_mm)>1d-8)return
    stock0=water_stock(state%value,state%dz_cm);stock1=water_stock(next,state%dz_cm)
    bottom_mm=r%water%bottom_flux*dt*10
    external=a%rain_mm+r%surface%dew_mm+bottom_mm-r%surface%interception_mm-r%surface%soil_mm-root_mm
    if(abs(stock1-stock0-external)>1d-7)return
    energy0=caloric_stock(state%value,state%dz_cm,state%material)
    energy1=caloric_stock(next,state%dz_cm,state%material)
    if(.not.all(ieee_is_finite([energy0,energy1])))return
    if(abs(energy1-energy0-r%whole_external_j_m2)>=max(.01d0,seconds*1d-4))return
    outcome%mass_in=a%rain_mm+r%surface%dew_mm+max(0d0,bottom_mm)+max(0d0,-r%surface%soil_mm)
    outcome%mass_out=r%surface%interception_mm+root_mm+max(0d0,-bottom_mm)+max(0d0,r%surface%soil_mm)
    if(min(outcome%mass_in,outcome%mass_out)<0)return
    state%value=next
    outcome%mass_accounting_complete=.true.;outcome%missing_mass_contribution_mask=TX_MASS_MISSING_NONE
    outcome%solver_ok=.true.;outcome%nonlinear_iterations=r%iterations
   end associate
  end select
 end subroutine
 subroutine advance_seasonal(state,t0,t1,f,outcome)
  type(b2_kernel_physical_t),intent(inout)::state
  real(real64),intent(in)::t0,t1
  type(b2_publication_forcing_t),intent(in)::f
  type(trial_outcome_t),intent(out)::outcome
  type(b2_kernel_physical_t)::next
  real(real64)::dt,seconds,root_mm,bottom_mm,external,energy_change
  integer::s,n
  outcome=trial_outcome_t()
  if(.not.allocated(state%winter).or..not.allocated(state%canopy).or..not.allocated(f%next_canopy))return
  associate(r=>f%seasonal,a=>f%atmosphere)
   n=state%value%water%active_nodes;dt=t1-t0;seconds=a%seconds
   if(abs(t0-state%day_offset-state%value%time_seconds/86400d0)>1d-10)return
   if(abs(dt*86400d0-seconds)>1d-5)return
   if(.not.r%produced.or.r%status/=0.or..not.r%heat%produced.or..not.r%surface%produced)return
   if(.not.all(ieee_is_finite([f%snow_mm,a%rain_mm,r%water_residual_mm,r%whole_enthalpy_residual_j_m2, &
    r%whole_external_j_m2,r%water%bottom_flux,r%ground%runoff])))return
   if(min(f%snow_mm,a%rain_mm,r%ground%runoff)<0)return
   if(abs(r%water_residual_mm)>1d-7.or.abs(r%whole_enthalpy_residual_j_m2)>max(f%whole_energy_abs_j,seconds*f%whole_energy_w))return
   next=state
   call accept_b2_interval_candidate(next%value,f%candidate,state%value%accepted_steps,s);if(s/=0)return
   call accept_b2_winter_candidate(r%winter_candidate,next%winter,s);if(s/=0)return
   call accept_b2_winter_candidate(f%next_canopy,next%canopy,s);if(s/=0)return
   if(abs(next%value%time_seconds-state%value%time_seconds-seconds)>1d-7)return
   if(next%winter%time_seconds/=next%value%time_seconds.or.next%canopy%time_seconds/=next%value%time_seconds)return
   if(.not.allocated(r%accepted_water%pressure_head).or..not.allocated(r%accepted_water%water_content))return
   if(.not.allocated(r%heat%temperature_c).or..not.allocated(r%surface%root_sink_cm_day))return
   if(size(r%accepted_water%pressure_head)/=n.or.size(r%accepted_water%water_content)/=n.or.size(r%heat%temperature_c)/=n)return
   if(size(r%surface%root_sink_cm_day)/=n)return
   if(any(next%value%water%pressure_head/=r%accepted_water%pressure_head))return
   if(any(next%value%water%water_content/=r%accepted_water%water_content))return
   if(any(next%value%soil_temperature_c/=r%heat%temperature_c))return
   if(any(abs(next%winter%liquid_theta+next%winter%ice_theta-next%value%water%water_content)>1d-12))return
   if(any(next%canopy%liquid_theta/=next%winter%liquid_theta).or.any(next%canopy%ice_theta/=next%winter%ice_theta))return
   if(next%value%canopy_storage_mm/=next%canopy%surface%water%liquid+next%canopy%surface%water%ice)return
   if(next%value%canopy_temperature_c/=next%canopy%surface%water%temperature)return
   if(next%value%boesten%spev/=r%surface%boesten_candidate%spev.or.next%value%boesten%saev/=r%surface%boesten_candidate%saev)return
   root_mm=sum(r%surface%root_sink_cm_day)*dt*10
   if(abs(root_mm-r%surface%transpiration_mm)>1d-8)return
   bottom_mm=r%water%bottom_flux*dt*10
   external=a%rain_mm+f%snow_mm+r%surface%dew_mm+bottom_mm-r%surface%interception_mm-r%surface%soil_mm-root_mm-r%ground%runoff
   if(abs(seasonal_water_stock(next)-seasonal_water_stock(state)-external)>1d-7)return
   energy_change=seasonal_caloric_stock(next)-seasonal_caloric_stock(state)
   if(.not.ieee_is_finite(energy_change))return
   if(abs(energy_change-r%whole_external_j_m2)>max(f%whole_energy_abs_j,seconds*f%whole_energy_w))return
   outcome%mass_in=a%rain_mm+f%snow_mm+r%surface%dew_mm+max(0d0,bottom_mm)+max(0d0,-r%surface%soil_mm)
   outcome%mass_out=r%surface%interception_mm+root_mm+r%ground%runoff+max(0d0,-bottom_mm)+max(0d0,r%surface%soil_mm)
   if(min(outcome%mass_in,outcome%mass_out)<0)return
   state=next;outcome%mass_accounting_complete=.true.;outcome%missing_mass_contribution_mask=TX_MASS_MISSING_NONE
   outcome%solver_ok=.true.;outcome%nonlinear_iterations=r%iterations
  end associate
 end subroutine
 real(real64) function seasonal_water_stock(s)result(v)
  type(b2_kernel_physical_t),intent(in)::s
  v=10*sum(s%value%water%water_content*s%dz_cm)+s%winter%surface%water%liquid+s%winter%surface%water%ice &
   +s%canopy%surface%water%liquid+s%canopy%surface%water%ice
 end function
 real(real64) function seasonal_caloric_stock(s)result(v)
  type(b2_kernel_physical_t),intent(in)::s
  real(real64)::t,total
  integer::i
  v=0
  do i=1,size(s%dz_cm)
   t=s%value%soil_temperature_c(i);total=s%value%water%water_content(i)
   v=v+1d4*s%dz_cm(i)*(s%material(i)%solid_heat_capacity_j_cm3_k+s%material(i)%gas_heat_capacity_j_cm3_k* &
    (s%material(i)%theta_sat-total))*t+10*s%dz_cm(i)*(s%winter%liquid_theta(i)*PW31_LIQUID_CP*t+ &
    s%winter%ice_theta(i)*(2100d0*t-PW31_FUSION))
  enddo
  v=v+pool_stock(s%winter%surface%water%liquid,s%winter%surface%water%ice,s%winter%surface%water%temperature,s%pool_ice_cp) &
   +pool_stock(s%canopy%surface%water%liquid,s%canopy%surface%water%ice,s%canopy%surface%water%temperature,s%pool_ice_cp)
 end function
 real(real64) function pool_stock(liquid,ice,t,ice_cp)result(v)
  real(real64),intent(in)::liquid,ice,t,ice_cp
  v=liquid*PW31_LIQUID_CP*t+ice*(ice_cp*t-PW31_FUSION)
 end function
 real(real64) function water_stock(s,dz)result(v)
  type(b2_interval_state_t),intent(in)::s
  real(real64),intent(in)::dz(:)
  v=10*sum(s%water%water_content*dz)+s%canopy_storage_mm+10*s%water%ponding_depth
 end function
 real(real64) function caloric_stock(s,dz,material)result(v)
  type(b2_interval_state_t),intent(in)::s
  real(real64),intent(in)::dz(:)
  type(linear_mixture_sensible_storage_parameters_t),intent(in)::material(:)
  integer::i
  v=B2_LIQUID_CP*s%canopy_storage_mm*s%canopy_temperature_c
  do i=1,size(dz)
   v=v+1d4*dz(i)*(material(i)%solid_heat_capacity_j_cm3_k+material(i)%liquid_heat_capacity_j_cm3_k*s%water%water_content(i)+ &
    material(i)%gas_heat_capacity_j_cm3_k*(material(i)%theta_sat-s%water%water_content(i)))*s%soil_temperature_c(i)
  enddo
 end function
 real(real64) function storage(self,state)result(v)
  class(b2_publication_model_t),intent(in)::self
  class(transaction_state_t),intent(in)::state
  v=huge(0d0)
  select type(state)
  type is(b2_kernel_physical_t)
   if(allocated(state%winter))then
    v=seasonal_water_stock(state)
   else
    v=water_stock(state%value,state%dz_cm)
   endif
  end select
 end function
 subroutine storage_status(self,state,complete,missing_mask)
  class(b2_publication_model_t),intent(in)::self
  class(transaction_state_t),intent(in)::state
  logical,intent(out)::complete
  integer(int64),intent(out)::missing_mask
  complete=.false.;missing_mask=1_int64
  select type(state)
  type is(b2_kernel_physical_t)
   complete=validate_b2_interval_state(state%value).and.allocated(state%dz_cm)
   if(complete)missing_mask=TX_MASS_MISSING_NONE
  end select
 end subroutine
 real(real64) function temporal_unavailable(self,full_state,half_state)result(v)
  class(b2_publication_model_t),intent(in)::self
  class(transaction_state_t),intent(in)::full_state,half_state
  v=huge(0d0)
 end function
end module
