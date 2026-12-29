program multistep_material_driver74
 use iso_fortran_env,only:real64,real128,int64
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_surface_gas_energy63
 use mod_joint_water_energy66
 use mod_material_transport73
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
 type(material_transport73_t)::transport
 type(material_transport73_observation_t)::material_observation
 real(real64)::matrow(9),matdt(1),phi73(N),sand73(N),silt73(N),clay73(N),organic73(N)
 character(1024)::material_path
 character(64)::material_identity
 type(joint70_water_ports_t)::ports
 type(joint73_context_t),target::c
 type(joint73_state_t)::s,candidate,other,terminal_state
 type(joint73_trial_t)::trial,badtrial
 type(joint66_observation_t)::o,bad
 type(joint66_numerics_t)::policy,badpolicy
 type(open_water33_state_t)::surface
 real(real64)::properties(21),node(29),coeff(24,N),head0(N),theta0(N),temperature0(N),depth(N),background(N)
 real(real64)::conductance(N-1),source(N),sink(N),source_t(N),gas_t(N),source_known(N),gas_known(N),clock
 real(real64),allocatable::head1(:),theta1(:),temperature1(:)
 real(real128)::origin(3),exterior(3)
 integer(int64),allocatable::before(:),after(:),accepted(:),reference(:),checked(:)
 integer(int64)::generation,length,start_generation
 integer::j,k,u,count,status,n_invalid=0,negative(5,3)=0,zero_calls=0
 integer::step,start_step,steps
 character(32)::step_text,step_prefix
 real(real64)::duration
 logical::ready
 character(16)::mode,probe
 character(64)::identity,thermal_id,soil_id
 character(128)::header
 character(1024)::input_path,checkpoint,terminal_path
 call get_command_argument(1,mode);call get_command_argument(2,input_path);call get_command_argument(3,checkpoint)
 call get_command_argument(4,identity);call get_command_argument(5,thermal_id);call get_command_argument(6,soil_id)
 call get_command_argument(7,terminal_path);call get_command_argument(8,probe)
 call get_command_argument(9,material_path);call get_command_argument(10,material_identity)
 call get_command_argument(11,step_text);read(step_text,*)steps
 call get_command_argument(12,step_text);read(step_text,*)start_step
 if(steps<1.or.steps>3.or.start_step<1.or.start_step+steps>4)error stop 'selected trajectory bounds'
 if(trim(mode)=='cold'.and.steps/=1)error stop 'cold process owns one interval'
 step_prefix='' 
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
 open(newunit=u,file=trim(material_path),status='old',action='read')
 call read_values(u,matdt)
 do j=1,N
  call read_values(u,matrow)
  if(matrow(1)/=depth(j).or.matrow(2)/=geometry%node_distance(j))error stop 'material grid mismatch'
  phi73(j)=matrow(3);sand73(j)=matrow(4);silt73(j)=matrow(5);clay73(j)=matrow(6);organic73(j)=matrow(7)
 enddo
 close(u)
 call create_material_transport73(material_identity,depth,geometry%node_distance,phi73,sand73,silt73,clay73,organic73,transport,status)
 if(status/=MT73_OK)error stop 'material constructor'
 call create_joint73(geometry,hydraulic,head0,0d0,-200d0,p,initial,identity,thermal_id,soil_id,surface_parameters,transport,c,status)
 if(status/=J66_OK)then
  write(*,*)'CONSTRUCTOR_REFUSED',status;error stop 'profile context'
 endif
 call seed_joint73(c,s,status);if(status/=J66_OK)error stop 'profile seed'
 if(trim(mode)=='cold')then
  allocate(checked(joint73_words(c)));inquire(file=trim(checkpoint),size=length)
  if(length/=8_int64*size(checked))error stop 'cold frame length'
  open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted',action='read');read(u)checked;close(u)
  call import_joint73(c,checked,s,status);if(status/=J66_OK)error stop 'cold import'
 elseif(trim(mode)/='hot')then
  error stop 'profile mode'
 endif
 duration=properties(2)
 do step=start_step,start_step+steps-1
 write(step_prefix,'(a,i0,a)')'step',step,'-'
 call inspect_joint73(c,s,ready,start_generation,clock,head1,theta1,temperature1,origin,exterior)
 if(.not.ready.or.start_generation/=int(step-1,int64))error stop 'actual trajectory generation'
 head0=head1;theta0=theta1;temperature0=temperature1
 properties(1)=clock;properties(3)=(clock+duration)-clock
 n_invalid=0;negative=0
 write(*,'(a,1x,i0)')'STEP_BEGIN74',step
 write(*,'(a,6(1x,es46.35e4))')'START_ORIGIN_EXTERIOR74',origin,exterior
 call export_joint73(c,s,before,status);if(status/=J66_OK)error stop 'initial full frame' 
 if(trim(mode)=='hot'.and.step==1)call save(trim(checkpoint),before)
 policy%water%max_iterations=64;policy%water%max_backtracking=24
 policy%water%conductivity_implicit_mode=0;policy%water%conductivity_mean_method=1
 policy%water%compartment_balance_tolerance=1d-11;policy%water%total_balance_tolerance=1d-11
 policy%water%head_abs_tolerance=1d-13;policy%water%head_rel_tolerance=1d-13
 policy%water%ponding_tolerance=1d-13;policy%water%min_step_duration=1d-12
 policy%heat%max_iterations=64;policy%heat%relaxation=1d0;policy%heat%soil%max_iterations=256
 ports%known=.true.;ports%owner='ORIGINAL_OBSERVED_GROSS_OUTFLOW_PRESCRIBED_NOT_BIOLOGY'
 ports%irrigation_cm_day=source;ports%root_cm_day=[(0d0,j=1,N)]
 if(allocated(ports%drainage_cm_day))deallocate(ports%drainage_cm_day)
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
 if(trim(probe)=='negative'.and.step==2)then
  do k=1,3
   invalid=bottom72
   select case(k)
   case(1);invalid%reservoir_temperature_C=ieee_value(0d0,ieee_quiet_nan)
   case(2);invalid%reservoir_temperature_C=ieee_value(0d0,ieee_positive_inf)
   case(3);invalid%reservoir_temperature_C=huge(1d0)
   end select
   call trial_joint73(c,s,properties(2),f,policy,0d0,ports,surface_forcing,invalid%reservoir_temperature_C,badtrial)
   call inspect_trial_joint73(badtrial,bad,candidate)
   if(bad%available)error stop 'invalid bottom contact accepted'
   if(k<3)then
    if(bad%status/=J66_INPUT.or.bad%water_calls/=0)error stop 'invalid contact before-water guard'
   else
    if(bad%status/=J66_HEAT.or.bad%water_status/=SW_SOLVE_CONVERGED.or.bad%heat%soil_calls/=0)error stop 'contact representability guard'
   endif
   call commit_joint73(c,s,badtrial,status);if(status==J66_OK)error stop 'invalid contact publication'
   call export_joint73(c,s,after,status);if(status/=J66_OK.or.any(after/=before))error stop 'invalid contact mutation'
   negative(:,k)=[k,bad%status,bad%water_status,bad%water_calls,bad%heat%soil_calls]
   write(header,'(a,i0,a)')'negative-',k,'-after.bin';call save(trim(header),after)
   write(*,'(a,5(1x,i0))')'NEGATIVE_RESULT',negative(:,k)
  enddo
  n_invalid=3
 endif
 if(trim(probe)=='negative'.and.step==2)then
  do k=1,8
   if(allocated(checked))deallocate(checked)
   checked=before
   if(k==1)then
    j=1
   elseif(k==2)then
    j=5
   else
    j=13+(k-3)*N
   endif
   checked(j)=ieor(checked(j),1_int64)
   call import_joint73(c,checked,s,status);if(status==J66_OK)error stop 'foreign material/native accepted'
   call export_joint73(c,s,after,status);if(status/=J66_OK.or.any(after/=before))error stop 'foreign material/native mutation'
   write(header,'(a,i0,a)')'foreign-material-',k,'-after.bin';call save(trim(header),after)
  enddo
  write(*,'(a)')'FOREIGN_MATERIAL_NATIVE_8_REFUSALS_FULL_BEFOREIMAGE'
 endif
 call save('before.bin',before)
 if(trim(probe)=='negative'.and.step==2)then
 badpolicy=policy;badpolicy%heat%max_iterations=1
 call trial_joint73(c,s,properties(2),f,badpolicy,0d0,ports,surface_forcing,bottom72%reservoir_temperature_C,badtrial)
 call inspect_trial_joint73(badtrial,bad,candidate)
 if(bad%available.or.bad%status/=J66_HEAT.or.bad%water_status/=SW_SOLVE_CONVERGED.or.bad%heat%soil_calls<1.or. &
    bad%heat%soil_status/=0.or.bad%heat%status/=SG63_COUPLING)then
  write(*,*)'LATE_REFUSAL_DIAGNOSTIC',bad%status,bad%water_status,bad%packet_status,bad%heat%status
  error stop 'profile late heat refusal'
 endif
 call commit_joint73(c,s,badtrial,status);if(status==J66_OK)error stop 'refused commit'
 call export_joint73(c,s,after,status);if(status/=J66_OK.or.any(before/=after))error stop 'late refusal mutation'
 call save('late-refusal-after.bin',after)
 write(*,*)'LATE_OUTER_REFUSAL',bad%status,bad%water_status,bad%heat%status,bad%heat%soil_status,bad%heat%soil_iterations
 endif
 call trial_joint73(c,s,properties(2),f,policy,0d0,ports,surface_forcing,bottom72%reservoir_temperature_C,trial)
 call inspect_trial_joint73(trial,o,candidate,material_observation)
 if(.not.o%available.or.o%status/=J66_OK)then
  write(*,*)'PROFILE_REFUSAL',o%status,o%water_status,o%packet_status,o%heat%status,o%heat%iterations,o%heat%interface_error
  write(*,*)'PROFILE_SOIL_DIAGNOSTIC',o%heat%soil_status,o%heat%soil_iterations,o%heat%soil_calls,o%heat%soil_cell_calls
  write(*,*)'PROFILE_GLOBAL_DIAGNOSTIC',o%interval_residual,o%origin_residual,o%heat%energy_residual,o%heat%mass_residual
  error stop 'profile positive'
 endif
 call export_joint73(c,candidate,reference,status);if(status/=J66_OK)error stop 'candidate native'
 call export_joint73(c,s,after,status);if(status/=J66_OK.or.any(before/=after))error stop 'uncommitted trial mutation'
 call commit_joint73(c,s,trial,status);if(status/=J66_OK)error stop 'profile publication'
 call export_joint73(c,s,accepted,status);if(status/=J66_OK.or.any(accepted/=reference))error stop 'committed mismatch'
 call commit_joint73(c,s,trial,status);if(status==J66_OK)error stop 'stale publication'
 call export_joint73(c,s,after,status);if(status/=J66_OK.or.any(after/=accepted))error stop 'stale mutation'
 call save('accepted.bin',accepted)
 if(trim(mode)=='cold')then
  write(header,'(a,i0,a)')'step',step,'-accepted.bin'
  inquire(file=trim(terminal_path)//'/'//trim(header),size=length)
  if(length/=8_int64*size(accepted))error stop 'terminal cold frame length'
  open(newunit=u,file=trim(terminal_path)//'/'//trim(header),status='old',access='stream',form='unformatted',action='read');read(u)checked;close(u)
  if(any(checked/=accepted))error stop 'independent cold accepted mismatch'
  call import_joint73(c,checked,terminal_state,status);if(status/=J66_OK)error stop 'terminal cold import'
  call export_joint73(c,terminal_state,after,status);if(status/=J66_OK.or.any(after/=accepted))error stop 'terminal cold reconstruction'
  call save('terminal-cold.bin',after)
 endif
 call inspect_joint73(c,s,ready,generation,clock,head1,theta1,temperature1,origin,exterior)
 if(.not.ready.or.generation/=start_generation+1)error stop 'accepted state'
 call inspect_joint73_surface(c,s,surface,status);if(status/=J66_OK)error stop 'surface state'
 write(*,'(a)')'MULTISTEP74_ACTUAL_REFERENCE_MATERIAL_V1'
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
 call bits('MATERIAL_THETA_MID',material_observation%theta_mid)
 call bits('MATERIAL_CP',material_observation%capacity_J_cm3_K)
 call bits('MATERIAL_K',material_observation%conductivity_J_cm_K_day)
 call bits('MATERIAL_INTERIOR_RATE',material_observation%interior_W_m2_K)
 call bits('MATERIAL_BOTTOM_H',[material_observation%bottom_J_m2_K])
 call bits('BOTTOM_PORT',[o%heat%active_soil%boundary_contact(2),o%heat%active_soil%boundary_contact_t(2), &
  real(merge(1,0,o%heat%active_soil%boundary_contact_known(2)),real64)])
 write(*,'(a,2(1x,i0))')'EXTRA_CALLS',n_invalid,zero_calls
 if(n_invalid>0)write(*,'(a,30(1x,i0))')'NEGATIVE_RESULTS',negative
 call bits('CONDUCTION',o%heat%soil_request%conduction)
 call bits('SOIL_M0',reshape(o%heat%soil_request%m0,[3*N]));call bits('SOIL_M1',reshape(o%heat%soil_request%m1,[3*N]))
 write(*,'(a,15(1x,es46.35e4))')'LEDGER',o%stocks0,o%stocks1,o%exterior_increment,o%interval_residual,o%origin_residual
 write(*,'(a,6(1x,i0))')'COST',bad%water_calls,o%water_calls,0,bad%heat%soil_calls,o%heat%soil_calls,o%heat%iterations
 write(*,'(a,1x,a)')'COMPLETE_PRISTINE_COLD_OR_POST_REFUSAL_DIRECT_RETRY_STALE_AND_NATIVE_FRAME',trim(mode)
 write(*,'(a,6(1x,es46.35e4))')'END_ORIGIN_EXTERIOR74',origin,exterior
 write(*,'(a,1x,i0)')'STEP_END74',step
 enddo 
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
  character(2048)::destination
  destination=path
  if(index(path,'/')==0.and.index(path,achar(92))==0.and.index(path,':')==0)destination=trim(step_prefix)//path
  open(newunit=unit,file=trim(destination),status='new',access='stream',form='unformatted',action='write');write(unit)words;close(unit)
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
