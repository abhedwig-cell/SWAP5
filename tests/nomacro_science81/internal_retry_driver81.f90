program internal_retry_driver81
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_richards_legacy_binding
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 use mod_b110_source_sink_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_water_energy_observation66
 use mod_surface_water_observation71
 use mod_reference_water_energy_observer66,only:observe_reference_water_energy71,observe_reference_water_energy75,observe_reference_water_energy81
 implicit none
 type(soil_water_parameter_set_t),target::geometry
 type(b110_default_mvg_parameters_t),target::hydraulic,alternate
 type(frozen_liquid75_provider_t),target::hyd,wrong_hyd
 type(b110_source_sink_provider_t),target::sources
 type(point_law_dynamic_top81_provider_t),target::top,wrong_top
 type(b110_dynamic_top_boundary_solver_provider_t),target::warm_top
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace,fresh_workspace
 type(soil_water_solve_request_t)::badq
 type(soil_water_solve_result_t)::badresult,retried,fresh_result
 integer(int64),allocatable::baseline_witness(:),retry_witness(:),fresh_witness(:)
 integer::u
 type(soil_water_solve_request_t)::q
 type(soil_water_solve_result_t)::r
 type(water_energy_packet66_t)::packet
 type(surface_water71_t)::surface
 real(real64),allocatable,target::drain(:,:),irrigation(:),root(:)
 real(real64),allocatable::coeff(:,:),depth(:),head(:),theta(:),k(:),cap(:),dk(:)
 integer(int64),allocatable::before(:),after(:)
 real(real64),parameter::dt=1d-4
 real(real64)::p0,rain,bare,pond_evap,pmax,rsro,saved,nan
 real(real64),allocatable::ice(:)
 integer::old71_status,old75_status
 logical::point_ready
 real(real64)::point_atmospheric,point_saturated
 integer::grid,n,i,j,status,calls,positive=0,negative=0
 character(16)::grid_arg
 call get_command_argument(1,grid_arg);read(grid_arg,*)n
 if(.not.any(n==[2,4]))error stop 'undeclared immutable grid'
 nan=ieee_value(0d0,ieee_quiet_nan)
 write(*,'(a)')'SCIENCE81_SAME_WORKSPACE_REAL_REFUSAL_AND_PRISTINE_RETRY_V1'
  allocate(coeff(24,n),depth(n),head(n),theta(n),k(n),cap(n),dk(n),drain(1,n),irrigation(n),root(n))
  depth=10;depth(2:n:2)=20;head=-100;coeff=0
  ! Literal71 hydraulic material; a declared fixed-ice snapshot selects the new interface.
  do j=1,n
   coeff(1,j)=.02d0;coeff(2,j)=.427494d0;coeff(3,j)=31.225016d0
   coeff(4,j)=.021659d0;coeff(5,j)=.98087d0;coeff(6,j)=1.734737d0
   coeff(7,j)=1-1/coeff(6,j);coeff(8,j)=coeff(4,j);coeff(10,j)=coeff(3,j)
   coeff(11,j)=.999d0;coeff(12,j)=.99d0*coeff(3,j);coeff(22,j)=-1e6;coeff(23,j)=1e-12
  enddo
  call initialize_column_context(depth)
  geometry%active_nodes=n;geometry%parameter_set_id=int(7100+n,int64)
  geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(1:n)
  call initialize_b110_default_mvg_parameters(hydraulic,coeff)
  allocate(ice(n));ice=.01d0;ice(2:n:2)=.02d0
  call bind_frozen_liquid75(hyd,hydraulic,dt,ice,2d0,status)
  if(status/=FH75_OK)error stop 'frozen provider'
  alternate=hydraulic
  call hyd%evaluate(head,theta,k,cap,dk)
  drain=0;irrigation=0;root=0;call bind_b110_source_sink_provider(sources,drain,irrigation,root)
  do i=4,4
   p0=0;rain=1;bare=0;pond_evap=0;pmax=.1d0;rsro=.01d0
   select case(i)
   case(2);p0=.1d0
   case(3);p0=.1d0;pond_evap=.1d0
   case(4);p0=.2d0;rain=100;pmax=.001d0;rsro=.001d0
   case(5);rain=0;bare=.1d0
   case(6);rain=0
   end select
   q=soil_water_solve_request_t();q%parameters=>geometry;q%base_state%active_nodes=n
   q%base_state%pressure_head=head;q%base_state%water_content=theta
   q%base_state%ponding_depth=p0;q%base_state%groundwater_level=-200
   q%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;q%boundary%bottom_mode=2;q%boundary%bottom_flux=0
   q%physical%macropore_active=.false.;q%step_duration=dt
   q%numerical%max_iterations=64;q%numerical%max_backtracking=24
   q%numerical%conductivity_implicit_mode=0;q%numerical%conductivity_mean_method=1
   q%numerical%compartment_balance_tolerance=1d-10;q%numerical%total_balance_tolerance=1d-10
   q%numerical%head_abs_tolerance=1d-13;q%numerical%head_rel_tolerance=1d-13
   q%numerical%ponding_tolerance=1d-13;q%numerical%min_step_duration=1d-12
   call bind_point_law_dynamic_top81(top,geometry,hydraulic,hyd,theta(1),1,p0,dt, &
    rain,0d0,0d0,0d0,bare,pond_evap,pmax,rsro,1d0,k(1),status)
   if(status/=POINT81_OK)error stop 'point boundary bind'
   call bind_frozen_liquid75(wrong_hyd,hydraulic,dt,ice,0d0,status)
   if(status/=FH75_OK)error stop 'wrong ghost probe provider'
   call bind_point_law_dynamic_top81(wrong_top,geometry,hydraulic,wrong_hyd,theta(1),1,p0,dt, &
    rain,0d0,0d0,0d0,bare,pond_evap,pmax,rsro,1d0,k(1),status)
   if(status/=POINT81_OK)error stop 'wrong ghost probe bind'
   call bind_b110_dynamic_top_boundary_solver_provider(warm_top,geometry,hydraulic,1,p0,dt, &
    rain,0d0,0d0,0d0,bare,pond_evap,pmax,rsro,1d0,k(1))
   q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources;q%evaluation%dynamic_top_boundary=>top
   before=transfer([q%base_state%pressure_head,q%base_state%water_content, &
    q%base_state%ponding_depth,q%base_state%groundwater_level],[0_int64])
   call save('base-before.bin',before)
   call solver%solve(q,workspace,r)
   if(r%status/=SW_SOLVE_CONVERGED.or..not.workspace%gross_surface_sources_available)error stop 'baseline solve'
   baseline_witness=witness(r,workspace);call save('baseline.bin',baseline_witness)
   badq=q;badq%numerical%max_iterations=1
   call solver%solve(badq,workspace,badresult)
   if(badresult%status/=SW_SOLVE_RETRY_ADVISED.or..not.badresult%retry_advised)error stop 'actual Newton refusal absent'
   if(badresult%diagnostics%headcalc_calls<1.or.badresult%diagnostics%nonlinear_iterations/=1)error stop 'missing real failed backend'
   if(workspace%gross_surface_sources_available.or.workspace%converged_surface_result%status/=SW_TOP_BOUNDARY_NOT_RUN)error stop 'stale converged receipt survived failed solve'
   if(any([workspace%precipitation_rate_cm_day,workspace%irrigation_rate_cm_day, &
    workspace%snowmelt_rate_cm_day,workspace%runon_rate_cm_day]/=0))error stop 'stale gross source metadata'
   call observe_reference_water_energy81(q,badresult,workspace,packet,surface,status)
   if(status==WE66_OK.or.packet%ready.or.surface%ready)error stop 'failed result observed as physical receipt'
   write(*,'(a,4(1x,i0))')'ACTUAL_ONE_NEWTON_REFUSAL',badresult%status, &
    badresult%diagnostics%headcalc_calls,badresult%diagnostics%nonlinear_iterations,status
   write(*,'(a)')'FAILED_SOLVE_CONVERGED_AND_GROSS_RECEIPTS_CLEARED'
   call solver%solve(q,workspace,retried)
   if(retried%status/=SW_SOLVE_CONVERGED)error stop 'same workspace direct retry'
   retry_witness=witness(retried,workspace);call save('retry.bin',retry_witness)
   call observe_reference_water_energy81(q,retried,workspace,packet,surface,status)
   if(status/=WE66_OK.or..not.packet%ready.or..not.surface%ready)error stop 'retry physical receipt'
   call solver%solve(q,fresh_workspace,fresh_result)
   if(fresh_result%status/=SW_SOLVE_CONVERGED)error stop 'fresh workspace control'
   fresh_witness=witness(fresh_result,fresh_workspace);call save('fresh.bin',fresh_witness)
   if(size(baseline_witness)/=size(retry_witness).or.size(baseline_witness)/=size(fresh_witness))error stop 'witness shape'
   if(any(baseline_witness/=retry_witness).or.any(baseline_witness/=fresh_witness))error stop 'same workspace contamination'
   after=transfer([q%base_state%pressure_head,q%base_state%water_content, &
    q%base_state%ponding_depth,q%base_state%groundwater_level],[0_int64])
   if(any(before/=after))error stop 'base request mutated'
   call save('base-after.bin',after)
   write(*,'(a,2(1x,i0))')'EXACT_BASELINE_RETRY_AND_FRESH_WITNESSES',size(baseline_witness),size(before)
   write(*,'(a)')'BOUNDED_WORKSPACE_RECONSTRUCTION_NOT_UNIVERSAL_PRIVATE_ROLLBACK'
  enddo
