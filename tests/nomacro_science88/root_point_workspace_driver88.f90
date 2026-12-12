program root_point_workspace_driver88
 use iso_fortran_env,only:real64,real128,int64
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_richards_legacy_binding
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 use mod_b110_source_sink_provider
 use mod_b110_root_sink_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_surface_water_observation71,only:surface_water71_t
 use mod_reference_root_surface_energy_observer87,only:observe_reference_root_surface_energy87
 use mod_water_energy_observation66
 implicit none
 integer,parameter::n=2
 integer(int64),parameter::WITNESS_MAGIC=int(z'5335525753303838',int64),BASE_MAGIC=int(z'5335525142303838',int64),FAIL_MAGIC=int(z'5335524642303838',int64)
 real(real64),parameter::dt=.001d0,omega=7d0
 type(soil_water_parameter_set_t),target::geometry
 type(b110_default_mvg_parameters_t),target::hydraulic
 type(frozen_liquid75_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::sources
 type(b110_root_sink_provider_t),target::root_a,root_b
 type(point_law_dynamic_top81_provider_t),target::top_a,top_b
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace,fresh_workspace
 type(soil_water_solve_request_t)::q,badq
 type(soil_water_solve_result_t)::baseline,failed,retried,fresh
 type(water_energy_packet66_t)::packet
 type(surface_water71_t)::surface
 real(real64)::point_atmospheric,point_saturated
 logical::point_ready
 real(real64),target::drain(1,n),irrigation(n),ordinary_root(n),rates_a(n),rates_b(n)
 real(real64)::coeff(24,n),head(n),theta(n),k(n),cap(n),dk(n),ice(n)
 integer(int64),allocatable::before(:),after(:),a(:),retry(:),pristine(:),failure(:)
 integer::j,status
 write(*,'(a)')'SCIENCE88_ACTUAL_ROOT_DYNAMIC_POINT_CHANGED_FAILED_FORCING_SAME_WORKSPACE_RETRY_V1'
 coeff=0
 do j=1,n
  coeff(1:7,j)=[.05d0,.45d0,1d0,.02d0,.5d0,1.5d0,1d0/3]
  coeff(8,j)=.02d0;coeff(10,j)=1;coeff(11,j)=.999d0;coeff(12,j)=.99d0
  coeff(22,j)=-1e6;coeff(23,j)=1e-12
 enddo
 call initialize_column_context(spread(10d0,1,n))
 geometry%active_nodes=n;geometry%parameter_set_id=8802
 geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(:n)
 call initialize_b110_default_mvg_parameters(hydraulic,coeff)
 head=-100;ice=[.01d0,.02d0]
 call bind_frozen_liquid75(hyd,hydraulic,dt,ice,omega,status)
 if(status/=FH75_OK)error stop 'frozen root fixture binding'
 call hyd%evaluate(head,theta,k,cap,dk)
 rates_a=[.001d0,.002d0];rates_b=[.003d0,.004d0]
 drain=0;irrigation=0;ordinary_root=0
 call bind_b110_source_sink_provider(sources,drain,irrigation,ordinary_root)
 call bind_b110_root_sink_provider(root_a,rates_a);call bind_b110_root_sink_provider(root_b,rates_b)
 q%parameters=>geometry;q%base_state%active_nodes=n
 q%base_state%pressure_head=head;q%base_state%water_content=theta
 q%base_state%ponding_depth=.1d0;q%base_state%groundwater_level=-200
 q%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;q%boundary%bottom_mode=2
 q%boundary%top_flux=0;q%boundary%bottom_flux=0;q%step_duration=dt
 q%numerical%max_iterations=64;q%numerical%max_backtracking=24
 q%numerical%conductivity_implicit_mode=0;q%numerical%conductivity_mean_method=1
 q%numerical%compartment_balance_tolerance=1e-11_real64;q%numerical%total_balance_tolerance=1e-11_real64
 q%numerical%head_abs_tolerance=1e-13_real64;q%numerical%head_rel_tolerance=1e-13_real64
 q%numerical%ponding_tolerance=1e-13_real64;q%numerical%min_step_duration=1e-12_real64
 q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources
 call bind_point_law_dynamic_top81(top_a,geometry,hydraulic,hyd,theta(1),1,.1d0,dt, &
  .1d0,0d0,0d0,0d0,0d0,.0001d0,.1d0,.001d0,1d0,k(1),status)
 if(status/=POINT81_OK)error stop 'point A binding'
 call bind_point_law_dynamic_top81(top_b,geometry,hydraulic,hyd,theta(1),1,.1d0,dt, &
  100d0,0d0,0d0,0d0,0d0,.0002d0,.1d0,.001d0,1d0,k(1),status)
 if(status/=POINT81_OK)error stop 'point B binding'
 call inspect_point_law_dynamic_top81(top_a,point_ready,point_atmospheric,point_saturated)
 if(.not.point_ready.or.min(point_atmospheric,point_saturated)<0)error stop 'actual point binding'
 q%evaluation%dynamic_top_boundary=>top_a;q%evaluation%root_sink=>root_a
 before=base_words();call save('base-before.bin',before)
 write(*,'(a,1x,i0)')'ACTUAL_BACKEND_CALL',1
 call solver%solve(q,workspace,baseline)
 if(baseline%status/=SW_SOLVE_CONVERGED)error stop 'active root baseline refused'
 call observe_reference_root_surface_energy87(q,baseline,workspace,packet,surface,status)
 if(status/=WE66_OK.or..not.packet%ready)error stop 'baseline root physical receipt'
 if(any(packet%root_sink_kg_m2<=0))error stop 'baseline root sink absent'
 a=witness(baseline,workspace);call save('baseline.bin',a)
 badq=q;badq%numerical%max_iterations=1;badq%evaluation%root_sink=>root_b
 badq%evaluation%dynamic_top_boundary=>top_b
 write(*,'(a,1x,i0)')'ACTUAL_BACKEND_CALL',2
 call solver%solve(badq,workspace,failed)
 if(failed%status/=SW_SOLVE_RETRY_ADVISED.or..not.failed%retry_advised)error stop 'actual root Newton refusal absent'
 if(failed%diagnostics%headcalc_calls<1.or.failed%diagnostics%nonlinear_iterations/=1)error stop 'actual failed backend absent'
 if(.not.allocated(workspace%richards%provider_root_sink))error stop 'actual failed root forcing absent'
 if(any(workspace%richards%provider_root_sink(1:n)/=rates_b))error stop 'failed B root forcing not actually consumed'
 if(workspace%gross_surface_sources_available.or.workspace%converged_surface_result%status/=SW_TOP_BOUNDARY_NOT_RUN)error stop 'unselected surface receipt leaked'
 if(any([workspace%precipitation_rate_cm_day,workspace%irrigation_rate_cm_day,workspace%snowmelt_rate_cm_day,workspace%runon_rate_cm_day]/=0))error stop 'unselected gross sources leaked'
 call observe_reference_root_surface_energy87(badq,failed,workspace,packet,surface,status)
 if(status/=WE66_ROUTE.or.packet%ready.or.surface%ready.or.allocated(packet%root_sink_kg_m2).or.allocated(packet%local_mass_kg_m2))error stop 'old accepted root packet survived failed B'
 failure=[int(failed%status,int64),int(merge(1,0,failed%retry_advised),int64),int(failed%diagnostics%headcalc_calls,int64), &
  int(failed%diagnostics%nonlinear_iterations,int64),int(status,int64),int(merge(1,0,packet%ready),int64), &
  int(merge(1,0,workspace%gross_surface_sources_available),int64),int(workspace%converged_surface_result%status,int64), &
  int(merge(1,0,surface%ready),int64),int(merge(1,0,point_ready),int64), &
  transfer([workspace%richards%provider_root_sink(1:n),failed%candidate_state%pressure_head, &
   failed%candidate_state%water_content,failed%candidate_state%ponding_depth,failed%candidate_state%groundwater_level, &
   failed%top_flux,failed%bottom_flux,workspace%richards%residual(1:n),top_values(top_b), &
   point_atmospheric,point_saturated,workspace%precipitation_rate_cm_day,workspace%irrigation_rate_cm_day, &
   workspace%snowmelt_rate_cm_day,workspace%runon_rate_cm_day],[0_int64])]
 call save('failed-B.bin',[FAIL_MAGIC,1_int64,int(n,int64),int(size(failure),int64),failure])
 write(*,'(a,4(1x,i0))')'ACTUAL_ONE_NEWTON_REFUSAL',failed%status,failed%diagnostics%headcalc_calls,failed%diagnostics%nonlinear_iterations,status
 write(*,'(a)')'ACTUAL_CHANGED_FAILED_B_ROOT_AND_POINT_SURFACE_CAPTURED_ACCEPTED_A_RECEIPTS_CLEARED'
 write(*,'(a,1x,i0)')'ACTUAL_BACKEND_CALL',3
 call solver%solve(q,workspace,retried)
 if(retried%status/=SW_SOLVE_CONVERGED)error stop 'same root workspace retry refused'
 retry=witness(retried,workspace);call save('retry.bin',retry)
 write(*,'(a,1x,i0)')'ACTUAL_BACKEND_CALL',4
 call solver%solve(q,fresh_workspace,fresh)
 if(fresh%status/=SW_SOLVE_CONVERGED)error stop 'pristine root workspace refused'
 pristine=witness(fresh,fresh_workspace);call save('fresh.bin',pristine)
 if(size(a)/=size(retry).or.size(a)/=size(pristine))error stop 'root witness shape'
 if(any(a/=retry).or.any(a/=pristine))error stop 'failed B root data contaminated direct retry A'
 after=base_words();if(any(before/=after))error stop 'base or root provider inputs mutated'
 call save('base-after.bin',after)
 write(*,'(a,2(1x,i0))')'EXACT_ROOT_POINT_BASELINE_RETRY_AND_FRESH_WITNESSES',size(a),size(before)
 write(*,'(a)')'BOUNDED_ROOT_POINT_WORKSPACE_RECONSTRUCTION_NOT_UNIVERSAL_PRIVATE_ROLLBACK'
contains
 function base_words()result(words)
  integer(int64),allocatable::words(:),body(:)
  body=transfer([q%base_state%pressure_head,q%base_state%water_content,q%base_state%ponding_depth,q%base_state%groundwater_level, &
   rates_a,rates_b,ice,geometry%z,geometry%dz,geometry%node_distance,reshape(hydraulic%cofgen,[size(hydraulic%cofgen)]), &
   dt,omega,q%boundary%top_flux,q%boundary%bottom_flux,top_values(top_a),top_values(top_b),point_atmospheric,point_saturated],[0_int64])
  words=[BASE_MAGIC,1_int64,int(n,int64),int(size(body),int64),body]
 end function
 function witness(result,ws)result(words)
  type(soil_water_solve_result_t),intent(in)::result
  type(reference_richards_legacy_workspace_t),intent(in)::ws
  integer(int64),allocatable::words(:),body(:)
  type(water_energy_packet66_t)::p
  type(surface_water71_t)::ps
  integer::code
  call observe_reference_root_surface_energy87(q,result,ws,p,ps,code)
  if(code/=WE66_OK.or..not.p%ready.or..not.ps%ready)error stop 'root point witness physical receipt'
  if(.not.ws%gross_surface_sources_available.or.ws%precipitation_rate_cm_day/=top_a%precipitation_rate)error stop 'A gross sources not reconstructed'
  if(.not.result%integrated_mass_balance_residual_available.or..not.result%native_balance_rate_residual_available)error stop 'missing native balance witness'
  if(any(ws%richards%provider_root_sink(1:n)/=rates_a))error stop 'A root provider not reconstructed'
  if(any(p%source_kg_m2/=0).or.any(p%sink_kg_m2/=p%root_sink_kg_m2))error stop 'root sink duplicated or missing'
  body=[int(result%status,int64),int(merge(1,0,result%retry_advised),int64),int(merge(1,0,p%ready),int64), &
   int(merge(1,0,ws%gross_surface_sources_available),int64),int(ws%converged_surface_result%status,int64),int(merge(1,0,ps%ready),int64),int(ps%regime,int64), &
   transfer([result%candidate_state%pressure_head,result%candidate_state%water_content,result%candidate_state%ponding_depth, &
    result%candidate_state%groundwater_level,result%top_flux,result%bottom_flux,result%integrated_mass_balance_residual_cm, &
    result%native_balance_rate_residual_cm_per_day,ws%richards%residual(1:n),ws%state_binding%h,ws%state_binding%theta, &
    ws%state_binding%kmean,ws%richards%head_gradient(2:n),ws%richards%provider_root_sink(1:n), &
    ws%richards%source(1:n),ws%richards%sink(1:n),p%root_sink_kg_m2,p%source_kg_m2,p%sink_kg_m2,p%face_kg_m2, &
    p%theta_start,p%theta_end,p%head_start_cm,p%head_end_cm,p%dz_cm,p%dt_day, &
    ws%precipitation_rate_cm_day,ws%irrigation_rate_cm_day,ws%snowmelt_rate_cm_day,ws%runon_rate_cm_day, &
    ps%dt_day,ps%pond0_cm,ps%pond1_cm,ps%qtop_cm_day,ps%rain_cm_day,ps%bare_evaporation_cm_day,ps%pond_evaporation_cm_day,ps%runoff_cm, &
    ps%pond0_kg_m2,ps%pond1_kg_m2,ps%rain_kg_m2,ps%bare_evaporation_kg_m2,ps%pond_evaporation_kg_m2,ps%runoff_kg_m2,ps%infiltration_kg_m2, &
    point_atmospheric,point_saturated],[0_int64]), &
   transfer(p%local_mass_kg_m2,[0_int64]),transfer(p%native_local_mass_kg_m2,[0_int64]),transfer(ps%surface_mass_residual_kg_m2,[0_int64])]
  words=[WITNESS_MAGIC,1_int64,int(n,int64),int(size(body),int64),body]
 end function
 function top_values(top)result(v)
  type(point_law_dynamic_top81_provider_t),intent(in)::top
  real(real64)::v(12)
  v=[top%previous_ponding_depth,top%step_duration,top%precipitation_rate,top%irrigation_rate,top%snowmelt_rate,top%runon_rate, &
   top%potential_bare_soil_evaporation,top%potential_pond_evaporation,top%ponding_max,top%runoff_resistance,top%runoff_exponent,top%fixed_top_node_conductivity]
 end function
 subroutine save(path,words)
  character(*),intent(in)::path
  integer(int64),intent(in)::words(:)
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new');write(unit)words;close(unit)
 end subroutine
end program
