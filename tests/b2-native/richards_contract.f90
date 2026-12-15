program richards_contract
 use iso_fortran_env,only:real64,int64
 use MOD_grid,only:numnod,z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_b2_trial_root_sink_provider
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
 type(soil_water_solve_request_t)::r
 type(soil_water_solve_result_t)::v
 type(root_water_uptake_parameters_t)::rp
 type(root_water_uptake_request_t)::rq
 real(real64)::cof(24,4),kk(4),cc(4),dd(4),step,endpoint(4),mass,delta
 real(real64),target::drain(1,4),irrigation(4)
 integer::status
 call configure_parameters(p,cof)
 call initialize_b110_default_mvg_parameters(hp,cof)
 step=.01d0
 call bind_b110_default_mvg_provider(hyd,hp,step)
 drain=0d0;irrigation=0d0
 call bind_b110_source_sink_provider(source,drain,irrigation,irrigation)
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
 call solver%solve(r,workspace,v)
 if(v%status/=SW_SOLVE_CONVERGED)error stop 'actual Richards did not converge'
 mass=sum((v%candidate_state%water_content-r%base_state%water_content)*p%dz)-step*(v%bottom_flux-v%top_flux-sum(workspace%richards%provider_root_sink))
 if(abs(mass)>1d-9)error stop 'independent water conservation'
 call root%evaluate(v%candidate_state%pressure_head,v%candidate_state%water_content,endpoint)
 delta=maxval(abs(endpoint-workspace%richards%provider_root_sink))
 if(delta<1d-9)error stop 'negative control did not expose frozen root scheduling'
 print *, 'ACTUAL_WATER_BALANCE_CM',mass
 print *, 'ENDPOINT_ROOT_MISMATCH_CM_DAY',delta
 print *, 'B2_RICHARDS_FROZEN_ROOT_NEGATIVE_CONTROL=PASS'
contains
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
end program
