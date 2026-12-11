program water_ports67
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_reference_richards_legacy_binding
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_fixed_flux_top_boundary_provider
 use mod_water_energy_observation66
 use mod_reference_water_energy_observer66
 implicit none
 type(soil_water_parameter_set_t),target::params
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::sources
 type(fixed_flux_top_boundary_provider_t),target::top
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::w
 type(soil_water_solve_request_t)::q
 type(soil_water_solve_result_t)::r
 type(water_energy_packet66_t)::packet
 real(real64),allocatable,target::drain(:,:),irrigation(:),roots(:)
 real(real64),allocatable::coeff(:,:),capacity(:),conductivity(:),derivative(:),depth(:)
 real(real64)::top_flux,bottom_flux
 integer::i,n,status,u,poison
 character(64)::arg
 call get_command_argument(1,arg);read(arg,*)n
 call get_command_argument(2,arg);read(arg,*)top_flux
 call get_command_argument(3,arg);read(arg,*)bottom_flux
 call get_command_argument(4,arg);read(arg,*)poison
 if(n<1.or.n>2)error stop 'diagnostic shape'
 allocate(depth(n),coeff(24,n),capacity(n),conductivity(n),derivative(n),drain(1,n),irrigation(n),roots(n))
 depth=10;if(n==2)depth(2)=20
 call initialize_column_context(depth)
 params%active_nodes=n;params%parameter_set_id=6701_int64
 params%z=z;params%dz=dz;params%node_distance=disnod(1:n)
 coeff=0
 do i=1,n
  coeff(1,i)=.02d0;coeff(2,i)=.427494d0;coeff(3,i)=31.225016d0
  coeff(4,i)=.021659d0;coeff(5,i)=.98087d0;coeff(6,i)=1.734737d0
  coeff(7,i)=1-1/coeff(6,i);coeff(8,i)=coeff(4,i);coeff(10,i)=coeff(3,i)
  coeff(11,i)=.999d0;coeff(12,i)=.99d0*coeff(3,i);coeff(22,i)=-1e6;coeff(23,i)=1e-12
 enddo
 call initialize_b110_default_mvg_parameters(hp,coeff)
 call bind_b110_default_mvg_provider(hyd,hp,1e-4_real64)
 drain=0;irrigation=0;roots=0
 call bind_b110_source_sink_provider(sources,drain,irrigation,roots)
 q%parameters=>params;q%base_state%active_nodes=n
 allocate(q%base_state%pressure_head(n),q%base_state%water_content(n));q%base_state%pressure_head=-100
 call hyd%evaluate(q%base_state%pressure_head,q%base_state%water_content,conductivity,capacity,derivative)
 q%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX;q%boundary%top_flux=top_flux;q%boundary%bottom_mode=2;q%boundary%bottom_flux=bottom_flux
 q%base_state%groundwater_level=-200
 q%physical%macropore_active=.false.;q%numerical%max_iterations=64;q%numerical%max_backtracking=24
 q%numerical%conductivity_implicit_mode=0;q%numerical%conductivity_mean_method=1
 q%numerical%compartment_balance_tolerance=1e-10_real64;q%numerical%total_balance_tolerance=1e-10_real64
 q%numerical%head_abs_tolerance=1e-13_real64;q%numerical%head_rel_tolerance=1e-13_real64
 q%numerical%ponding_tolerance=1e-13_real64;q%numerical%min_step_duration=1e-12_real64
 q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources;q%evaluation%top_boundary=>top;q%step_duration=1e-4_real64
 if(poison==1)then
  if(n/=1)error stop 'poison fixture is single volume only'
  call solver%solve(q,w,r)
  if(r%status/=SW_SOLVE_CONVERGED)error stop 'workspace warmup refused'
  w%richards%head_gradient=ieee_value(0d0,ieee_quiet_nan)
 endif
 call base_snapshot('input-before-solve.bin')
 call solver%solve(q,w,r)
 call base_snapshot('input-after-solve.bin')
 if(r%status/=SW_SOLVE_CONVERGED)error stop 'actual diagnostic solve refused'
 call snapshot('before-observer.bin')
 call observe_reference_water_energy66(q,r,w,packet,status)
 call snapshot('after-observer.bin')
 open(newunit=u,file='actual-water67.txt',status='new')
 write(u,'(a)')'SCIENCE67_CURRENT_TWO_PORT_AND_INACTIVE_SCRATCH_V1'
 write(u,*)'STATUS',n,r%status,status,packet%ready,r%diagnostics%headcalc_calls,r%diagnostics%nonlinear_iterations
 write(u,'(a,es46.35e4)')'DT ',q%step_duration
 write(u,'(a,*(es46.35e4,1x))')'DZ ',params%dz
 write(u,'(a,*(es46.35e4,1x))')'H0 ',q%base_state%pressure_head
 write(u,'(a,*(es46.35e4,1x))')'H1 ',r%candidate_state%pressure_head
 write(u,'(a,*(es46.35e4,1x))')'W0 ',q%base_state%water_content
 write(u,'(a,*(es46.35e4,1x))')'W1 ',r%candidate_state%water_content
 write(u,'(a,2(es46.35e4,1x))')'BOUNDARY ',r%top_flux,r%bottom_flux
 write(u,'(a,*(es46.35e4,1x))')'KMEAN ',w%state_binding%kmean
 write(u,'(a,*(es46.35e4,1x))')'GRADIENT ',w%richards%head_gradient
 write(u,'(a,*(es46.35e4,1x))')'NATIVE_RATE ',w%richards%residual
 write(u,'(a,*(es46.35e4,1x))')'SOURCE ',w%richards%source
 write(u,'(a,*(es46.35e4,1x))')'SINK ',w%richards%sink
 close(u)
 print '(a)','CURRENT_REFERENCE_TWO_PORT_PRODUCED_INDEPENDENT_READ_PENDING'
contains
 subroutine base_snapshot(name)
  character(*),intent(in)::name
  integer::unit
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted')
  write(unit)q%base_state%pressure_head,q%base_state%water_content,q%base_state%ponding_depth,q%base_state%groundwater_level
  close(unit)
 end subroutine
 subroutine snapshot(name)
  character(*),intent(in)::name
  integer::unit
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted')
  write(unit)q%base_state%pressure_head,q%base_state%water_content,q%base_state%ponding_depth,q%base_state%groundwater_level
  write(unit)r%candidate_state%pressure_head,r%candidate_state%water_content,r%top_flux,r%bottom_flux,r%status
  write(unit)w%state_binding%h,w%state_binding%theta,w%state_binding%hm1,w%state_binding%thetm1,w%state_binding%kmean
  write(unit)w%richards%head_gradient,w%richards%residual,w%richards%source,w%richards%sink
  close(unit)
 end subroutine
end program
