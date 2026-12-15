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
 implicit none
 private
 type,extends(transaction_state_t)::b2_kernel_physical_t
  type(b2_interval_state_t)::value
  real(real64),allocatable::dz_cm(:)
  type(linear_mixture_sensible_storage_parameters_t),allocatable::material(:)
  real(real64)::day_offset=0d0
 contains
  procedure::clone=>clone_physical
 end type
 type,extends(kernel_parameters_t)::b2_publication_parameters_t
 end type
 type,extends(canonical_forcing_t)::b2_publication_forcing_t
  type(b2_interval_state_t)::candidate
  type(b2_interval_result_t)::result
  type(b2_surface_request_t)::atmosphere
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
contains
 subroutine clone_physical(self,copy)
  class(b2_kernel_physical_t),intent(in)::self
  class(transaction_state_t),allocatable,intent(out)::copy
  allocate(b2_kernel_physical_t::copy)
  select type(copy)
  type is(b2_kernel_physical_t)
   copy%value=self%value;copy%dz_cm=self%dz_cm;copy%material=self%material;copy%day_offset=self%day_offset
  end select
 end subroutine
 subroutine initialize_b2_kernel_state(initial,dz_cm,material,lineage_id,initial_day,committed,status)
  type(b2_interval_state_t),intent(in)::initial
  real(real64),intent(in)::dz_cm(:),initial_day
  type(linear_mixture_sensible_storage_parameters_t),intent(in)::material(:)
  integer(int64),intent(in)::lineage_id
  type(kernel_committed_state_t),intent(out)::committed
  integer,intent(out)::status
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
  allocate(b2_kernel_physical_t::physical)
  select type(physical)
  type is(b2_kernel_physical_t)
   physical%value=initial;physical%dz_cm=dz_cm;physical%material=material
   physical%day_offset=initial_day-initial%time_seconds/86400d0
  end select
  call committed%initialize(lineage_id,physical,ok,initial_time=initial_day)
  if(ok)status=0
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
  status=1
  call committed%capture_checkpoint(before,ok);if(.not.ok)return
  call committed%current_time(t0,ok);if(.not.ok)return
  if(.not.ieee_is_finite(atmosphere%seconds).or.atmosphere%seconds<=0)return
  t1=t0+atmosphere%seconds/86400d0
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
   v=water_stock(state%value,state%dz_cm)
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
