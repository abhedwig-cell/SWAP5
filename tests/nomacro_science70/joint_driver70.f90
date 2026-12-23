program joint_driver70
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_surface_gas_energy63
 use mod_joint_water_energy66
 use mod_phase_energy13
 implicit none
 type(soil_water_parameter_set_t)::geometry
 type(b110_default_mvg_parameters_t),target::hydraulic
 type(b110_default_mvg_provider_t)::provider
 type(surface_gas63_parameters_t)::p
 type(surface_gas63_initial_t)::initial
 type(surface_gas63_forcing_t)::f,badforcing
 type(joint70_water_ports_t)::ports,badports
 type(joint66_context_t),target::c
 type(joint66_state_t)::s,candidate
 type(joint66_trial_t)::trial,badtrial
 type(joint66_numerics_t)::policy,badpolicy
 type(joint66_observation_t)::obs,badobs
 real(real64),allocatable::coeff(:,:),theta(:),k(:),cap(:),dk(:),head(:),temperature(:)
 real(real64),allocatable::depth(:),initial_t(:),background(:)
 real(real64)::clock,seed_clock,water_cp,gas_rho,gas_cp,rain_scale,bottom_flux,bottom_heat
 character(64)::boundary_arg
 character(16)::profile
 real(real128)::origin(3),exterior(3),changed_origin(3),changed_exterior(3)
 integer(int64),allocatable::before(:),after(:),reference(:),damaged(:)
 integer(int64)::generation,seed_words(29),properties(4)
 real(real64),parameter::dt=1e-4_real64,rain(6)=[.1d0,.08d0,.12d0,.1d0,.09d0,.11d0]
 integer::i,j,u,status,code,start,nodes,seed_nodes,o,e,child_first
 logical::ready
 character(16)::mode,stem,grid_arg
 character(40)::native_stem
 character(64)::identity,thermal_id,soil_id
 character(128)::seed_header
 character(1024)::checkpoint,seed_file
 call get_command_argument(1,mode);call get_command_argument(2,identity)
 call get_command_argument(3,thermal_id);call get_command_argument(4,soil_id);call get_command_argument(5,checkpoint)
 call get_command_argument(6,grid_arg);read(grid_arg,*)nodes
 call get_command_argument(7,seed_file)
 call get_command_argument(8,boundary_arg);read(boundary_arg,*)bottom_flux
 call get_command_argument(9,boundary_arg);read(boundary_arg,*)bottom_heat
 call get_command_argument(10,profile);if(trim(profile)/='zero'.and.trim(profile)/='cycle')error stop 'unknown distributed profile'
 if(.not.any(nodes==[1,2,4,34]))error stop 'undeclared driver grid'
 allocate(coeff(24,nodes),theta(nodes),k(nodes),cap(nodes),dk(nodes),head(nodes),depth(nodes),initial_t(nodes),background(nodes))
 coeff=0;seed_clock=.125d0;water_cp=4180;gas_rho=1.2d0;gas_cp=1005;rain_scale=1
 if(nodes==34)then
  open(newunit=u,file=trim(seed_file),status='old',action='read')
  read(u,'(a)')seed_header;if(trim(seed_header)/='SCIENCE66_ORIGINAL_WARM_NATIVE_BITS_V1')error stop 'foreign seed frame'
  read(u,*)seed_nodes;if(seed_nodes/=nodes)error stop 'foreign seed grid'
  read(u,'(4(Z16,1X))')properties
  seed_clock=transfer(properties(1),seed_clock);water_cp=transfer(properties(2),water_cp)
  gas_rho=transfer(properties(3),gas_rho);gas_cp=transfer(properties(4),gas_cp)
  do j=1,nodes
   read(u,'(29(Z16,1X))')seed_words
   head(j)=transfer(seed_words(1),head(j));theta(j)=transfer(seed_words(2),theta(j))
   initial_t(j)=transfer(seed_words(3),initial_t(j));depth(j)=transfer(seed_words(4),depth(j))
   background(j)=transfer(seed_words(5),background(j));coeff(:,j)=transfer(seed_words(6:29),coeff(:,j))
  enddo
  close(u);rain_scale=.01d0
 else
  depth=10
  if(nodes==2)depth=[10d0,20d0]
  if(nodes==4)depth=[10d0,20d0,10d0,20d0]
  head=-100;initial_t=5;background=2e6_real64*depth/100
  do j=1,nodes
   coeff(1,j)=.02d0;coeff(2,j)=.427494d0;coeff(3,j)=31.225016d0
   coeff(4,j)=.021659d0;coeff(5,j)=.98087d0;coeff(6,j)=1.734737d0
   coeff(7,j)=1-1/coeff(6,j);coeff(8,j)=coeff(4,j);coeff(10,j)=coeff(3,j)
   coeff(11,j)=.999d0;coeff(12,j)=.99d0*coeff(3,j);coeff(22,j)=-1e6;coeff(23,j)=1e-12
  enddo
 endif
 call initialize_column_context(depth)
 geometry%active_nodes=nodes;geometry%parameter_set_id=int(6600+nodes,int64)
 geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(1:nodes)
 call initialize_b110_default_mvg_parameters(hydraulic,coeff)
 call bind_b110_default_mvg_provider(provider,hydraulic,dt)
 if(nodes/=34)call provider%evaluate(head,theta,k,cap,dk)
 p%known=.true.;p%owner='SYNTHETIC_ACTUAL_REFERENCE_WARM_JOINT66'
 if(nodes==34)p%owner='ORIGINAL_WARM_STATE_VERIFICATION66_CHANGED_BOTTOM2'
 p%soil%known=.true.;p%soil%owner=p%owner
 p%surface_conductance=2;p%retention=0;p%seconds_per_time_unit=86400
 p%albedo=.2d0;p%emissivity=.95d0;p%sigma=5.670374419e-8_real64;p%air_contact_W_m2_K=1
 allocate(p%interior_conductance(nodes-1));p%interior_conductance=1
 allocate(p%soil%material(nodes))
 do j=1,nodes
  associate(m=>p%soil%material(j))
   m%soil%known=.true.;m%soil%owner=p%owner;m%soil%theta_r=coeff(1,j);m%soil%theta_s=coeff(2,j)
   m%soil%alpha=100*coeff(4,j);m%soil%n=coeff(6,j);m%soil%m=coeff(7,j);m%soil%psi0=0
   m%soil%rho=1000;m%soil%dz=dz(j)/100;m%soil%tm=273.15d0;m%soil%g=9.81d0
   m%soil%latent=333580;m%soil%water_cp=water_cp;m%soil%ice_cp=2100
   m%soil%background_capacity=background(j);m%soil%tmin=-20;m%soil%tmax=20
   m%gas_density=gas_rho;m%gas_cp=gas_cp;m%saturated_reference_known=.true.;m%saturated_reference=0
  end associate
 enddo
 p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100;p%surface%tmin=-20;p%surface%tmax=20
 initial%known=.true.;initial%owner=p%owner;initial%soil%known=.true.;initial%soil%owner=p%owner
 initial%soil%time=seed_clock;initial%soil%temperature=initial_t;initial%soil%theta=theta;initial%soil%water=10*dz*theta
 initial%surface%temperature_available=.false.;initial%surface%water%temperature=0
 call create_joint66(geometry,hydraulic,head,0d0,-200d0,p,initial,identity,thermal_id,soil_id,c,status)
 if(status/=J66_OK)then
  write(*,*)'JOINT66_CONSTRUCTOR_REFUSED',nodes,status;error stop 'joint context refused'
 endif
 call seed_joint66(c,s,status);if(status/=0)error stop 'joint seed refused'
 o=17+2*nodes;e=23+2*nodes;child_first=29+2*nodes
 policy%water%max_iterations=64;policy%water%max_backtracking=24
 policy%water%conductivity_implicit_mode=0;policy%water%conductivity_mean_method=1
 policy%water%compartment_balance_tolerance=1e-10_real64;policy%water%total_balance_tolerance=1e-10_real64
 if(nodes==34)then
  policy%water%compartment_balance_tolerance=1e-11_real64;policy%water%total_balance_tolerance=1e-11_real64
 endif
 policy%water%head_abs_tolerance=1e-13_real64;policy%water%head_rel_tolerance=1e-13_real64
 policy%water%ponding_tolerance=1e-13_real64;policy%water%min_step_duration=1e-12_real64
 policy%heat%max_iterations=64;policy%heat%relaxation=.5d0
 if(nodes==34)then
  policy%heat%max_iterations=256;policy%heat%relaxation=.05d0
  policy%surface_guess_available=.true.
 endif
 policy%heat%soil%max_iterations=64;policy%heat%soil%relaxation=1
 f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.;f%shortwave=10
 f%longwave_down=p%sigma*(10d0+273.15d0)**4;f%air_temperature=10
 f%rain_temperature=10;f%rain_temperature_known=.true.;f%bottom_temperature=5;f%bottom_temperature_known=.true.
 f%bottom_conduction=bottom_heat;f%bottom_conduction_known=.true.
 allocate(f%soil_heat(nodes),f%soil_heat_known(nodes),f%soil_source_temperature(nodes),f%soil_source_known(nodes), &
  f%gas_source_temperature(nodes),f%gas_source_known(nodes))
 f%soil_heat=0;f%soil_heat_known=.true.
 ports%known=.true.;ports%owner='DECLARED_WARM_IRRIGATION_DRAINAGE_ROOT_AND_BARE_EVAP70'
 allocate(ports%irrigation_cm_day(nodes),ports%drainage_cm_day(2,nodes),ports%root_cm_day(nodes))
 ports%irrigation_cm_day=0;ports%drainage_cm_day=0;ports%root_cm_day=0
 policy%heat%max_bare_iterations=128
 f%soil_source_temperature=10;f%soil_source_known=.true.
 f%gas_source_temperature=10;f%gas_source_known=.true.
 start=1
 if(trim(mode)=='cold')then
  allocate(before(joint66_words(c)));open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old')
  read(u)before;close(u);call import_joint66(c,before,s,status);if(status/=0)error stop 'full own cold import refused'
  start=4
 elseif(trim(mode)/='hot')then
  error stop 'unknown joint process mode'
 endif
 open(newunit=u,file='joint66.txt',status='new')
 write(u,'(a)')'JOINT70_ACTUAL_REFERENCE_DISTRIBUTED_PORTS_COMPLETE_WARM_EXTERIOR_V1'
 write(u,'(a)')identity;write(u,'(a)')thermal_id;write(u,'(a)')soil_id
 write(u,*)'GRID',nodes
 write(u,*)'PROFILE',trim(profile)
 write(u,'(a,7(es46.35e4,1x))')'SURFACE ',p%surface_conductance,p%retention,p%albedo,p%emissivity,p%sigma,p%air_contact_W_m2_K,p%seconds_per_time_unit
 do j=1,nodes
  write(u,'(a,i0,8(es46.35e4,1x))')'MATERIAL ',j,dz(j),p%soil%material(j)%soil%background_capacity, &
   p%soil%material(j)%soil%theta_r,p%soil%material(j)%soil%theta_s,1000d0,water_cp,gas_rho,gas_cp
  write(u,'(a,i0,7(es46.35e4,1x))')'HYDRAULIC ',j,coeff(1,j),coeff(2,j),coeff(3,j),coeff(4,j),coeff(5,j),coeff(6,j),coeff(7,j)
 enddo
 do i=start,6
  write(stem,'(a,i0)')'step-',i;f%rain=rain(i)*rain_scale
  f%evaporation=0;f%soil_heat=0
  ports%irrigation_cm_day=0;ports%drainage_cm_day=0;ports%root_cm_day=0
  if(trim(profile)=='cycle')then
   ! Isolated mechanisms first, then coupled wet/bare intervals; prescribed verification rates.
   bottom_flux=-25;if(i==2.or.i==6)bottom_flux=25
   bottom_heat=100;if(mod(i,2)==0)bottom_heat=-100
   f%bottom_conduction=bottom_heat
   do j=1,nodes
    if(i==1.or.i==5.or.i==6)ports%irrigation_cm_day(j)=.2d0*j
    if(i==2.or.i==5.or.i==6)ports%drainage_cm_day(:,j)=[.05d0*j,.02d0*j]
    if(i==3.or.i==5.or.i==6)ports%root_cm_day(j)=.1d0*j
    if(i>=5)f%soil_heat(j)=(-1d0)**j*.5d0
   enddo
   if(i==4.or.i==6)then
    f%rain=0;f%evaporation=1e-5_real64*(1+.1d0*i)
   endif
  endif
  call export_joint66(c,s,before,status);if(status/=0)error stop 'before frame refused'
  call save(trim(stem)//'-before.bin',before)
  call inspect_joint66(c,s,ready,generation,clock,head,theta,temperature,origin,exterior)
  if(.not.ready)error stop 'accepted joint inspection refused'
  if(nodes==34)policy%surface_guess_C=temperature(1)
  ! N34 warm-sky fixture: incoming LW is interval energy over the actual clock span.
  if(nodes==34.or.trim(profile)=='cycle')f%longwave_down=p%sigma*(10d0+273.15d0)**4*p%seconds_per_time_unit*((clock+dt)-clock)
  write(u,*)'STEP',i,generation
  write(u,'(a,2(es46.35e4,1x))')'TIME ',clock,dt
  write(u,'(a,*(es46.35e4,1x))')'H0 ',head
  write(u,'(a,*(es46.35e4,1x))')'W0 ',theta
  write(u,'(a,*(es46.35e4,1x))')'T0 ',temperature
  write(u,'(a,4(es46.35e4,1x))')'FORCING ',f%rain,f%rain_temperature,f%shortwave,f%longwave_down
  write(u,'(a,3(es46.35e4,1x))')'BOTTOM ',bottom_flux,bottom_heat,f%bottom_temperature
  write(u,'(a,es46.35e4)')'EVAPORATION ',f%evaporation
  write(u,'(a,*(es46.35e4,1x))')'IRRIGATION_RATE ',ports%irrigation_cm_day
  write(u,'(a,*(es46.35e4,1x))')'DRAINAGE_RATE_1 ',ports%drainage_cm_day(1,:)
  write(u,'(a,*(es46.35e4,1x))')'DRAINAGE_RATE_2 ',ports%drainage_cm_day(2,:)
  write(u,'(a,*(es46.35e4,1x))')'ROOT_RATE ',ports%root_cm_day
  write(u,'(a,*(es46.35e4,1x))')'CELL_HEAT ',f%soil_heat
  call trial_joint70_with_ports(c,s,dt,f,policy,bottom_flux,ports,trial);call inspect_trial_joint66(trial,obs,candidate)
  if(.not.obs%available.or.obs%status/=0)then
   write(*,*)'JOINT66_ACTUAL_REFUSAL',i,obs%status,obs%water_status,obs%water_calls,obs%heat%status, &
    obs%heat%phase_status,obs%heat%soil_status,obs%heat%iterations,obs%heat%soil_calls,obs%packet_status
   write(*,*)'JOINT66_CANONICAL_RESIDUALS',obs%interval_residual,obs%origin_residual,obs%water_inventory_difference,obs%caloric_inventory_difference
   error stop 'valid joint trial refused'
  endif
  call export_joint66(c,candidate,reference,status);if(status/=0)error stop 'candidate frame refused'
  call save(trim(stem)//'-direct.bin',reference)
  call inspect_joint66(c,candidate,ready,generation,clock,head,theta,temperature,origin,exterior)
  write(u,'(a,*(es46.35e4,1x))')'H1 ',head
  write(u,'(a,*(es46.35e4,1x))')'W1 ',theta
  write(u,'(a,*(es46.35e4,1x))')'T1 ',temperature
  write(u,'(a,3(es52.35e4,1x))')'STOCK0 ',obs%stocks0
  write(u,'(a,3(es52.35e4,1x))')'STOCK1 ',obs%stocks1
  write(u,'(a,3(es52.35e4,1x))')'EXTERIOR ',obs%exterior_increment
  write(u,'(a,3(es52.35e4,1x))')'RESIDUAL ',obs%interval_residual
  write(u,'(a,3(es52.35e4,1x))')'ORIGIN_RESIDUAL ',obs%origin_residual
  write(u,'(a,3(es52.35e4,1x))')'ORIGIN ',origin
  write(u,'(a,3(es52.35e4,1x))')'CUMULATIVE ',exterior
  write(u,'(a,*(es46.35e4,1x))')'WATER_FACE ',obs%water%face_kg_m2
  write(u,'(a,*(es46.35e4,1x))')'NATIVE_SOURCE ',obs%water%source_kg_m2
  write(u,'(a,*(es46.35e4,1x))')'NATIVE_SINK ',obs%water%sink_kg_m2
  if(.not.allocated(obs%water%root_sink_kg_m2))error stop 'native root observation absent'
  write(u,'(a,*(es46.35e4,1x))')'NATIVE_ROOT ',obs%water%root_sink_kg_m2
  write(u,'(a,es46.35e4)')'WATER_DT ',obs%water%dt_day
  write(u,'(a,*(es46.35e4,1x))')'WATER_KMEAN ',obs%water%actual_kmean_cm_day
  write(u,'(a,*(es46.35e4,1x))')'WATER_GRADIENT ',obs%water%actual_head_gradient
  write(u,'(a,*(es52.35e4,1x))')'NATIVE_LOCAL_WATER ',obs%water%native_local_mass_kg_m2
  write(u,'(a,*(es52.35e4,1x))')'LOCAL_WATER ',obs%water%local_mass_kg_m2
  write(u,'(a,*(es52.35e4,1x))')'WATER_COHERENCE ',obs%water_inventory_difference
  write(u,'(a,es52.35e4)')'CALORIC_COHERENCE ',obs%caloric_inventory_difference
  write(u,'(a,3(es46.35e4,1x))')'SURFACE_ACTUAL ',obs%heat%surface_temperature_used,obs%heat%liquid_face,obs%heat%liquid_donor_temperature
  write(u,'(a,4(es52.35e4,1x))')'ATMOSPHERE_PARTS ',obs%heat%atmosphere_parts
  call emit_request(trim(stem)//'-soil-request.txt',obs%heat%soil_request)
  call emit(trim(stem)//'-soil-ledger.txt',obs%heat%soil_binding%ledger)
  ! Genuine failed water solve, then genuine thermal iteration refusal after water.
  do j=1,2
   badpolicy=policy
   if(j==1)badpolicy%water%max_iterations=1
   if(j==2)badpolicy%heat%max_iterations=1
   call trial_joint70_with_ports(c,s,dt,f,badpolicy,bottom_flux,ports,badtrial);call inspect_trial_joint66(badtrial,badobs,candidate)
   if(badobs%available.or.badobs%status==0)error stop 'genuine joint refusal absent'
   if(j==1.and.(badobs%status/=J66_WATER.or.badobs%water_status/=SW_SOLVE_RETRY_ADVISED.or.badobs%water_calls/=1))error stop 'wrong water refusal'
   if(j==2.and.(badobs%status/=J66_HEAT.or.badobs%water_status/=SW_SOLVE_CONVERGED.or.badobs%heat%soil_calls<1))error stop 'late actual heat refusal absent'
   call commit_joint66(c,s,badtrial,code);if(code/=J66_STATE)error stop 'refused joint committed'
   call export_joint66(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'joint refusal mutated full parent'
   call save(trim(stem)//merge('-water-refused.bin','-heat-refused.bin ',j==1),after)
   write(u,*)'ACTUAL_REFUSAL',j,badobs%status,badobs%water_status,badobs%water_calls,badobs%heat%status,badobs%heat%soil_calls
  enddo
  ! Missing inflow donor must refuse after real water without publishing state.
  badforcing=f;badforcing%bottom_temperature_known=.false.
  if(bottom_flux>0)then
   call trial_joint70_with_ports(c,s,dt,badforcing,policy,bottom_flux,ports,badtrial)
   call inspect_trial_joint66(badtrial,badobs,candidate)
   if(badobs%available.or.badobs%status/=J66_HEAT.or.badobs%water_status/=SW_SOLVE_CONVERGED)error stop 'missing inflow donor not refused'
   call commit_joint66(c,s,badtrial,code);if(code/=J66_STATE)error stop 'missing donor trial published'
   call export_joint66(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'missing donor changed parent'
   call save(trim(stem)//'-donor-refused.bin',after)
   write(u,*)'BOTTOM_DONOR_REFUSAL',badobs%status,badobs%water_status,badobs%heat%status
  elseif(bottom_flux<0)then
   call trial_joint70_with_ports(c,s,dt,badforcing,policy,bottom_flux,ports,badtrial)
   call inspect_trial_joint66(badtrial,badobs,candidate)
   if(.not.badobs%available.or.badobs%status/=0)error stop 'outflow wrongly needs exterior donor'
   call export_joint66(c,candidate,after,status);if(status/=0.or.any(after/=reference))error stop 'outflow donor affected result'
   call save(trim(stem)//'-outflow-unknown-donor.bin',after)
   write(u,*)'BOTTOM_OUTFLOW_UNKNOWN_DONOR_EXACT'
  else
   call trial_joint66(c,s,dt,f,policy,badtrial);call inspect_trial_joint66(badtrial,badobs,candidate)
   if(.not.badobs%available.or.badobs%status/=0)error stop 'old zero entry refused'
   call export_joint66(c,candidate,after,status);if(status/=0.or.any(after/=reference))error stop 'old zero entry changed'
   call save(trim(stem)//'-old-entry.bin',after)
   write(u,*)'BOTTOM_ZERO_OLD_ENTRY_EXACT'
  endif
  call trial_joint70_with_ports(c,s,dt,f,policy,ieee_value(0d0,ieee_quiet_nan),ports,badtrial)
  call inspect_trial_joint66(badtrial,badobs,candidate)
  if(badobs%available.or.badobs%status/=J66_INPUT.or.badobs%water_calls/=0)error stop 'nonfinite bottom not refused before water'
  call commit_joint66(c,s,badtrial,code);if(code/=J66_STATE)error stop 'nonfinite boundary published'
  call export_joint66(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'nonfinite bottom changed parent'
  call save(trim(stem)//'-nonfinite-refused.bin',after)
  write(u,*)'BOTTOM_NONFINITE_REFUSAL',badobs%status,badobs%water_calls
  if(any(ports%irrigation_cm_day>0))then
   badforcing=f;badforcing%soil_source_known=.false.
   call trial_joint70_with_ports(c,s,dt,badforcing,policy,bottom_flux,ports,badtrial)
   call inspect_trial_joint66(badtrial,badobs,candidate)
   if(badobs%available.or.badobs%status/=J66_HEAT.or.badobs%water_status/=SW_SOLVE_CONVERGED)error stop 'missing irrigation donor not refused'
   call commit_joint66(c,s,badtrial,code);if(code/=J66_STATE)error stop 'missing source donor published'
   call export_joint66(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'missing source donor changed parent'
   call save(trim(stem)//'-source-donor-refused.bin',after)
   write(u,*)'SOURCE_DONOR_REFUSAL',badobs%status,badobs%water_status,badobs%heat%status
  else
   badforcing=f;badforcing%soil_source_known=.false.;badforcing%soil_source_temperature=-13
   call trial_joint70_with_ports(c,s,dt,badforcing,policy,bottom_flux,ports,badtrial)
   call inspect_trial_joint66(badtrial,badobs,candidate)
   if(.not.badobs%available.or.badobs%status/=0)error stop 'source outflow wrongly needs exterior liquid donor'
   call export_joint66(c,candidate,after,status);if(status/=0.or.any(after/=reference))error stop 'unused incoming donor affected outflow'
   call save(trim(stem)//'-source-outflow-unknown-donor.bin',after)
   write(u,*)'SOURCE_OUTFLOW_UNKNOWN_DONOR_EXACT'
  endif
  do j=1,2
   badports=ports
   if(j==1)then
    badports%root_cm_day(1)=ieee_value(0d0,ieee_quiet_nan)
   else
    deallocate(badports%root_cm_day);allocate(badports%root_cm_day(nodes+1));badports%root_cm_day=0
   endif
   call trial_joint70_with_ports(c,s,dt,f,policy,bottom_flux,badports,badtrial)
   call inspect_trial_joint66(badtrial,badobs,candidate)
   if(badobs%available.or.badobs%status/=J66_INPUT.or.badobs%water_calls/=0)error stop 'invalid port shape or nonfinite root not refused before water'
   call commit_joint66(c,s,badtrial,code);if(code/=J66_STATE)error stop 'invalid port trial published'
   call export_joint66(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'invalid port changed parent'
   call save(trim(stem)//merge('-root-nonfinite.bin','-root-bad-shape.bin',j==1),after)
   write(u,*)'ROOT_INPUT_REFUSAL',j,badobs%status,badobs%water_calls
  enddo
  if(i==3)then
   do j=1,14
    damaged=before
    changed_origin=transfer(before(o:o+5),changed_origin);changed_exterior=transfer(before(e:e+5),changed_exterior)
    select case(j)
    case(1);damaged(1)=0
    case(2);damaged(5)=0
    case(3);damaged(13)=damaged(13)+1
    case(4);damaged(o:o+1)=transfer(1e9_real128,damaged(o:o+1))
    case(5);damaged(15+nodes)=transfer(.9d0,damaged(15+nodes))
    case(6);damaged(child_first)=0
    case(7)
     changed_origin(1)=changed_origin(1)+1;changed_exterior(1)=changed_exterior(1)-1
     damaged(o:o+5)=transfer(changed_origin,damaged(o:o+5));damaged(e:e+5)=transfer(changed_exterior,damaged(e:e+5))
    case(8)
     changed_origin(2)=changed_origin(2)+scale(1._real128,-10);changed_exterior(2)=changed_exterior(2)-scale(1._real128,-10)
     damaged(o:o+5)=transfer(changed_origin,damaged(o:o+5));damaged(e:e+5)=transfer(changed_exterior,damaged(e:e+5))
    case(9)
     changed_origin(3)=changed_origin(3)+scale(1._real128,-20);changed_exterior(3)=changed_exterior(3)-scale(1._real128,-20)
     damaged(o:o+5)=transfer(changed_origin,damaged(o:o+5));damaged(e:e+5)=transfer(changed_exterior,damaged(e:e+5))
    case(10)
     changed_exterior(1)=changed_exterior(1)+scale(1._real128,-24);damaged(e:e+5)=transfer(changed_exterior,damaged(e:e+5))
    case(11)
     changed_exterior(2)=changed_exterior(2)+scale(1._real128,-44);damaged(e:e+5)=transfer(changed_exterior,damaged(e:e+5))
    case(12)
     changed_exterior(3)=changed_exterior(3)+scale(1._real128,-44);damaged(e:e+5)=transfer(changed_exterior,damaged(e:e+5))
    case(13);damaged(14+2*nodes)=transfer(.9d0,damaged(14+2*nodes))
    case(14);damaged(3)=int(nodes+1,int64)
    end select
    write(native_stem,'(a,i0)')'native-refusal-',j
    call save(trim(native_stem)//'-attempt.bin',damaged)
    call import_joint66(c,damaged,s,status);if(status/=J66_NATIVE)error stop 'bad full native admitted'
    call export_joint66(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'bad native partially published'
    call save(trim(native_stem)//'-after.bin',after)
    write(u,*)'NATIVE_REFUSAL',j,J66_NATIVE
   enddo
  endif
  call trial_joint70_with_ports(c,s,dt,f,policy,bottom_flux,ports,trial);call inspect_trial_joint66(trial,obs,candidate)
  if(.not.obs%available.or.obs%status/=0)error stop 'valid immediate joint retry refused'
  call export_joint66(c,candidate,after,status);if(status/=0.or.any(after/=reference))error stop 'full joint direct retry mismatch'
  call save(trim(stem)//'-retry.bin',after)
  call commit_joint66(c,s,trial,status);if(status/=0)error stop 'joint atomic commit refused'
  call export_joint66(c,s,after,status);if(status/=0.or.any(after/=reference))error stop 'joint commit mismatch'
  call save(trim(stem)//'-committed.bin',after)
  call commit_joint66(c,s,trial,status);if(status/=J66_STATE)error stop 'stale joint accepted'
  call export_joint66(c,s,after,status);if(status/=0.or.any(after/=reference))error stop 'stale joint mutation'
  call save(trim(stem)//'-after-stale.bin',after)
  if(i==3)call save('checkpoint.bin',after)
  write(u,*)'ACCEPTED',i,obs%heat%iterations,obs%heat%soil_cell_calls
  flush(u)
 enddo
 call save('final.bin',after);close(u)
 print '(a)','JOINT70_WARM_ACTUAL_DISTRIBUTED_WATER_FULL_EXTERIOR_AND_OWN_ATOMIC_STATE_PRODUCED_NOT_INDEPENDENTLY_QUALIFIED'
contains
 subroutine save(path,words)
  character(*),intent(in)::path
  integer(int64),intent(in)::words(:)
  integer::unit
  open(newunit=unit,file=trim(path),status='replace',access='stream',form='unformatted');write(unit)words;close(unit)
 end subroutine
! Literal admitted63 packet emitters are appended by the recorded derivation.

subroutine emit_request(path,q)
character(*),intent(in)::path
type(phase_energy13_request_t),intent(in)::q
integer::u
open(newunit=u,file=path,status='replace')
write(u,*)size(q%phase),size(q%t0)
write(u,*)q%tref,q%tmin,q%tmax,q%properties_available,q%conduction_role,q%solid_role
write(u,'(a)')q%phase_owner
write(u,'(a)')q%conduction_owner
write(u,*)q%phase
write(u,'(*(es27.18e3,1x))') q%cp
write(u,'(*(es27.18e3,1x))') q%href
write(u,'(*(es27.18e3,1x))') q%t0
write(u,'(*(es27.18e3,1x))') q%t1
write(u,'(*(es27.18e3,1x))') q%solid
write(u,'(*(es27.18e3,1x))') q%m0
write(u,'(*(es27.18e3,1x))') q%m1
write(u,'(*(es27.18e3,1x))') q%face
write(u,'(*(es27.18e3,1x))') q%source_in
write(u,'(*(es27.18e3,1x))') q%source_out
write(u,'(*(es27.18e3,1x))') q%source_t
write(u,'(*(es27.18e3,1x))') q%boundary_t
write(u,'(*(es27.18e3,1x))') q%transfer
write(u,'(*(es27.18e3,1x))') q%conduction
write(u,'(*(es27.18e3,1x))') q%heat
write(u,*)q%inventory_known
write(u,*)q%source_t_known
write(u,*)q%boundary_t_known
write(u,*)q%solid_known
write(u,*)q%conduction_known
write(u,*)q%heat_known
write(u,*)q%transfer_known
close(u)
end subroutine
subroutine load(path,r)
character(len=*),intent(in) :: path
type(phase_energy13_request_t),intent(out) :: r
integer :: u,p,n
open(newunit=u,file=path,status='old',action='read')
read(u,*) p,n
read(u,*) r%tref,r%tmin,r%tmax,r%properties_available,r%conduction_role,r%solid_role
read(u,'(a)') r%phase_owner
read(u,'(a)') r%conduction_owner
allocate(r%phase(p),r%cp(p),r%href(p),r%t0(n),r%t1(n),r%solid(n),r%m0(p,n),r%m1(p,n), &
 r%face(p,n+1),r%source_in(p,n),r%source_out(p,n),r%source_t(p,n),r%boundary_t(p,2),r%transfer(p,p,n), &
 r%conduction(n+1),r%heat(n),r%inventory_known(p,2),r%source_t_known(p,n),r%boundary_t_known(p,2), &
 r%solid_known(n),r%conduction_known(n+1),r%heat_known(n),r%transfer_known(n))
read(u,*) r%phase
read(u,*) r%cp
read(u,*) r%href
read(u,*) r%t0
read(u,*) r%t1
read(u,*) r%solid
read(u,*) r%m0
read(u,*) r%m1
read(u,*) r%face
read(u,*) r%source_in
read(u,*) r%source_out
read(u,*) r%source_t
read(u,*) r%boundary_t
read(u,*) r%transfer
read(u,*) r%conduction
read(u,*) r%heat
read(u,*) r%inventory_known
read(u,*) r%source_t_known
read(u,*) r%boundary_t_known
read(u,*) r%solid_known
read(u,*) r%conduction_known
read(u,*) r%heat_known
read(u,*) r%transfer_known
close(u)
end subroutine
subroutine snapshot(path,r)
character(len=*),intent(in) :: path
type(phase_energy13_request_t),intent(in) :: r
integer :: u
open(newunit=u,file=path,access='stream',form='unformatted',status='replace')
write(u) r%tref
write(u) r%tmin
write(u) r%tmax
write(u) r%properties_available
write(u) r%conduction_role
write(u) r%solid_role
write(u) r%phase_owner
write(u) r%conduction_owner
write(u) allocated(r%phase)
if(allocated(r%phase)) then
write(u) shape(r%phase),r%phase
end if
write(u) allocated(r%cp)
if(allocated(r%cp)) then
write(u) shape(r%cp),r%cp
end if
write(u) allocated(r%href)
if(allocated(r%href)) then
write(u) shape(r%href),r%href
end if
write(u) allocated(r%t0)
if(allocated(r%t0)) then
write(u) shape(r%t0),r%t0
end if
write(u) allocated(r%t1)
if(allocated(r%t1)) then
write(u) shape(r%t1),r%t1
end if
write(u) allocated(r%solid)
if(allocated(r%solid)) then
write(u) shape(r%solid),r%solid
end if
write(u) allocated(r%m0)
if(allocated(r%m0)) then
write(u) shape(r%m0),r%m0
end if
write(u) allocated(r%m1)
if(allocated(r%m1)) then
write(u) shape(r%m1),r%m1
end if
write(u) allocated(r%face)
if(allocated(r%face)) then
write(u) shape(r%face),r%face
end if
write(u) allocated(r%source_in)
if(allocated(r%source_in)) then
write(u) shape(r%source_in),r%source_in
end if
write(u) allocated(r%source_out)
if(allocated(r%source_out)) then
write(u) shape(r%source_out),r%source_out
end if
write(u) allocated(r%source_t)
if(allocated(r%source_t)) then
write(u) shape(r%source_t),r%source_t
end if
write(u) allocated(r%boundary_t)
if(allocated(r%boundary_t)) then
write(u) shape(r%boundary_t),r%boundary_t
end if
write(u) allocated(r%transfer)
if(allocated(r%transfer)) then
write(u) shape(r%transfer),r%transfer
end if
write(u) allocated(r%conduction)
if(allocated(r%conduction)) then
write(u) shape(r%conduction),r%conduction
end if
write(u) allocated(r%heat)
if(allocated(r%heat)) then
write(u) shape(r%heat),r%heat
end if
write(u) allocated(r%inventory_known)
if(allocated(r%inventory_known)) then
write(u) shape(r%inventory_known),r%inventory_known
end if
write(u) allocated(r%source_t_known)
if(allocated(r%source_t_known)) then
write(u) shape(r%source_t_known),r%source_t_known
end if
write(u) allocated(r%boundary_t_known)
if(allocated(r%boundary_t_known)) then
write(u) shape(r%boundary_t_known),r%boundary_t_known
end if
write(u) allocated(r%solid_known)
if(allocated(r%solid_known)) then
write(u) shape(r%solid_known),r%solid_known
end if
write(u) allocated(r%conduction_known)
if(allocated(r%conduction_known)) then
write(u) shape(r%conduction_known),r%conduction_known
end if
write(u) allocated(r%heat_known)
if(allocated(r%heat_known)) then
write(u) shape(r%heat_known),r%heat_known
end if
write(u) allocated(r%transfer_known)
if(allocated(r%transfer_known)) then
write(u) shape(r%transfer_known),r%transfer_known
end if
close(u)
end subroutine
subroutine emit(path,v)
character(len=*),intent(in) :: path
type(phase_energy13_result_t),intent(in) :: v
integer :: u
open(newunit=u,file=path,status='replace')
write(u,*) v%status,v%evaluated,v%admissible,v%phase_equilibrium_qualified,v%whole_swap_energy_qualified
write(u,'(3es27.18e3)') v%water_column,v%dry_gas_column,v%energy_column
if(v%evaluated) then
write(u,'(*(es27.18e3,1x))') v%mass_residual
write(u,'(*(es27.18e3,1x))') v%phase_column
write(u,'(*(es27.18e3,1x))') v%u0
write(u,'(*(es27.18e3,1x))') v%u1
write(u,'(*(es27.18e3,1x))') v%phase_energy_face
write(u,'(*(es27.18e3,1x))') v%net_energy
write(u,'(*(es27.18e3,1x))') v%energy_residual
else
if(allocated(v%mass_residual).or.allocated(v%phase_column).or.allocated(v%u0).or. &
allocated(v%u1).or.allocated(v%phase_energy_face).or.allocated(v%net_energy).or. &
allocated(v%energy_residual)) error stop 'invalid input published partial ledger'
end if
close(u)
end subroutine
end program
