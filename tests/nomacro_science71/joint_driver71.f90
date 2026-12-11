program joint_driver71
 use iso_fortran_env,only:real64,real128,int64
 use mod_phase_energy13
 use mod_surface_gas_energy63
 use mod_joint_water_energy66
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_surface_water_observation71
 use mod_open_water_phase33,only:open_water33_state_t
 implicit none
 integer::n,case,ios,selected_n,positives=0,late=0,cold=0,stale=0
 character(16)::grid_arg
 logical::grid_initialized=.false.
 call get_command_argument(1,grid_arg);read(grid_arg,*)selected_n
 write(*,'(a)')'SCIENCE71_ACTUAL_JOINT_SURFACE_WATER_ENERGY_V1'
 do
  read(*,*,iostat=ios)n,case
  if(ios<0)exit
  if(ios/=0.or..not.any(n==[2,4]))error stop 'input header'
  block
   type(surface_gas63_parameters_t)::p
   type(surface_gas63_initial_t)::initial
   type(joint66_context_t)::c,cc
   type(soil_water_parameter_set_t),target::geometry
   type(b110_default_mvg_parameters_t),target::hydraulic
   type(joint71_surface_parameters_t)::surface_parameters
   type(joint71_surface_forcing_t)::surface_forcing
   type(joint70_water_ports_t)::ports
   real(real64)::coeff24(24,n),head0(n)
   real(real64),allocatable::head1(:)
   type(joint66_state_t)::s,ss,candidate,cold_candidate
   type(surface_gas63_forcing_t)::f
   type(surface_gas63_interval_t)::interval
   type(surface_gas63_water_t)::water
   type(surface_water71_t)::ps
   type(joint66_numerics_t)::policy,badpolicy
   type(joint66_trial_t)::trial,badtrial,retry
   type(joint66_observation_t)::obs,badobs,readback,direct_observation
   type(open_water33_state_t)::surface
   real(real64)::dt,scaled(7),raw(8),depth(n),theta0(n),theta_native(n),face(n+1),src(n),sink(n),coeff(7),clock
   real(real128)::pool_residual,origins(3),exterior(3)
   real(real64),allocatable::t(:),mass(:),theta(:)
   integer(int64),allocatable::before(:),after(:),accepted(:),cold_words(:),retry_words(:),poison(:)
   integer(int64)::gen
   integer::j,k,status,u
   logical::ready
   character(64)::identity,soil_id
   read(*,*)dt,scaled,raw
   read(*,*)pool_residual
   read(*,*)depth,theta0,theta_native,face,src,sink,coeff
   if(n/=selected_n)cycle
   if(.not.grid_initialized)then
    call initialize_column_context(depth);grid_initialized=.true.
   endif
   geometry%active_nodes=n;geometry%parameter_set_id=int(7100+n,int64)
   geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(1:n)
   coeff24=0;head0=-100
   do j=1,n
    coeff24(1:7,j)=coeff;coeff24(8,j)=coeff(4);coeff24(10,j)=coeff(3)
    coeff24(11,j)=.999d0;coeff24(12,j)=.99d0*coeff(3);coeff24(22,j)=-1e6;coeff24(23,j)=1e-12
   enddo
   call initialize_b110_default_mvg_parameters(hydraulic,coeff24)
   surface_parameters%known=.true.;surface_parameters%owner='EXPLICIT_NATIVE_SURFACE71'
   surface_parameters%ponding_max_cm=.1d0;surface_parameters%runoff_resistance_day=.01d0;surface_parameters%runoff_exponent=1
   if(case==4)then
    surface_parameters%ponding_max_cm=.001d0;surface_parameters%runoff_resistance_day=.001d0
   endif
   surface_forcing%known=.true.;surface_forcing%owner='EXPLICIT_NATIVE_POTENTIAL_VAPOR71'
   if(case==3)surface_forcing%potential_pond_evaporation_cm_day=.1d0
   if(case==5)surface_forcing%potential_bare_evaporation_cm_day=.1d0
   ports%known=.true.;ports%owner='EXPLICIT_ZERO_DISTRIBUTED_PORTS71'
   ports%irrigation_cm_day=[(0d0,j=1,n)];ports%root_cm_day=[(0d0,j=1,n)]
   allocate(ports%drainage_cm_day(1,n));ports%drainage_cm_day=0
   identity=repeat('a',64);soil_id=repeat('b',64)
   p%known=.true.;p%owner='EXPLICIT_SYNTHETIC_66_70_THERMAL_MATERIAL'
   p%soil%known=.true.;p%soil%owner=p%owner
   p%surface_conductance=2;p%retention=0;p%seconds_per_time_unit=86400
   p%albedo=.2d0;p%emissivity=.95d0;p%sigma=5.670374419d-8;p%air_contact_W_m2_K=2
   allocate(p%interior_conductance(n-1));p%interior_conductance=1
   allocate(p%soil%material(n))
   do j=1,n
    associate(m=>p%soil%material(j))
     m%soil%known=.true.;m%soil%owner=p%owner
     m%soil%theta_r=coeff(1);m%soil%theta_s=coeff(2);m%soil%alpha=100d0*coeff(4)
     m%soil%n=coeff(6);m%soil%m=coeff(7);m%soil%psi0=0
     m%soil%rho=1000;m%soil%dz=depth(j)/100;m%soil%tm=273.15d0;m%soil%g=9.81d0
     m%soil%latent=333580;m%soil%water_cp=4180;m%soil%ice_cp=2100
     m%soil%background_capacity=2e6_real64*depth(j)/100;m%soil%tmin=-20;m%soil%tmax=20
     m%gas_density=1.2d0;m%gas_cp=1005;m%saturated_reference_known=.true.;m%saturated_reference=0
    end associate
   enddo
   p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100;p%surface%tmin=-20;p%surface%tmax=20
   initial%known=.true.;initial%owner=p%owner;initial%soil%known=.true.;initial%soil%owner=p%owner
   initial%soil%time=0;initial%soil%temperature=[(5d0,j=1,n)]
   initial%soil%theta=theta0;initial%soil%water=10*depth*theta0
   initial%surface%water%liquid=scaled(1)
   if(scaled(1)>0)then
    initial%surface%water%temperature=10;initial%surface%temperature_available=.true.
   endif
   call create_joint71(geometry,hydraulic,head0,raw(1),-200d0,p,initial,repeat('c',64),identity,soil_id,surface_parameters,c,status)
   if(status/=J66_OK)error stop 'create'
   call seed_joint66(c,s,status);if(status/=J66_OK)error stop 'seed'
   call export_joint66(c,s,before,status);if(status/=J66_OK)error stop 'before'
   ps%ready=.true.;ps%nodes=n;ps%dt_day=dt;ps%regime=1
   ps%pond0_cm=raw(1);ps%pond1_cm=raw(2);ps%qtop_cm_day=raw(3);ps%rain_cm_day=raw(5)
   ps%bare_evaporation_cm_day=raw(6);ps%pond_evaporation_cm_day=raw(7);ps%runoff_cm=raw(8)
   ps%pond0_kg_m2=scaled(1);ps%pond1_kg_m2=scaled(2);ps%rain_kg_m2=scaled(3);ps%infiltration_kg_m2=scaled(4)
   ps%bare_evaporation_kg_m2=scaled(5);ps%pond_evaporation_kg_m2=scaled(6);ps%runoff_kg_m2=scaled(7)
   ps%surface_mass_residual_kg_m2=pool_residual
   interval%ready=.true.;interval%context=identity;interval%generation=1;interval%t0=0;interval%t1=dt
   water%known=.true.;water%liquid_only_known=.true.;water%owner=p%owner
   water%interior_face=face(2:n);water%bottom_face=face(n+1);water%source_in=src;water%source_out=sink
   policy%heat%max_iterations=64;policy%heat%relaxation=.5d0;policy%heat%soil%max_iterations=64
   policy%water%max_iterations=64;policy%water%max_backtracking=24
   policy%water%conductivity_implicit_mode=0;policy%water%conductivity_mean_method=1
   policy%water%compartment_balance_tolerance=1d-10;policy%water%total_balance_tolerance=1d-10
   policy%water%head_abs_tolerance=1d-13;policy%water%head_rel_tolerance=1d-13
   policy%water%ponding_tolerance=1d-13;policy%water%min_step_duration=1d-12
   f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.;f%rain=scaled(3)
   f%air_temperature=10;f%longwave_down=p%sigma*(10d0+273.15d0)**4*(dt*86400d0)
   f%rain_temperature=10;f%rain_temperature_known=.true.;f%bottom_temperature=5;f%bottom_temperature_known=.true.
   f%bottom_conduction_known=.true.;f%soil_heat=[(0d0,j=1,n)];f%soil_heat_known=[(.true.,j=1,n)]
   f%soil_source_temperature=[(5d0,j=1,n)];f%soil_source_known=[(.true.,j=1,n)]
   f%gas_source_temperature=[(5d0,j=1,n)];f%gas_source_known=[(.true.,j=1,n)]
   badpolicy=policy;badpolicy%heat%max_iterations=1
   call trial_joint71(c,s,dt,f,badpolicy,0d0,ports,surface_forcing,badtrial)
   call inspect_trial_joint66(badtrial,badobs,candidate)
   if(badobs%available.or.badobs%status/=J66_HEAT.or.badobs%water_status/=SW_SOLVE_CONVERGED.or.badobs%heat%soil_calls<1)then
    write(*,*)'LATE_DIAGNOSTIC',n,case,badobs%status,badobs%heat%soil_calls,badobs%heat%interface_error
    error stop 'late heat refusal absent'
   endif
   call commit_joint66(c,s,badtrial,status);if(status==J66_OK)error stop 'bad commit'
   call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(before/=after))error stop 'late mutation'
   call trial_joint71(c,s,dt,f,policy,0d0,ports,surface_forcing,trial)
   call inspect_trial_joint66(trial,obs,candidate)
   if(obs%status/=J66_OK.or..not.obs%available)then
    write(*,*)'THERMAL_REFUSAL',n,case,obs%status,obs%heat%iterations,obs%heat%soil_calls,obs%heat%interface_error,obs%heat%energy_residual
    write(*,*)'PORT_REFUSAL',obs%heat%surface_port%status,obs%heat%surface_port%energy_residual
    error stop 'thermal positive'
   endif
   call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(before/=after))error stop 'trial mutation'
   call commit_joint66(c,s,trial,status);if(status/=J66_OK)error stop 'commit'
   call export_joint66(c,s,accepted,status);if(status/=J66_OK)error stop 'accepted export'
   do j=1,5
    poison=accepted
    select case(j)
    case(1);poison(1)=int(z'53354A5745303636',int64)
    case(2);poison(2)=2
    case(3);poison(15+2*n)=transfer(1d0,0_int64)
    case(4);poison(53+2*n)=transfer(123d0,0_int64)
    case(5);poison(55+2*n)=transfer(-1d0,0_int64)
    end select
    call import_joint66(c,poison,s,status);if(status==J66_OK)error stop 'native poison accepted'
    call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(accepted/=after))error stop 'native poison mutation'
   enddo
   call commit_joint66(c,s,trial,status);if(status==J66_OK)error stop 'stale commit'
   call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(accepted/=after))error stop 'stale mutation'
   call create_joint71(geometry,hydraulic,head0,raw(1),-200d0,p,initial,repeat('c',64),identity,soil_id,surface_parameters,cc,status);if(status/=J66_OK)error stop 'cold context'
   call import_joint66(cc,before,ss,status);if(status/=J66_OK)error stop 'cold import'
   call trial_joint71(cc,ss,dt,f,policy,0d0,ports,surface_forcing,retry)
   call inspect_trial_joint66(retry,readback,cold_candidate)
   if(.not.readback%available.or.readback%status/=J66_OK)error stop 'cold trial'
   call commit_joint66(cc,ss,retry,status);if(status/=J66_OK)error stop 'cold commit'
   call export_joint66(cc,ss,cold_words,status)
   if(status/=J66_OK.or.any(accepted/=cold_words))error stop 'cold mismatch'
   call import_joint66(c,before,s,status);if(status/=J66_OK)error stop 'retry import'
   call trial_joint71(c,s,dt,f,policy,0d0,ports,surface_forcing,retry)
   call inspect_trial_joint66(retry,direct_observation,candidate)
   call commit_joint66(c,s,retry,status);if(status/=J66_OK)error stop 'direct retry commit'
   call export_joint66(c,s,retry_words,status)
   if(status/=J66_OK.or.any(accepted/=retry_words))error stop 'retry mismatch'
   call inspect_joint66(c,s,ready,gen,clock,head1,theta,t,origins,exterior)
   call inspect_joint71_surface(c,s,surface,status);if(status/=J66_OK)error stop 'surface inspect'
   mass=obs%heat%soil_request%m1(1,:)
   theta_native=theta;ps=obs%surface
   scaled=[ps%pond0_kg_m2,ps%pond1_kg_m2,ps%rain_kg_m2,ps%infiltration_kg_m2, &
    ps%bare_evaporation_kg_m2,ps%pond_evaporation_kg_m2,ps%runoff_kg_m2]
   face=obs%water%face_kg_m2
   if(.not.ready.or.gen/=1.or.clock/=dt)error stop 'accepted inspect'
   if(any(abs(real(10*depth,real128)*real(theta_native,real128)-real(mass,real128))>real(PE_MASS_LIMIT,real128)))error stop 'native endpoint'
   write(*,'(a,2(1x,i0))')'CASE',n,case
   write(*,'(a,4(1x,i0))')'ACTUAL_WATER_CALLS',obs%water_calls,badobs%water_calls,readback%water_calls,direct_observation%water_calls
   call bits('HEAD0',head0);call bits('HEAD1',head1)
   call bits('DT',[dt]);call bits('MATERIAL',[coeff(2),1.2d0,1005d0,4180d0])
   call bits('DZ',depth);call bits('THETA0',theta0);call bits('THETA_NATIVE',theta_native)
   call bits('WATER',scaled);call bits('NATIVE_FACE',face)
   call bits('TEMPERATURE',t);call bits('MASS',mass);call bits('THETA',theta)
   call bits('SURFACE',[surface%water%liquid,surface%water%ice,surface%water%temperature,obs%heat%surface_temperature_used])
   call bits('CONTACT',[real(obs%heat%contact,real64)])
   call bits('ATMOSPHERE',[f%shortwave,f%longwave_down,dt*86400d0,p%albedo,p%emissivity,p%sigma, &
    p%air_contact_W_m2_K*dt*86400d0,f%air_temperature])
   call bits('SOIL_CONDUCTION',obs%heat%soil_request%conduction)
   call bits('SOIL_M0',reshape(obs%heat%soil_request%m0,[3*n]));call bits('SOIL_M1',reshape(obs%heat%soil_request%m1,[3*n]))
   call bits('GAS_SOURCE',obs%heat%active_soil%source_in(2,:));call bits('GAS_SINK',obs%heat%active_soil%source_out(2,:))
   write(*,'(a,7(1x,es46.35e4))')'LEDGER',exterior,obs%heat%energy_residual,obs%heat%mass_residual,obs%heat%gas_residual,obs%heat%interface_error
   write(*,'(a,6(1x,i0))')'COST',obs%heat%iterations,obs%heat%soil_calls,obs%heat%phase_calls,obs%heat%surface_scalar_evaluations, &
    badobs%heat%soil_calls,badobs%status
   write(*,'(a,1x,i0)')'NATIVE_WORDS',size(accepted)
   write(*,'(a)',advance='no')'BEFORE'
   do j=1,size(before)
    write(*,'(1x,z16.16)',advance='no')before(j)
   enddo
   write(*,*)
   write(*,'(a)',advance='no')'ACCEPTED'
   do j=1,size(accepted)
    write(*,'(1x,z16.16)',advance='no')accepted(j)
   enddo
   write(*,*)
   positives=positives+1;late=late+1;cold=cold+1;stale=stale+1
  end block
 enddo
 if(positives/=6.or.late/=6.or.cold/=6.or.stale/=6)error stop 'coverage'
 write(*,'(a,4(1x,i0))')'COMPLETE',positives,late,cold,stale
contains
 subroutine bits(label,v)
  character(*),intent(in)::label
  real(real64),intent(in)::v(:)
  integer::j
  write(*,'(a)',advance='no')trim(label)
  do j=1,size(v)
   write(*,'(1x,z16.16)',advance='no')transfer(v(j),0_int64)
  enddo
  write(*,*)
 end subroutine
end program
