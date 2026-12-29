program trajectory_driver71
 use iso_fortran_env,only:real64,real128,int64
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_surface_gas_energy63
 use mod_joint_water_energy66
 use mod_surface_water_observation71
 use mod_open_water_phase33,only:open_water33_state_t
 implicit none
 integer,parameter::LAST=8,CUT=2
 type(soil_water_parameter_set_t),target::geometry
 type(b110_default_mvg_parameters_t),target::hydraulic
 type(b110_default_mvg_provider_t)::provider
 type(surface_gas63_parameters_t)::p
 type(surface_gas63_initial_t)::initial
 type(joint71_surface_parameters_t)::surface_parameters
 type(joint71_surface_forcing_t)::surface_forcing
 type(joint70_water_ports_t)::ports
 type(surface_gas63_forcing_t)::f
 type(joint66_context_t)::c
 type(joint66_state_t)::s,candidate,other
 type(joint66_trial_t)::trial,badtrial,retry
 type(joint66_observation_t)::o,bad,again
 type(joint66_numerics_t)::policy,badpolicy
 type(open_water33_state_t)::surface0,surface1
 real(real64),allocatable::depth(:),head(:),theta0(:),k0(:),cap(:),dk(:),coeff(:,:),t0(:),theta1(:),t1(:),head1(:)
 integer(int64),allocatable::before(:),accepted(:),checked(:),cold_words(:)
 real(real128)::origin(3),exterior0(3),exterior1(3)
 real(real64),parameter::DT=1d-4
 real(real64)::clock,bottom,heat,raw_rain
 integer(int64)::gen,length
 integer::n,j,i,status,u,start,ios,water_refusals,heat_refusals,stale_refusals,calls
 logical::ready
 character(16)::mode,grid_arg
 character(64)::identity,thermal_id,soil_id
 character(1024)::checkpoint
 call get_command_argument(1,mode);call get_command_argument(2,grid_arg);read(grid_arg,*)n
 call get_command_argument(3,identity);call get_command_argument(4,thermal_id);call get_command_argument(5,soil_id)
 call get_command_argument(6,checkpoint)
 if(.not.any(n==[2,4]).or.(trim(mode)/='hot'.and.trim(mode)/='cold'))error stop 'selection'
 allocate(depth(n),head(n),theta0(n),k0(n),cap(n),dk(n),coeff(24,n))
 depth=10;depth(2:n:2)=20;head=-100;coeff=0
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
 call bind_b110_default_mvg_provider(provider,hydraulic,DT)
 call provider%evaluate(head,theta0,k0,cap,dk)
 p%known=.true.;p%owner='EXPLICIT_QUALIFIED_SYNTHETIC_66_70_MATERIAL'
 p%soil%known=.true.;p%soil%owner=p%owner
 p%surface_conductance=2;p%retention=0;p%seconds_per_time_unit=86400
 p%albedo=.2d0;p%emissivity=.95d0;p%sigma=5.670374419d-8;p%air_contact_W_m2_K=2
 allocate(p%interior_conductance(n-1));p%interior_conductance=1
 allocate(p%soil%material(n))
 do j=1,n
  associate(m=>p%soil%material(j))
   m%soil%known=.true.;m%soil%owner=p%owner
   m%soil%theta_r=coeff(1,j);m%soil%theta_s=coeff(2,j);m%soil%alpha=100d0*coeff(4,j)
   m%soil%n=coeff(6,j);m%soil%m=coeff(7,j);m%soil%psi0=0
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
 initial%surface%water%liquid=2;initial%surface%water%temperature=10;initial%surface%temperature_available=.true.
 surface_parameters%known=.true.;surface_parameters%owner='IMMUTABLE_SURFACE_TRAJECTORY71'
 surface_parameters%ponding_max_cm=.001d0;surface_parameters%runoff_resistance_day=.001d0;surface_parameters%runoff_exponent=1
 call create_joint71(geometry,hydraulic,head,.2d0,-200d0,p,initial,identity,thermal_id,soil_id,surface_parameters,c,status)
 if(status/=J66_OK)error stop 'create'
 call seed_joint66(c,s,status);if(status/=J66_OK)error stop 'seed'
 policy%water%max_iterations=64;policy%water%max_backtracking=24
 policy%water%conductivity_implicit_mode=0;policy%water%conductivity_mean_method=1
 policy%water%compartment_balance_tolerance=1d-10;policy%water%total_balance_tolerance=1d-10
 policy%water%head_abs_tolerance=1d-13;policy%water%head_rel_tolerance=1d-13
 policy%water%ponding_tolerance=1d-13;policy%water%min_step_duration=1d-12
 policy%heat%max_iterations=64;policy%heat%relaxation=.5d0;policy%heat%soil%max_iterations=64
 start=1
 if(trim(mode)=='cold')then
  allocate(cold_words(joint66_words(c)))
  inquire(file=trim(checkpoint),size=length,iostat=ios)
  if(ios/=0.or.length/=8_int64*size(cold_words))error stop 'checkpoint length'
  open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old',action='read')
  read(u,iostat=ios)cold_words;close(u);if(ios/=0)error stop 'checkpoint read'
  call import_joint66(c,cold_words,s,status);if(status/=J66_OK)error stop 'checkpoint import'
  start=CUT+1
 endif
 water_refusals=0;heat_refusals=0;stale_refusals=0;calls=0
 write(*,'(a)')'SCIENCE71_ACTUAL_JOINT_SURFACE_TRAJECTORY_V1'
 write(*,'(a,1x,a,2(1x,i0))')'SELECTION',trim(mode),n,start
 call bits('HYDRAULIC',coeff(1:7,1));call bits('DZ',depth);call bits('DISTANCE',geometry%node_distance)
 do i=start,LAST
  call inspect_joint66(c,s,ready,gen,clock,head,theta0,t0,origin,exterior0)
  if(.not.ready.or.gen/=i-1)error stop 'before generation'
  call inspect_joint71_surface(c,s,surface0,status);if(status/=J66_OK)error stop 'before surface'
  call export_joint66(c,s,before,status);if(status/=J66_OK)error stop 'before export'
  f=surface_gas63_forcing_t();f%known=.true.;f%owner='DECLARED_TRAJECTORY_EXTERNAL_PORTS71';f%atmosphere_known=.true.
  f%air_temperature=10;f%longwave_down=p%sigma*(10d0+273.15d0)**4*(DT*86400d0)
  f%rain_temperature=10;f%rain_temperature_known=.true.;f%bottom_temperature=8;f%bottom_temperature_known=.true.
  f%bottom_conduction_known=.true.;f%soil_heat=[(0d0,j=1,n)];f%soil_heat_known=[(.true.,j=1,n)]
  f%soil_source_temperature=[(8d0,j=1,n)];f%soil_source_known=[(.true.,j=1,n)]
  f%gas_source_temperature=[(5d0,j=1,n)];f%gas_source_known=[(.true.,j=1,n)]
  ports=joint70_water_ports_t();ports%known=.true.;ports%owner='PRESCRIBED_DISTRIBUTED_TRAJECTORY71'
  ports%irrigation_cm_day=[(0d0,j=1,n)];ports%root_cm_day=[(0d0,j=1,n)]
  allocate(ports%drainage_cm_day(1,n));ports%drainage_cm_day=0
  surface_forcing=joint71_surface_forcing_t();surface_forcing%known=.true.;surface_forcing%owner='NATIVE_POTENTIAL_VAPOR71'
  raw_rain=0;bottom=0;heat=0
  if(i==1)raw_rain=100
  if(i==2)surface_forcing%potential_pond_evaporation_cm_day=.1d0
  if(i==4)then
   bottom=-25;heat=100;ports%irrigation_cm_day(2)=1d-3;ports%drainage_cm_day(1,1)=2d-4;ports%root_cm_day(2)=3d-4
  endif
  if(i==5)then
   bottom=25;heat=-100
  endif
  if(i==LAST)surface_forcing%potential_bare_evaporation_cm_day=.1d0
  f%rain=10*DT*raw_rain;f%bottom_conduction=heat
  if(i==1)then
   badpolicy=policy;badpolicy%water%max_iterations=1
   call trial_joint71(c,s,DT,f,badpolicy,bottom,ports,surface_forcing,badtrial)
   call inspect_trial_joint66(badtrial,bad,candidate);calls=calls+bad%water_calls
   if(bad%available.or.bad%status/=J66_WATER.or.bad%water_calls<1)error stop 'actual water refusal absent'
   call commit_joint66(c,s,badtrial,status);if(status==J66_OK)error stop 'water refusal commit'
   call export_joint66(c,s,checked,status);if(status/=J66_OK.or.any(before/=checked))error stop 'water refusal mutation'
   water_refusals=water_refusals+1
  endif
  if(i==CUT+1)then
   badpolicy=policy;badpolicy%heat%max_iterations=1
   call trial_joint71(c,s,DT,f,badpolicy,bottom,ports,surface_forcing,badtrial)
   call inspect_trial_joint66(badtrial,bad,candidate);calls=calls+bad%water_calls
   if(bad%available.or.bad%status/=J66_HEAT.or.bad%water_status/=SW_SOLVE_CONVERGED.or.bad%heat%soil_calls<1)error stop 'actual late heat refusal absent'
   call commit_joint66(c,s,badtrial,status);if(status==J66_OK)error stop 'late refusal commit'
   call export_joint66(c,s,checked,status);if(status/=J66_OK.or.any(before/=checked))error stop 'late refusal mutation'
   heat_refusals=heat_refusals+1
  endif
  call trial_joint71(c,s,DT,f,policy,bottom,ports,surface_forcing,trial)
  call inspect_trial_joint66(trial,o,candidate);calls=calls+o%water_calls
  if(o%status/=J66_OK.or..not.o%available)then
   write(*,*)'TRAJECTORY_REFUSAL',n,i,o%status,o%water_status,o%packet_status,o%heat%status,o%heat%iterations, &
    o%heat%interface_error,o%interval_residual,o%origin_residual
   error stop 'trajectory positive'
  endif
  call export_joint66(c,s,checked,status);if(status/=J66_OK.or.any(before/=checked))error stop 'trial mutation'
  if(i==CUT+1)then
   call trial_joint71(c,s,DT,f,policy,bottom,ports,surface_forcing,retry)
   call inspect_trial_joint66(retry,again,other);calls=calls+again%water_calls
   if(.not.again%available.or.again%status/=J66_OK)error stop 'retry refused'
   call export_joint66(c,candidate,accepted,status);if(status/=J66_OK)error stop 'trial candidate export'
   call export_joint66(c,other,checked,status);if(status/=J66_OK.or.any(accepted/=checked))error stop 'direct retry mismatch'
  endif
  call commit_joint66(c,s,trial,status);if(status/=J66_OK)error stop 'commit'
  call export_joint66(c,s,accepted,status);if(status/=J66_OK)error stop 'accepted export'
  if(i==CUT+1)then
   call commit_joint66(c,s,trial,status);if(status==J66_OK)error stop 'stale commit'
   call export_joint66(c,s,checked,status);if(status/=J66_OK.or.any(accepted/=checked))error stop 'stale mutation'
   stale_refusals=stale_refusals+1
  endif
  call inspect_joint66(c,s,ready,gen,clock,head1,theta1,t1,origin,exterior1)
  if(.not.ready.or.gen/=i)error stop 'after generation'
  call inspect_joint71_surface(c,s,surface1,status);if(status/=J66_OK)error stop 'after surface'
  if(i==CUT)then
   open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='replace',action='write')
   write(u)accepted;close(u)
  endif
  write(*,'(a,1x,i0)')'STEP',i
  call bits('INTERVAL',[o%water%dt_day,clock])
  call bits('HEAD0',head);call bits('HEAD1',head1);call bits('THETA0',theta0);call bits('THETA1',theta1)
  call bits('TEMPERATURE0',t0);call bits('TEMPERATURE1',t1)
  call bits('SURFACE0',[surface0%water%liquid,surface0%water%ice,surface0%water%temperature])
  call bits('SURFACE1',[surface1%water%liquid,surface1%water%ice,surface1%water%temperature,o%heat%surface_temperature_used])
  associate(ps=>o%surface)
   call bits('NATIVE_SURFACE',[ps%pond0_cm,ps%pond1_cm,ps%qtop_cm_day,bottom,ps%rain_cm_day, &
    ps%bare_evaporation_cm_day,ps%pond_evaporation_cm_day,ps%runoff_cm])
   call bits('SURFACE_MASS',[ps%pond0_kg_m2,ps%pond1_kg_m2,ps%rain_kg_m2,ps%infiltration_kg_m2, &
    ps%bare_evaporation_kg_m2,ps%pond_evaporation_kg_m2,ps%runoff_kg_m2])
  end associate
  call bits('FACE',o%water%face_kg_m2);call bits('KMEAN',o%water%actual_kmean_cm_day)
  call bits('GRADIENT',o%water%actual_head_gradient)
  call bits('SOURCE',o%water%source_kg_m2);call bits('SINK',o%water%sink_kg_m2);call bits('ROOT',o%water%root_sink_kg_m2)
  call bits('BOUNDARY_HEAT',[real(o%heat%contact,real64),f%bottom_conduction,f%bottom_temperature])
  call bits('ATMOSPHERE',[f%shortwave,f%longwave_down,o%water%dt_day*86400d0,p%albedo,p%emissivity,p%sigma, &
   p%air_contact_W_m2_K*o%water%dt_day*86400d0,f%air_temperature])
  call bits('CONDUCTION',o%heat%soil_request%conduction)
  call bits('SOIL_M0',reshape(o%heat%soil_request%m0,[3*n]));call bits('SOIL_M1',reshape(o%heat%soil_request%m1,[3*n]))
  call bits('GAS_SOURCE',o%heat%active_soil%source_in(2,:));call bits('GAS_SINK',o%heat%active_soil%source_out(2,:))
  write(*,'(a,12(1x,es46.35e4))')'LEDGER',o%interval_residual,o%origin_residual,o%exterior_increment,exterior1-exterior0
  write(*,'(a,5(1x,i0))')'COST',o%water_calls,o%heat%iterations,o%heat%soil_calls,o%heat%phase_calls,o%heat%surface_scalar_evaluations
  call native('BEFORE',before);call native('ACCEPTED',accepted)
 enddo
 if(heat_refusals/=1.or.stale_refusals/=1)error stop 'transaction coverage'
 if(trim(mode)=='hot'.and.water_refusals/=1)error stop 'water refusal coverage'
 if(trim(mode)=='cold'.and.water_refusals/=0)error stop 'cold water count'
 write(*,'(a,5(1x,i0))')'COMPLETE',LAST-start+1,water_refusals,heat_refusals,stale_refusals,calls
contains
 subroutine bits(label,v)
  character(*),intent(in)::label
  real(real64),intent(in)::v(:)
  integer::q
  write(*,'(a)',advance='no')trim(label)
  do q=1,size(v)
   write(*,'(1x,z16.16)',advance='no')transfer(v(q),0_int64)
  enddo
  write(*,*)
 end subroutine
 subroutine native(label,v)
  character(*),intent(in)::label
  integer(int64),intent(in)::v(:)
  integer::q
  write(*,'(a)',advance='no')trim(label)
  do q=1,size(v)
   write(*,'(1x,z16.16)',advance='no')v(q)
  enddo
  write(*,*)
 end subroutine
end program
