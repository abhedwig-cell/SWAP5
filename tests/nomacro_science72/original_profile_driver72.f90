program original_profile_driver72
 use iso_fortran_env,only:real64,real128,int64
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_surface_gas_energy63
 use mod_joint_water_energy66
 use mod_bottom_thermal_contact72
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan,ieee_positive_inf
 use mod_open_water_phase33,only:open_water33_state_t
 implicit none
 integer,parameter::N=34
 type(soil_water_parameter_set_t),target::geometry
 type(b110_default_mvg_parameters_t),target::hydraulic
 type(surface_gas63_parameters_t)::p
 type(surface_gas63_initial_t)::initial
 type(surface_gas63_forcing_t)::f
 type(joint71_surface_parameters_t)::surface_parameters
 type(joint71_surface_forcing_t)::surface_forcing
 type(bottom_thermal_contact72_t)::bottom72,invalid
 type(joint70_water_ports_t)::ports
 type(joint66_context_t),target::c
 type(joint66_state_t)::s,candidate,other,terminal_state
 type(joint66_trial_t)::trial,badtrial,retry
 type(joint66_observation_t)::o,bad,again,absent_observation
 type(joint66_numerics_t)::policy,badpolicy
 type(open_water33_state_t)::surface
 real(real64)::properties(21),node(29),coeff(24,N),head0(N),theta0(N),temperature0(N),depth(N),background(N)
 real(real64)::conductance(N-1),source(N),sink(N),source_t(N),gas_t(N),source_known(N),gas_known(N),clock
 real(real64),allocatable::head1(:),theta1(:),temperature1(:)
 real(real128)::origin(3),exterior(3)
 integer(int64),allocatable::before(:),after(:),accepted(:),reference(:),checked(:),absent_reference(:)
 integer(int64)::generation,length
 integer::j,k,u,count,status,n_invalid=0,negative(5,6)=0,zero_calls=0
 logical::ready
 character(16)::mode,probe
 character(64)::identity,thermal_id,soil_id
 character(128)::header
 character(1024)::input_path,checkpoint,terminal_path
 call get_command_argument(1,mode);call get_command_argument(2,input_path);call get_command_argument(3,checkpoint)
 call get_command_argument(4,identity);call get_command_argument(5,thermal_id);call get_command_argument(6,soil_id)
 call get_command_argument(7,terminal_path);call get_command_argument(8,probe)
 open(newunit=u,file=trim(input_path),status='old',action='read')
 read(u,'(a)')header;if(trim(header)/='ORIGINAL_PROFILE72_STEP513_V1')error stop 'input identity'
 read(u,*)count;if(count/=N)error stop 'input grid'
 call read_values(u,properties)
 do j=1,N
  call read_values(u,node)
  head0(j)=node(1);theta0(j)=node(2);temperature0(j)=node(3);depth(j)=node(4);background(j)=node(5);coeff(:,j)=node(6:29)
 enddo
 call read_values(u,conductance);call read_values(u,source);call read_values(u,sink)
 call read_values(u,source_t);call read_values(u,gas_t);call read_values(u,source_known);call read_values(u,gas_known);close(u)
 if(properties(3)/=((properties(1)+properties(2))-properties(1)))error stop 'actual interval identity'
 call initialize_column_context(depth)
 geometry%active_nodes=N;geometry%parameter_set_id=7134_int64
 geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(1:N)
 call initialize_b110_default_mvg_parameters(hydraulic,coeff)
 p%known=.true.;p%owner='ORIGINAL_PROFILE513_EXPLICIT_BOTTOM_ROBIN_VERIFICATION72'
 p%soil%known=.true.;p%soil%owner=p%owner;p%retention=0;p%seconds_per_time_unit=86400
 p%albedo=properties(9);p%emissivity=properties(10);p%sigma=properties(11)
 p%air_contact_W_m2_K=properties(12);p%surface_conductance=properties(14);p%interior_conductance=conductance
 allocate(p%soil%material(N))
 do j=1,N
  associate(m=>p%soil%material(j))
   m%soil%known=.true.;m%soil%owner=p%owner;m%soil%theta_r=coeff(1,j);m%soil%theta_s=coeff(2,j)
   m%soil%alpha=100d0*coeff(4,j);m%soil%n=coeff(6,j);m%soil%m=coeff(7,j);m%soil%psi0=0
   m%soil%rho=1000;m%soil%dz=depth(j)/100;m%soil%tm=273.15d0;m%soil%g=9.81d0
   m%soil%latent=333580;m%soil%water_cp=properties(4);m%soil%ice_cp=2100
   m%soil%background_capacity=background(j);m%soil%tmin=-20;m%soil%tmax=20
   m%gas_density=properties(5);m%gas_cp=properties(6);m%saturated_reference_known=.true.;m%saturated_reference=0
  end associate
 enddo
 p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100;p%surface%tmin=-20;p%surface%tmax=20
 initial%known=.true.;initial%owner=p%owner;initial%soil%known=.true.;initial%soil%owner=p%owner
 initial%soil%time=properties(1);initial%soil%temperature=temperature0;initial%soil%theta=theta0;initial%soil%water=10*depth*theta0
 initial%surface%water%liquid=0;initial%surface%water%ice=0;initial%surface%water%temperature=0;initial%surface%temperature_available=.false.
 surface_parameters%known=.true.;surface_parameters%owner='EXPLICIT_DORMANT_SURFACE_GEOMETRY_BARE_INTERVAL'
 surface_parameters%ponding_max_cm=.1d0;surface_parameters%runoff_resistance_day=.01d0;surface_parameters%runoff_exponent=1
 call create_joint71(geometry,hydraulic,head0,0d0,-200d0,p,initial,identity,thermal_id,soil_id,surface_parameters,c,status)
 if(status/=J66_OK)then
  write(*,*)'CONSTRUCTOR_REFUSED',status;error stop 'profile context'
 endif
 call seed_joint66(c,s,status);if(status/=J66_OK)error stop 'profile seed'
 if(trim(mode)=='cold')then
  allocate(checked(joint66_words(c)));inquire(file=trim(checkpoint),size=length)
  if(length/=8_int64*size(checked))error stop 'cold frame length'
  open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted',action='read');read(u)checked;close(u)
  call import_joint66(c,checked,s,status);if(status/=J66_OK)error stop 'cold import'
 elseif(trim(mode)/='hot')then
  error stop 'profile mode'
 endif
 call export_joint66(c,s,before,status);if(status/=J66_OK)error stop 'initial full frame'
 if(trim(mode)=='hot')call save(trim(checkpoint),before)
 policy%water%max_iterations=64;policy%water%max_backtracking=24
 policy%water%conductivity_implicit_mode=0;policy%water%conductivity_mean_method=1
 policy%water%compartment_balance_tolerance=1d-11;policy%water%total_balance_tolerance=1d-11
 policy%water%head_abs_tolerance=1d-13;policy%water%head_rel_tolerance=1d-13
 policy%water%ponding_tolerance=1d-13;policy%water%min_step_duration=1d-12
 policy%heat%max_iterations=64;policy%heat%relaxation=.5d0;policy%heat%soil%max_iterations=64
 ports%known=.true.;ports%owner='ORIGINAL_OBSERVED_GROSS_OUTFLOW_PRESCRIBED_NOT_BIOLOGY'
 ports%irrigation_cm_day=source;ports%root_cm_day=[(0d0,j=1,N)]
 allocate(ports%drainage_cm_day(1,N));ports%drainage_cm_day(1,:)=sink
 surface_forcing%known=.true.;surface_forcing%owner='RECORDED_E52_BARE_DEMAND'
 surface_forcing%potential_bare_evaporation_cm_day=properties(19)
 f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.
 f%shortwave=properties(7);f%longwave_down=properties(8);f%air_temperature=properties(13)
 f%rain=properties(17);f%rain_temperature=properties(18);f%rain_temperature_known=.true.
 f%bottom_conduction=properties(15);f%bottom_conduction_known=.true.
 f%bottom_temperature=properties(16);f%bottom_temperature_known=.true.
 f%soil_heat=[(0d0,j=1,N)];f%soil_heat_known=[(.true.,j=1,N)]
 f%soil_source_temperature=source_t;f%soil_source_known=source_known==1
 f%gas_source_temperature=gas_t;f%gas_source_known=gas_known==1
 bottom72%known=.true.;bottom72%owner='EXPLICIT_ORIGINAL_OR_DECLARED_CONTROL_BOTTOM_CONTACT72'
 bottom72%conductance_J_m2_K=properties(20);bottom72%reservoir_temperature_C=properties(21)
 if(trim(probe)=='negative')then
  do k=1,6
   invalid=bottom72
   select case(k)
   case(1);invalid%known=.false.
   case(2);invalid%owner=''
   case(3);invalid%conductance_J_m2_K=-1
   case(4);invalid%conductance_J_m2_K=ieee_value(0d0,ieee_quiet_nan)
   case(5);invalid%reservoir_temperature_C=ieee_value(0d0,ieee_positive_inf)
   case(6);invalid%conductance_J_m2_K=huge(1d0)
   end select
   call trial_joint72_with_bottom_contact(c,s,properties(2),f,policy,0d0,ports,surface_forcing,invalid,badtrial)
   call inspect_trial_joint66(badtrial,bad,candidate)
   if(bad%available)error stop 'invalid bottom contact accepted'
   if(k<6)then
    if(bad%status/=J66_INPUT.or.bad%water_calls/=0)error stop 'invalid contact before-water guard'
   else
    if(bad%status/=J66_HEAT.or.bad%water_status/=SW_SOLVE_CONVERGED.or.bad%heat%soil_calls/=0)error stop 'contact representability guard'
   endif
   call commit_joint66(c,s,badtrial,status);if(status==J66_OK)error stop 'invalid contact publication'
   call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(after/=before))error stop 'invalid contact mutation'
   negative(:,k)=[k,bad%status,bad%water_status,bad%water_calls,bad%heat%soil_calls]
  enddo
  n_invalid=6
 endif
 if(properties(20)==0)then
  call trial_joint71(c,s,properties(2),f,policy,0d0,ports,surface_forcing,trial)
  call inspect_trial_joint66(trial,absent_observation,candidate)
  if(.not.absent_observation%available.or.absent_observation%status/=J66_OK)error stop 'old absent contact route'
  call export_joint66(c,candidate,absent_reference,status);if(status/=J66_OK)error stop 'absent contact native'
  zero_calls=absent_observation%water_calls
 endif
 badpolicy=policy;badpolicy%heat%max_iterations=1
 call trial_joint72_with_bottom_contact(c,s,properties(2),f,badpolicy,0d0,ports,surface_forcing,bottom72,badtrial)
 call inspect_trial_joint66(badtrial,bad,candidate)
 if(bad%available.or.bad%status/=J66_HEAT.or.bad%water_status/=SW_SOLVE_CONVERGED.or.bad%heat%soil_calls<1)then
  write(*,*)'LATE_REFUSAL_DIAGNOSTIC',bad%status,bad%water_status,bad%packet_status,bad%heat%status
  error stop 'profile late heat refusal'
 endif
 call commit_joint66(c,s,badtrial,status);if(status==J66_OK)error stop 'refused commit'
 call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(before/=after))error stop 'late refusal mutation'
 call trial_joint72_with_bottom_contact(c,s,properties(2),f,policy,0d0,ports,surface_forcing,bottom72,trial)
 call inspect_trial_joint66(trial,o,candidate)
 if(.not.o%available.or.o%status/=J66_OK)then
  write(*,*)'PROFILE_REFUSAL',o%status,o%water_status,o%packet_status,o%heat%status,o%heat%iterations,o%heat%interface_error
  write(*,*)'PROFILE_SOIL_DIAGNOSTIC',o%heat%soil_status,o%heat%soil_iterations,o%heat%soil_calls,o%heat%soil_cell_calls
  write(*,*)'PROFILE_GLOBAL_DIAGNOSTIC',o%interval_residual,o%origin_residual,o%heat%energy_residual,o%heat%mass_residual
  error stop 'profile positive'
 endif
 call export_joint66(c,candidate,reference,status);if(status/=J66_OK)error stop 'candidate native'
 if(properties(20)==0)then
  if(any(reference/=absent_reference))error stop 'explicit zero contact not byte-identical to absence'
 endif
 call trial_joint72_with_bottom_contact(c,s,properties(2),f,policy,0d0,ports,surface_forcing,bottom72,retry)
 call inspect_trial_joint66(retry,again,other);if(.not.again%available.or.again%status/=J66_OK)error stop 'direct retry'
 call export_joint66(c,other,checked,status);if(status/=J66_OK.or.any(checked/=reference))error stop 'direct retry mismatch'
 call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(before/=after))error stop 'uncommitted trial mutation'
 call commit_joint66(c,s,trial,status);if(status/=J66_OK)error stop 'profile publication'
 call export_joint66(c,s,accepted,status);if(status/=J66_OK.or.any(accepted/=reference))error stop 'committed mismatch'
 call commit_joint66(c,s,retry,status);if(status==J66_OK)error stop 'stale publication'
 call export_joint66(c,s,after,status);if(status/=J66_OK.or.any(after/=accepted))error stop 'stale mutation'
 call save('before.bin',before);call save('accepted.bin',accepted)
 if(trim(mode)=='cold')then
  inquire(file=trim(terminal_path),size=length)
  if(length/=8_int64*size(accepted))error stop 'terminal cold frame length'
  open(newunit=u,file=trim(terminal_path),status='old',access='stream',form='unformatted',action='read');read(u)checked;close(u)
  if(any(checked/=accepted))error stop 'independent cold accepted mismatch'
  call import_joint66(c,checked,terminal_state,status);if(status/=J66_OK)error stop 'terminal cold import'
  call export_joint66(c,terminal_state,after,status);if(status/=J66_OK.or.any(after/=accepted))error stop 'terminal cold reconstruction'
  call save('terminal-cold.bin',after)
 endif
 call inspect_joint66(c,s,ready,generation,clock,head1,theta1,temperature1,origin,exterior)
 if(.not.ready.or.generation/=1)error stop 'accepted state'
 call inspect_joint71_surface(c,s,surface,status);if(status/=J66_OK)error stop 'surface state'
 write(*,'(a)')'ORIGINAL_PROFILE72_ACTUAL_STEP513_V1'
 call bits('PROPERTIES',properties);call bits('HEAD0',head0);call bits('HEAD1',head1)
 call bits('THETA0',theta0);call bits('THETA1',theta1);call bits('TEMPERATURE0',temperature0);call bits('TEMPERATURE1',temperature1)
 call bits('DZ',depth);call bits('BACKGROUND',background);call bits('DISTANCE',geometry%node_distance)
 do j=1,N
  write(header,'(a,i0)')'HYDRAULIC_',j;call bits(trim(header),coeff(1:7,j))
 enddo
 call bits('FACE',o%water%face_kg_m2);call bits('KMEAN',o%water%actual_kmean_cm_day);call bits('GRADIENT',o%water%actual_head_gradient)
 call bits('SOURCE',o%water%source_kg_m2);call bits('SINK',o%water%sink_kg_m2);call bits('ROOT',o%water%root_sink_kg_m2)
 call bits('SOURCE_T',source_t);call bits('GAS_T',gas_t)
 call bits('GAS_SOURCE',o%heat%active_soil%source_in(2,:));call bits('GAS_SINK',o%heat%active_soil%source_out(2,:))
 call bits('SKIN_CONTACT',[o%heat%surface_temperature_used,real(o%heat%contact,real64)])
 call bits('SURFACE_RAW',[o%surface%pond0_cm,o%surface%pond1_cm,o%surface%qtop_cm_day,o%water%dt_day, &
  o%surface%rain_kg_m2,o%surface%infiltration_kg_m2,o%surface%bare_evaporation_kg_m2, &
  o%surface%pond_evaporation_kg_m2,o%surface%runoff_kg_m2,surface%water%liquid,surface%water%ice,surface%water%temperature])
 call bits('BOTTOM_PORT',[o%heat%active_soil%boundary_contact(2),o%heat%active_soil%boundary_contact_t(2), &
  real(merge(1,0,o%heat%active_soil%boundary_contact_known(2)),real64)])
 write(*,'(a,2(1x,i0))')'EXTRA_CALLS',n_invalid,zero_calls
 if(n_invalid>0)write(*,'(a,30(1x,i0))')'NEGATIVE_RESULTS',negative
 call bits('CONDUCTION',o%heat%soil_request%conduction)
 call bits('SOIL_M0',reshape(o%heat%soil_request%m0,[3*N]));call bits('SOIL_M1',reshape(o%heat%soil_request%m1,[3*N]))
 write(*,'(a,15(1x,es46.35e4))')'LEDGER',o%stocks0,o%stocks1,o%exterior_increment,o%interval_residual,o%origin_residual
 write(*,'(a,6(1x,i0))')'COST',bad%water_calls,o%water_calls,again%water_calls,bad%heat%soil_calls,o%heat%soil_calls,o%heat%iterations
 write(*,'(a)')'COMPLETE OWN_LATE_REFUSAL_DIRECT_RETRY_STALE_AND_NATIVE_FRAME'
contains
 subroutine read_values(unit,values)
  integer,intent(in)::unit
  real(real64),intent(out)::values(:)
  integer(int64)::words(size(values))
  read(unit,'(*(z16,1x))')words;values=transfer(words,values)
 end subroutine
 subroutine save(path,words)
  character(*),intent(in)::path
  integer(int64),intent(in)::words(:)
  integer::unit
  open(newunit=unit,file=path,status='new',access='stream',form='unformatted',action='write');write(unit)words;close(unit)
 end subroutine
 subroutine bits(label,values)
  character(*),intent(in)::label
  real(real64),intent(in)::values(:)
  integer::i
  write(*,'(a)',advance='no')trim(label)
  do i=1,size(values)
   write(*,'(1x,z16.16)',advance='no')transfer(values(i),0_int64)
  enddo
  write(*,*)
 end subroutine
end program