contains
 function witness(result,ws)result(words)
  type(soil_water_solve_result_t),intent(in)::result
  type(reference_richards_legacy_workspace_t),intent(in)::ws
  integer(int64),allocatable::words(:)
  if(.not.result%integrated_mass_balance_residual_available.or. &
   .not.result%native_balance_rate_residual_available.or..not.allocated(result%integrated_compartment_residual_cm))error stop 'missing native residual witness'
  if(ws%converged_surface_result%status/=SW_TOP_BOUNDARY_AVAILABLE.or..not.ws%gross_surface_sources_available)error stop 'missing converged physical receipt'
  words=[int(ws%converged_surface_result%status,int64),int(ws%converged_surface_result%regime,int64), &
   transfer([result%candidate_state%pressure_head,result%candidate_state%water_content, &
    result%candidate_state%ponding_depth,result%candidate_state%groundwater_level, &
    result%top_flux,result%bottom_flux,result%integrated_mass_balance_residual_cm, &
    result%native_balance_rate_residual_cm_per_day,result%integrated_compartment_residual_cm, &
    ws%state_binding%h,ws%state_binding%theta,ws%converged_surface_result%actual_top_flux, &
    ws%converged_surface_result%surface_head,ws%converged_surface_result%surface_face_conductivity, &
    ws%converged_surface_result%candidate_ponding_depth,ws%converged_surface_result%bare_soil_evaporation, &
    ws%converged_surface_result%ponded_water_evaporation,ws%converged_surface_result%runoff_depth, &
    ws%converged_surface_result%net_potential_surface_flux,ws%precipitation_rate_cm_day, &
    ws%irrigation_rate_cm_day,ws%snowmelt_rate_cm_day,ws%runon_rate_cm_day],[0_int64])]
 end function
 subroutine save(path,words)
  character(*),intent(in)::path
  integer(int64),intent(in)::words(:)
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new');write(unit)words;close(unit)
 end subroutine
end program
