program caloric_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use MOD_grid,only:numnod,z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_b2_trial_root_sink_provider
 use mod_b2_soil_heat_response
 use mod_process_hydraulic_view,only:build_process_hydraulic_view
 use mod_b2_coupled_interval
 use mod_b2_shared_surface_energy
 use mod_b110_surface_evaporation_capacity_provider
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 use mod_root_water_uptake_process
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_richards_legacy_binding
 implicit none
 type(soil_water_parameter_set_t),target::p
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::source
 type(b2_trial_root_sink_provider_t),target::root
 type(b110_dynamic_top_boundary_solver_provider_t),target::top
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace
 type(soil_water_solve_request_t)::r,saved_request
 type(soil_water_solve_result_t)::v
 type(root_water_uptake_parameters_t)::rp
 type(root_water_uptake_request_t)::rq
 type(b2_surface_request_t)::atmosphere
 type(soil_energy08_request_t)::heat_base
 type(b2_interval_result_t)::result,again,negative
 type(b110_surface_evaporation_capacity_provider_t)::capacity
 type(b2_soil_heat_response_t)::response
 type(b2_surface_result_t)::pre_surface
 logical::ok
 character(40)::arg
 real(real64)::stock,external,c0,c1
 real(real64)::seconds
 integer::i
 real(real64)::cof(24,4),kk(4),cc(4),dd(4),step,endpoint(4),mass,delta
 real(real64),target::drain(1,4),irrigation(4),zero(4)
 integer::status
 call configure_parameters(p,cof)
 call initialize_b110_default_mvg_parameters(hp,cof)
 seconds=60d0
 call get_command_argument(1,arg)
 if(len_trim(arg)>0)read(arg,*)seconds
 step=seconds/86400d0
 call bind_b110_default_mvg_provider(hyd,hp,step)
 drain=0d0;irrigation=0d0;zero=0d0
 call bind_b110_source_sink_provider(source,drain,irrigation,zero)
 rp%active_nodes=4;rp%hlim3h=-200d0;rp%hlim3l=-800d0;rp%hlim4=-8000d0
 rp%adcrh=.5d0;rp%adcrl=.1d0
 rq%rooted_nodes=4;rq%potential_transpiration=.5d0;rq%cumulative_root_fraction=[0d0,.25d0,.5d0,.75d0,1d0]
 call bind_b2_trial_root_sink_provider(root,rp,rq,status)
 if(status/=0)error stop 'root bind'
 r%parameters=>p;r%base_state%active_nodes=4
 r%base_state%pressure_head=[-4100d0,-4100d0,-4100d0,-4100d0]
 allocate(r%base_state%water_content(4))
 call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
 r%base_state%groundwater_level=-10000d0
 r%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;r%boundary%bottom_mode=7
 r%numerical%max_iterations=100;r%numerical%max_backtracking=20
 r%numerical%conductivity_mean_method=1;r%numerical%min_step_duration=1d-10
 r%numerical%compartment_balance_tolerance=1d-10;r%numerical%total_balance_tolerance=1d-10
 r%numerical%head_abs_tolerance=1d-7;r%numerical%head_rel_tolerance=1d-7;r%numerical%ponding_tolerance=1d-10
 call bind_b110_dynamic_top_boundary_solver_provider(top,p,hp,1,0d0,step,0d0,0d0,0d0,0d0,0d0,0d0,0d0,1d0,1d0,implicit_conductivity=.true.)
 r%step_duration=step
 r%evaluation%constitutive=>hyd;r%evaluation%source_sink=>source;r%evaluation%root_sink=>root;r%evaluation%dynamic_top_boundary=>top
 call bind_b110_surface_evaporation_capacity_provider(capacity,p,hp,1,.false.,.false.,ok)
 if(.not.ok)error stop 'capacity bind'
 atmosphere%experimental_enabled=.true.;atmosphere%seconds=seconds
 atmosphere%caloric_mode=.true.;atmosphere%caloric_inputs_available=.true.
 atmosphere%canopy_water_temperature0_c=15;atmosphere%rain_temperature_c=10
 atmosphere%air_c=20;atmosphere%air_q=.009d0;atmosphere%sw_down=400;atmosphere%lw_down=350
 atmosphere%cover=.8d0;atmosphere%lai=3;atmosphere%canopy_capacity_mm=1
 atmosphere%storage_mm=.1d0;atmosphere%rain_mm=.01d0
 atmosphere%ra=40;atmosphere%rb=25;atmosphere%rf=150;atmosphere%stomatal=100
 atmosphere%boesten_parameters%cofred=.54d0
 atmosphere%root_parameters=rp;atmosphere%root_request=rq
 call setup_heat(4,seconds,heat_base)
 heat_base%dz=p%dz
 heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0
 call prepare_b2_soil_heat_response(heat_base,seconds,response)
 print *, 'PRE_HEAT',response%ready,response%status,response%native_status
 call build_process_hydraulic_view(r%base_state,atmosphere%hydraulic,ok)
 atmosphere%heat_conductance=response%conductance_w_m2_k;atmosphere%heat_intercept_c=response%intercept_c
 atmosphere%hydraulic_capacity_mm=1d0
 atmosphere%root_donor_c=heat_base%temperature0
 call trial_b2_shared_surface(atmosphere,pre_surface)
 print *, 'PRE_SURFACE',pre_surface%produced,pre_surface%status,pre_surface%residual
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,result)
 if(.not.result%produced)then
  print *, 'FAILED',result%status,result%iterations,result%water%status
  error stop 'coupled interval failed'
 endif
 mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz) &
 +result%surface%storage_end_mm-atmosphere%storage_mm-atmosphere%rain_mm &
 +result%surface%interception_mm-result%surface%dew_mm+result%surface%soil_mm &
 +result%surface%transpiration_mm-result%water%bottom_flux*step*10
 if(abs(mass)>1d-7)error stop 'independent full water'
 stock=0;external=result%heat%conductive_energy(1)-result%heat%conductive_energy(5) &
 +result%heat%water_energy(1)-result%heat%water_energy(5)+result%heat%gas_energy(1)-result%heat%gas_energy(5)
 do i=1,4
  c0=heat_base%material(i)%solid_heat_capacity_j_cm3_k+4.18d0*heat_base%water0(i) &
   +.0012d0*(.423d0-heat_base%water0(i))
  c1=heat_base%material(i)%solid_heat_capacity_j_cm3_k+4.18d0*result%water%candidate_state%water_content(i) &
   +.0012d0*(.423d0-result%water%candidate_state%water_content(i))
  stock=stock+p%dz(i)*(c1*result%heat%temperature(i)-c0*heat_base%temperature0(i))
  external=external+result%surface%root_sink_cm_day(i)*step*(.0012d0*atmosphere%air_c-4.18d0*result%heat%temperature(i))
 enddo
 if(abs(stock-external)>E08_ENERGY_LIMIT)error stop 'independent actual soil heat'
 print *, 'INDEPENDENT_WATER_HEAT',mass,stock-external
 if(abs(sum(result%surface%root_sink_cm_day)*step*10-result%surface%transpiration_mm)>1d-12)error stop 'root latent'
 if(abs(result%heat_interface_residual_w_m2)>1d-4)error stop 'heat interface'
 rq%potential_transpiration=result%surface%potential_transpiration_mm/(10*step)
 call bind_b2_trial_root_sink_provider(root,rp,rq,status)
 if(status/=0)error stop 'endpoint root configuration'
 call root%evaluate(result%water%candidate_state%pressure_head,result%water%candidate_state%water_content,endpoint)
 if(maxval(abs(endpoint-result%surface%root_sink_cm_day))*step*10>1d-8)error stop 'independent endpoint root' 
 if(any(r%base_state%pressure_head/=-4100d0))error stop 'base mutation'
 ! Individually nonzero cancelling sources have an unowned heat donor.
 drain=.01d0;irrigation=.01d0
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,negative)
 call require_refusal(B2_INTERVAL_DOMAIN)
 drain=0d0;irrigation=0d0
 atmosphere%root_parameters%active_nodes=3
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,negative)
 call require_refusal(B2_INTERVAL_INPUT)
 atmosphere%root_parameters%active_nodes=4
 r%step_duration=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,negative)
 call require_refusal(B2_INTERVAL_INPUT)
 r%step_duration=step
 saved_request=r
 r%base_state%pressure_head=[-4100d0,-4100d0,-4100d0]
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,negative)
 call require_refusal(B2_INTERVAL_INPUT)
 r=saved_request
 heat_base%dz(1)=1d0
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,negative)
 call require_refusal(B2_INTERVAL_INPUT)
 heat_base%dz=p%dz
 r%physical%matrix_area_fraction=[.5d0,1d0,1d0,1d0]
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,negative)
 call require_refusal(B2_INTERVAL_DOMAIN)
 deallocate(r%physical%matrix_area_fraction)
 atmosphere%frost=.true.
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,negative)
 call require_refusal(B2_INTERVAL_DOMAIN)
 atmosphere%frost=.false.
 print *, 'B2_COUPLED_SEVEN_INPUT_DOMAIN_REFUSALS=PASS'
 call trial_b2_coupled_interval(solver,workspace,r,atmosphere,heat_base,capacity,again)
 if(.not.again%produced)error stop 'retry failure'
 if(any(again%water%candidate_state%pressure_head/=result%water%candidate_state%pressure_head))error stop 'retry drift'
 if(.not.result%whole_caloric_available)error stop 'caloric mode unavailable'
 ! Independently rebuild external whole-column energy, including actual gas replacement.
 external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2)*seconds &
  +atmosphere%rain_mm*4180d0*atmosphere%rain_temperature_c &
  -(result%heat%conductive_energy(5)+result%heat%water_energy(5))*1d4 &
  +(result%heat%gas_energy(1)-result%heat%gas_energy(5))*1d4
 do i=1,4
  external=external+.0012d0*result%surface%root_sink_cm_day(i)*step*atmosphere%air_c*1d4
 enddo
 stock=stock*1d4+4180d0*(result%surface%storage_end_mm*result%surface%temperature(1) &
  -atmosphere%storage_mm*atmosphere%canopy_water_temperature0_c)
 if(abs(stock-external)>max(.01d0,seconds*1d-4))error stop 'independent whole caloric closure'
 print *, 'INDEPENDENT_WHOLE_CALORIC_J_M2',stock-external
 print *, 'B2_NATIVE_WHOLE_CALORIC_INTERVAL=PASS' 
 print *, 'ITERATIONS_WATER_ENERGY_ROOT_HEAT',result%iterations,result%full_water_residual_mm, &
 result%surface%energy_residual,result%root_endpoint_mismatch_mm,result%heat_interface_residual_w_m2
 print *, 'ACTUAL_EIC_SOIL_TRANSPIRATION_MM',result%surface%interception_mm,result%surface%soil_mm,result%surface%transpiration_mm
