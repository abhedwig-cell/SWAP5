module science03_provider_failure_fixture
  use,intrinsic::iso_fortran_env,only:real64
  use mod_soil_water_solver_contract
  implicit none
  type,extends(constitutive_hydraulics_provider_t)::linear_hydraulics_t
  contains
    procedure::evaluate=>hydraulics
  end type
  type::failure_workspace_t
    integer::rate_calls=0,derivative_calls=0,fail_at_rate=0,fail_at_derivative=0
    logical::failed=.false.
  end type
  type,extends(fallible_macropore_storage_provider_t)::bounded_source_t
    type(failure_workspace_t),pointer::work=>null()
  contains
    procedure::evaluate_rate=>rate
    procedure::evaluate_derivative=>derivative
    procedure::evaluate_storage_coupling=>coupling
    procedure::evaluation_failed=>failed
    procedure::permits_source_freezing=>freezing
  end type
contains
  subroutine hydraulics(self,pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
    class(linear_hydraulics_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:)
    real(real64),intent(out)::water_content(:),conductivity(:),capacity(:),dconductivity_dhead(:)
    water_content=.3d0+.001d0*(pressure_head+100d0)
    conductivity=.01d0;capacity=.001d0;dconductivity_dhead=0
  end subroutine
  subroutine rate(self,pressure_head,water_content,exchange_flux,active,surface_area_fraction)
    class(bounded_source_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),water_content(:)
    real(real64),intent(out)::exchange_flux(:)
    logical,intent(out)::active
    real(real64),intent(out),optional::surface_area_fraction
    active=.true.;exchange_flux=0
    if(present(surface_area_fraction))surface_area_fraction=0
    if(self%work%failed)return
    self%work%rate_calls=self%work%rate_calls+1
    if(self%work%fail_at_rate==self%work%rate_calls)then
      self%work%failed=.true.;return
    endif
    exchange_flux=.0002d0
  end subroutine
  subroutine derivative(self,pressure_head,water_content,capacity,dexchange_dhead,derivative_available,active)
    class(bounded_source_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),water_content(:),capacity(:)
    real(real64),intent(out)::dexchange_dhead(:)
    logical,intent(out)::derivative_available,active
    dexchange_dhead=0;derivative_available=.false.;active=.true.
    if(self%work%failed)return
    self%work%derivative_calls=self%work%derivative_calls+1
    if(self%work%fail_at_derivative==self%work%derivative_calls)then
      self%work%failed=.true.;return
    endif
    derivative_available=.true.
  end subroutine
  subroutine coupling(self,pressure_head,water_content,capacity,dexchange_dhead,active,left,right,diagonal_restore,available)
    class(bounded_source_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),water_content(:),capacity(:)
    real(real64),intent(out)::dexchange_dhead(:)
    logical,intent(out)::active,available
    real(real64),allocatable,intent(out)::left(:,:),right(:,:),diagonal_restore(:)
    call self%evaluate_derivative(pressure_head,water_content,capacity,dexchange_dhead,available,active)
    if(.not.available)return
    allocate(left(size(pressure_head),0),right(size(pressure_head),0),diagonal_restore(size(pressure_head)))
    diagonal_restore=0
  end subroutine
  logical function failed(self)
    class(bounded_source_t),intent(in)::self
    failed=self%work%failed
  end function
  logical function freezing(self)
    class(bounded_source_t),intent(in)::self
    freezing=.false.
  end function
end module

program provider_failure_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use MOD_grid,only:numnod,z,dz,disnod
  use science03_provider_failure_fixture
  use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
  use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
  use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
  use mod_b110_source_sink_provider,only:b110_source_sink_provider_t,bind_b110_source_sink_provider
  implicit none
  type(soil_water_parameter_set_t),target::parameters
  type(linear_hydraulics_t),target::hyd
  type(fixed_flux_top_boundary_provider_t),target::top
  type(b110_source_sink_provider_t),target::base_source
  type(failure_workspace_t),target::work
  type(bounded_source_t),target::source
  type(reference_richards_legacy_solver_t)::solver
  type(reference_richards_legacy_workspace_t)::workspace,fresh
  type(soil_water_solve_request_t)::request,before,small
  type(soil_water_solve_result_t)::healthy,rejected,retry,direct
  real(real64)::k(numnod),capacity(numnod),dk(numnod),inventory
  real(real64),target::qdra(1,numnod),qssdi(numnod),qrot(numnod)
  integer::i,last_rate,derivative_count,fail_rates(3),controls
  parameters%active_nodes=numnod;parameters%parameter_set_id=5050302_int64
  parameters%z=z;parameters%dz=dz;parameters%node_distance=disnod(:numnod)
  request%parameters=>parameters;request%base_state%active_nodes=numnod
  request%base_state%pressure_head=[(-100d0,i=1,numnod)]
  allocate(request%base_state%water_content(numnod))
  call hyd%evaluate(request%base_state%pressure_head,request%base_state%water_content,k,capacity,dk)
  request%base_state%groundwater_level=-200
  request%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX;request%boundary%bottom_mode=7
  request%numerical%max_iterations=64;request%numerical%max_backtracking=24
  request%numerical%conductivity_implicit_mode=0;request%numerical%conductivity_mean_method=1
  request%numerical%min_step_duration=1d-12
  request%numerical%compartment_balance_tolerance=1d-12;request%numerical%total_balance_tolerance=1d-12
  request%numerical%head_abs_tolerance=1d-12;request%numerical%head_rel_tolerance=1d-12
  request%numerical%ponding_tolerance=1d-12
  request%evaluation%constitutive=>hyd;request%evaluation%top_boundary=>top
  qdra=0;qssdi=0;qrot=0
  call bind_b110_source_sink_provider(base_source,qdra,qssdi,qrot)
  request%evaluation%source_sink=>base_source
  request%physical%macropore_active=.true.
  request%evaluation%macropore=>source;source%work=>work
  request%step_duration=.001d0;before=request
  call solver%solve(request,workspace,healthy)
  if(healthy%status/=SW_SOLVE_CONVERGED)then
    write(*,*)'HEALTHY_REFUSAL',healthy%status,healthy%diagnostics%route,healthy%diagnostics%nonlinear_iterations, &
      work%rate_calls,work%derivative_calls,healthy%integrated_mass_balance_residual_cm
    error stop 'healthy full native solver control'
  endif
  write(*,'(A,8(1X,Z16.16))')'HEALTHY_BITS',transfer(healthy%candidate_state%pressure_head,[0_int64],numnod), &
    transfer(healthy%candidate_state%water_content,[0_int64],numnod)
  last_rate=work%rate_calls;derivative_count=work%derivative_calls
  if(last_rate<3.or.derivative_count<1)error stop 'native residual/Jacobian/terminal coverage'
  inventory=sum((healthy%candidate_state%water_content-before%base_state%water_content)*dz)- &
    request%step_duration*(healthy%bottom_flux-healthy%top_flux+.0002d0*numnod)
  if(abs(inventory)>2d-14)error stop 'healthy native source inventory'
  controls=0;fail_rates=[1,2,last_rate]
  do i=1,3
    work=failure_workspace_t();work%fail_at_rate=fail_rates(i)
    call solver%solve(request,workspace,rejected)
    if(rejected%status/=SW_SOLVE_RETRY_ADVISED.or..not.rejected%retry_advised)error stop 'rate failure accepted'
    if(.not.work%failed.or.work%rate_calls/=fail_rates(i))error stop 'sticky rate failure lost'
    call base_exact()
    call smaller_retry()
    controls=controls+1
  enddo
  work=failure_workspace_t();work%fail_at_derivative=1
  call solver%solve(request,workspace,rejected)
  if(rejected%status/=SW_SOLVE_RETRY_ADVISED.or..not.rejected%retry_advised)error stop 'derivative failure accepted'
  if(.not.work%failed.or.work%derivative_calls/=1)error stop 'sticky derivative failure lost'
  call base_exact();call smaller_retry();controls=controls+1
  write(*,'(A,3I8,ES27.17)')'NATIVE_PROVIDER_FAILURE_PASS ',controls,last_rate,derivative_count,inventory
contains
  subroutine base_exact()
    if(any(transfer(request%base_state%pressure_head,[0_int64],numnod)/= &
           transfer(before%base_state%pressure_head,[0_int64],numnod)))error stop 'accepted h changed'
    if(any(transfer(request%base_state%water_content,[0_int64],numnod)/= &
           transfer(before%base_state%water_content,[0_int64],numnod)))error stop 'accepted theta changed'
  end subroutine
  subroutine smaller_retry()
    small=request;small%step_duration=request%step_duration/2
    work=failure_workspace_t();call solver%solve(small,workspace,retry)
    work=failure_workspace_t();call solver%solve(small,fresh,direct)
    if(retry%status/=SW_SOLVE_CONVERGED.or.direct%status/=SW_SOLVE_CONVERGED)error stop 'smaller retry refused'
    if(any(transfer(retry%candidate_state%pressure_head,[0_int64],numnod)/= &
           transfer(direct%candidate_state%pressure_head,[0_int64],numnod)))error stop 'smaller retry h differs'
    if(any(transfer(retry%candidate_state%water_content,[0_int64],numnod)/= &
           transfer(direct%candidate_state%water_content,[0_int64],numnod)))error stop 'smaller retry theta differs'
    if(retry%integrated_mass_balance_residual_cm/=direct%integrated_mass_balance_residual_cm)error stop 'retry ledger differs'
  end subroutine
end program