contains
 subroutine require_refusal(expected)
  integer,intent(in)::expected
  if(negative%produced.or.negative%status/=expected)then
   print *, 'NEGATIVE_STATUS',negative%status,'EXPECTED',expected
   error stop 'invalid coupled request accepted or misclassified'
  endif
 end subroutine

 subroutine configure_parameters(parameters, cofgen)
    type(soil_water_parameter_set_t), target, intent(out) :: parameters
    real(real64), intent(out) :: cofgen(24,numnod)
    integer :: i

    parameters%parameter_set_id = 380038_int64
    parameters%active_nodes = numnod
    allocate(parameters%z(numnod), parameters%dz(numnod), parameters%node_distance(numnod))
    parameters%z = z
    parameters%dz = dz
    parameters%node_distance = disnod(1:numnod)
    cofgen = 0.0_real64
    do i = 1, numnod
      cofgen(1,i)=0.032_real64; cofgen(2,i)=0.423_real64; cofgen(3,i)=4.75_real64
      cofgen(4,i)=0.0135_real64; cofgen(5,i)=0.365_real64; cofgen(6,i)=1.455_real64
      cofgen(7,i)=1.0_real64-1.0_real64/cofgen(6,i); cofgen(8,i)=cofgen(4,i)
      cofgen(9,i)=0.0_real64; cofgen(10,i)=cofgen(3,i); cofgen(11,i)=0.999_real64
      cofgen(12,i)=0.99_real64*cofgen(3,i); cofgen(22,i)=-1.0e6_real64; cofgen(23,i)=1.0e-12_real64
    end do
 end subroutine configure_parameters
 subroutine setup_heat(n,seconds,r)
  integer,intent(in)::n
  real(real64),intent(in)::seconds
  type(soil_energy08_request_t),intent(out)::r
  integer::i,status
  r=soil_energy08_request_t()
  allocate(r%material(n),r%dz(n),r%water0(n),r%water1(n),r%temperature0(n),r%conductance(n-1))
  allocate(r%water_face(n+1),r%gas_face(n+1),r%water_in(n),r%water_out(n),r%gas_in(n),r%gas_out(n))
  allocate(r%water_source_t(n),r%gas_source_t(n),r%water_source_available(n),r%gas_source_available(n))
  do i=1,n
   call initialize_linear_mixture_sensible_storage_parameters(.423d0,1.2d0,4.18d0,.0012d0,0d0,r%material(i),status)
   if(status/=0)stop 10
  enddo
  r%dz=1;r%water0=.2d0;r%water1=r%water0;r%temperature0=15
  r%conductance=.000075d0*seconds
  r%contact=.00015d0*seconds;r%contact_t=15;r%contact_available=.true.;r%heat_available=.true.
  r%water_face=0;r%gas_face=0;r%water_in=0;r%water_out=0;r%gas_in=0;r%gas_out=0
  r%water_source_t=0;r%gas_source_t=0;r%water_source_available=.false.;r%gas_source_available=.false.
 end subroutine
end program
