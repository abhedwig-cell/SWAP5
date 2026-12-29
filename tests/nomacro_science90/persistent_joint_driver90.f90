
program coupled_surface_driver90
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_profile_gas_soil_energy62
 use mod_surface_gas_energy63
 use mod_open_water_phase33,only:open_water33_state_t
 use fixture_frozen_surface87
 use fixture_joint_soil_leaf90
 use mod_cold_root_warm_leaf89
 use mod_dry_canopy_energy19
 implicit none
 integer,parameter::n=2
 type(soil_water_parameter_set_t)::geometry
 type(b110_default_mvg_parameters_t)::hydraulic
 type(b110_default_mvg_provider_t)::warm
 type(profile_gas62_parameters_t)::material
 type(profile_gas62_initial_t)::initial
 type(surface_gas63_parameters_t)::p
 type(surface_gas63_initial_t)::si
 type(surface_gas63_forcing_t)::f,badf
 type(surface_gas63_numerics_t)::hp,badhp
 type(soil_water_numerical_config_t)::wp,badwp
 type(joint90_context_t),target::c
 type(joint90_state_t)::s,candidate,pristine,refused
 type(joint90_trial_t)::trial,badtrial,retry
 type(frozen_surface87_observation_t)::o,bado,ro
 type(joint90_observation_t)::jo,jbad,jretry
 type(open_water33_state_t)::surface
 real(real64),allocatable::coeff(:,:),heads(:),refs(:),ice(:),t(:),theta(:),v(:),k(:),cap(:),dk(:)
 real(real128)::origins(3),exterior(3)
 integer(int64),parameter::REQUEST_MAGIC=int(z'5335435251303839',int64),RESULT_MAGIC=int(z'5335435253303839',int64)
 integer::trial_calls=0,leaf_refusals=0,exact_retries=0
 real(real128)::book90(4),combined90(3),stock90(3)
 real(real128)::actual_seconds
 real(real64),parameter::dt=1e-3_real64,heats(3)=[500d0,-200d0,300d0],sw(3)=[1d0,2d0,.5d0],rain(3)=[.1d0,100d0,.1d0],pond_evap(3)=[.0001d0,.0002d0,.0001d0]
 real(real64)::time
 integer(int64)::generation
 integer(int64),allocatable::before(:),after(:),accepted(:),direct(:),damaged(:),old_policy_frame(:)
 integer::j,step,first,last,status,u,code,at,file_bytes
 logical::ready
 character(64),parameter::identity='8721872187218721872187218721872187218721872187218721872187218721'
 character(64),parameter::soil_id='8755875587558755875587558755875587558755875587558755875587558755'
 character(1024)::checkpoint
 character(16)::mode,arg,stem,scenario
 call get_command_argument(1,scenario);call get_command_argument(2,mode);call get_command_argument(3,checkpoint)
 if(trim(scenario)/='frozen'.and.trim(scenario)/='mixed')error stop 'unselected scenario'
 allocate(coeff(24,n),v(n),k(n),cap(n),dk(n));coeff=0
 do j=1,n
  coeff(1:7,j)=[.05d0,.45d0,1d0,.02d0,.5d0,1.5d0,1d0/3]
  coeff(8,j)=.02d0;coeff(10,j)=1;coeff(11,j)=.999d0;coeff(12,j)=.99d0
  coeff(22,j)=-1e6;coeff(23,j)=1e-12
 enddo
 call initialize_column_context(spread(10d0,1,n))
 geometry%active_nodes=n;geometry%parameter_set_id=7500+n;geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(:n)
 call initialize_b110_default_mvg_parameters(hydraulic,coeff)
 call bind_b110_default_mvg_provider(warm,hydraulic,dt);call warm%evaluate(spread(-100d0,1,n),v,k,cap,dk)
 material%known=.true.;material%owner='MANUFACTURED57_MATERIAL_KSAT1_OMEGA7_NO_FIELD_CALIBRATION'
 allocate(material%material(n))
 do j=1,n
  associate(m=>material%material(j),p=>material%material(j)%soil)
   p%known=.true.;p%owner=material%owner;p%theta_r=.05d0;p%theta_s=.45d0;p%alpha=2
   p%n=1.5d0;p%m=1d0/3;p%psi0=0;p%rho=1000;p%dz=.1d0;p%tm=273.15d0;p%g=9.81d0
   p%latent=333580;p%water_cp=4180;p%ice_cp=2100;p%background_capacity=10000;p%tmin=-20;p%tmax=20
   m%gas_density=1.2d0;m%gas_cp=1005;m%saturated_reference_known=.true.;m%saturated_reference=0
  end associate
 enddo
 initial%known=.true.;initial%owner=material%owner;initial%time=.125d0
 initial%temperature=spread(-.02d0,1,n);if(n==2)initial%temperature(2)=-.03d0
 initial%theta=v;initial%water=10*dz*v
 ! New initial mixed case is explicitly separate from the literal frozen75 factory.
 if(trim(scenario)=='mixed')initial%temperature(2)=.02d0
 p%known=.true.;p%owner='RESEARCH_DYNAMIC_LIQUID_SKIN_FROZEN_REFERENCE87';p%soil=material
 p%surface_conductance=2;p%retention=0;p%albedo=.2d0;p%emissivity=.95d0
 p%sigma=5.670374419e-8_real64;p%air_contact_W_m2_K=5;p%seconds_per_time_unit=86400
 p%interior_conductance=spread(.02d0,1,n-1)
 p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100
 p%surface%tmin=-20;p%surface%tmax=20
 si%known=.true.;si%owner=p%owner;si%soil=initial
 si%surface%water%liquid=1;si%surface%water%temperature=5;si%surface%temperature_available=.true.
 call create_joint90(geometry,hydraulic,p,si,7d0,.1d0,.001d0,1d0,identity,soil_id,c,status)
 write(*,*)'CONSTRUCTOR',status;if(status/=FS87_OK)error stop 'bare context'
 call seed_joint90(c,s,status);if(status/=FS87_OK)error stop 'bare seed'
 first=1;last=3 ! Prospectively contracted persistent continuation
 if(trim(mode)=='cold')then
  call get_command_argument(4,arg);read(arg,*)first;last=first
  call export_joint90(c,s,before,status)
  open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old');read(u)before;close(u)
  call import_joint90(c,before,s,status);if(status/=FS87_OK)error stop 'own cold import'
 elseif(trim(mode)/='hot')then
  error stop 'unselected process mode'
 endif
 wp%max_iterations=64;wp%max_backtracking=24;wp%conductivity_implicit_mode=0;wp%conductivity_mean_method=1
 wp%compartment_balance_tolerance=1e-11_real64;wp%total_balance_tolerance=1e-11_real64
 wp%head_abs_tolerance=1e-13_real64;wp%head_rel_tolerance=1e-13_real64;wp%ponding_tolerance=1e-13_real64
 wp%min_step_duration=1e-12_real64
 hp%max_iterations=128;hp%max_bare_iterations=128;hp%relaxation=.5d0
 hp%soil%max_iterations=128;hp%soil%relaxation=.5d0
 f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.
 f%longwave_down=0;f%air_temperature=0
 f%rain=0;f%snow=0;f%evaporation=0;f%sublimation=0
 f%rain_temperature=10;f%rain_temperature_known=.true.
 f%bottom_conduction=0;f%bottom_conduction_known=.true.
 f%bottom_temperature=0;f%bottom_temperature_known=.false.
 allocate(f%soil_heat(n),f%soil_source_temperature(n),f%gas_source_temperature(n), &
  f%soil_heat_known(n),f%soil_source_known(n),f%gas_source_known(n))
 f%soil_heat_known=.true.;f%soil_source_known=.true.;f%gas_source_known=.true.
 f%soil_source_temperature=0;f%gas_source_temperature=-.02d0
 do step=first,last
  write(stem,'(a,i0)')'step',step
  call export_joint90(c,s,before,status);if(status/=FS87_OK)error stop 'before export'
  call save(trim(stem)//'-before.bin',before)
  call export_joint90_soil(c,s,after,status);if(status/=J90_OK)error stop 'soil before export'
  call save(trim(stem)//'-soil-before.bin',after)
  call inspect_joint90(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior,book=book90,combined=combined90,stocks=stock90)
  if(.not.ready.or.ice(1)<=0)error stop 'missing frozen top cell'
  write(*,*)'STEP',step,n,generation
  write(*,'(a,1x,a)')'SCENARIO',trim(scenario)
  call bits('RAIN_POND_EVAPORATION_RATES_CM_DAY',[rain(step),pond_evap(step)]);call bits('DT',[dt]);call bits('HEAD0',heads);call bits('REFERENCE0',refs);call bits('ICE0',ice)
  call bits('T0',t);call bits('THETA0',theta);call quads('GLOBAL_ORIGINS',origins);call quads('GLOBAL_EXTERIOR0',exterior)
  call quads('JOINT_BOOK0',book90);call quads('JOINT_EXTERIOR0',combined90);call quads('JOINT_STOCK0',stock90)
  actual_seconds=(real(time+dt,real128)-real(time,real128))*86400
  f%soil_heat=heats(step);f%shortwave=real(real(sw(step),real128)*actual_seconds,real64)
  f%longwave_down=real(310._real128*actual_seconds,real64)
  call bits('ATMOSPHERE_RATES_W_M2',[sw(step),310d0])
  call quads('ACTUAL_DURATION_SECONDS',[actual_seconds])
  call bits('ATMOSPHERE_FORCING',[f%shortwave,f%longwave_down,f%air_temperature])
  trial_calls=trial_calls+1;write(*,*)'ACTUAL90_JOINT_TRIAL_START',trial_calls,'BASELINE'
  call trial_joint90(c,s,dt,rain(step),pond_evap(step),f,wp,hp,trial,check_binding=trim(mode)=='hot'.and.step==2)
  call inspect_trial_joint90(trial,jo,candidate);o=jo%soil
  if(.not.jo%available.or.jo%status/=J90_OK)error stop 'joint candidate absent'
  write(*,*)'STATUS',o%status,o%water_status,o%packet_status,o%heat_status,o%heat_iterations,o%heat_evaluations
  write(*,*)'PARENT_DIAGNOSTIC',o%surface%status,o%surface%soil_status,o%surface%iterations
  if(.not.o%available.or.o%status/=FS87_OK)error stop 'bare cold coupled trial'
  call export_joint90(c,s,after,status);if(any(after/=before))error stop 'trial mutated committed state'
  if(trim(mode)=='hot'.and.step==1)then
   trial_calls=trial_calls+1;write(*,*)'ACTUAL90_JOINT_TRIAL_START',trial_calls,'POST_SOIL_LEAF_REFUSAL'
   call trial_joint90(c,s,dt,rain(step),pond_evap(step),f,wp,hp,badtrial,radiation=10d0)
   call inspect_trial_joint90(badtrial,jbad,refused)
   if(jbad%available.or.jbad%status/=J90_LEAF.or.jbad%leaf_status/=CL89_DOMAIN)error stop 'true late leaf refusal absent'
   if(.not.jbad%soil_trial_succeeded.or..not.jbad%leaf_trial_attempted.or.jbad%soil_status/=FS87_OK)error stop 'soil did not succeed before leaf refusal'
   if(jbad%leaf%produced.or.allocated(jbad%soil%native_root_rate))error stop 'partial joint candidate published'
   call export_joint90(c,refused,damaged,status);if(status==J90_OK)error stop 'rejected candidate observable'
   call commit_joint90(c,s,badtrial,status);if(status==J90_OK)error stop 'late leaf refusal committed soil'
   call export_joint90(c,s,after,status);if(any(after/=before))error stop 'late leaf refusal mutated full joint state'
   call save(trim(stem)//'-leaf-refusal-state.bin',after)
   write(*,*)'ACTUAL90_POST_SOIL_LEAF_REFUSAL',jbad%status,jbad%soil_status,jbad%leaf_status,merge(1,0,jbad%soil_trial_succeeded),merge(1,0,jbad%leaf_trial_attempted),merge(1,0,jbad%available)
   leaf_refusals=leaf_refusals+1
   trial_calls=trial_calls+1;write(*,*)'ACTUAL90_JOINT_TRIAL_START',trial_calls,'DIRECT_RETRY'
   call trial_joint90(c,s,dt,rain(step),pond_evap(step),f,wp,hp,retry)
   call inspect_trial_joint90(retry,jretry,pristine);if(.not.jretry%available)error stop 'joint direct retry refused'
   call export_joint90(c,pristine,direct,status);if(status/=J90_OK)error stop 'joint retry export'
   call export_joint90(c,candidate,accepted,status);if(status/=J90_OK.or.any(direct/=accepted))error stop 'joint direct retry changed complete image'
   call save(trim(stem)//'-direct-retry.bin',direct);exact_retries=exact_retries+1
   write(*,*)'ACTUAL90_EXACT_DIRECT_RETRY_AFTER_LEAF_REFUSAL',1
  endif
  call save(trim(stem)//'-leaf-request.bin',request_words(jo%leaf_request))
  call save(trim(stem)//'-leaf-result.bin',result_words(jo%leaf))
  call quads('JOINT_INCREMENT',jo%increment);call quads('JOINT_NATIVE_COMBINED_RESIDUAL',jo%combined_residual)
  call bits('WATER_HEAD1',o%water%head_end_cm);call bits('WATER_THETA1',o%water%theta_end)
  write(*,*)'ACTUAL_SAME_SOLVE_ROOT_POINT_BINDING_REFUSALS',o%same_solve_binding_refusals
  write(*,*)'ACTUAL_SAME_SOLVE_BINDING_STATUSES',o%binding_refusal_statuses
  call bits('ROOT_REQUEST_RATE',o%requested_root_rate)
  call bits('NATIVE_ROOT_PROVIDER_RATE',o%native_root_rate)
  call bits('ACTUAL_ROOT_SINK_MASS',o%water%root_sink_kg_m2)
  write(*,*)'ACTUAL_CLOSED81_85_COMBINED_REFUSALS',o%closed81_root_status,o%closed85_surface_status
  call bits('FACE',o%water%face_kg_m2);call bits('KMEAN',o%water%actual_kmean_cm_day);call bits('GRADIENT',o%water%actual_head_gradient)
  call quads('LOCAL_WATER',o%water%local_mass_kg_m2);call quads('NATIVE_LOCAL_WATER',o%water%native_local_mass_kg_m2)
  call quads('HYDRAULIC_THERMAL_INVENTORY_ERROR',o%hydraulic_thermal_inventory_error)
  call bits('CALORIC_T0',o%caloric%t0);call bits('CALORIC_T1',o%caloric%t1);call bits('CALORIC_SOLID',o%caloric%solid)
  call bits('CALORIC_M0',reshape(o%caloric%m0,[3*n]));call bits('CALORIC_M1',reshape(o%caloric%m1,[3*n]))
  call bits('CALORIC_FACE',reshape(o%caloric%face,[3*(n+1)]))
  call bits('CALORIC_SOURCE_IN',reshape(o%caloric%source_in,[3*n]));call bits('CALORIC_SOURCE_OUT',reshape(o%caloric%source_out,[3*n]))
  call bits('CALORIC_SOURCE_T',reshape(o%caloric%source_t,[3*n]));call bits('CALORIC_BOUNDARY_T',reshape(o%caloric%boundary_t,[6]))
  call bits('CALORIC_CONDUCTION',o%caloric%conduction);call bits('CALORIC_HEAT',o%caloric%heat)
  call bits('ACTUAL_SURFACE_MASS',[o%actual_surface%pond0_kg_m2,o%actual_surface%pond1_kg_m2, &
   o%actual_surface%rain_kg_m2,o%actual_surface%infiltration_kg_m2,o%actual_surface%bare_evaporation_kg_m2, &
   o%actual_surface%pond_evaporation_kg_m2,o%actual_surface%runoff_kg_m2])
  call bits('ACTUAL_SURFACE_NATIVE',[o%actual_surface%dt_day,o%actual_surface%pond0_cm,o%actual_surface%pond1_cm, &
   o%actual_surface%qtop_cm_day,o%actual_surface%rain_cm_day,o%actual_surface%pond_evaporation_cm_day,o%actual_surface%runoff_cm])
  call quads('ACTUAL_SURFACE_MASS_RESIDUAL',[o%actual_surface%surface_mass_residual_kg_m2])
  call bits('RAIN_TEMPERATURE',[f%rain_temperature])
  call bits('SKIN_T',[o%surface%surface_temperature_used])
  call quads('ATMOSPHERE_PARTS',o%surface%atmosphere_parts);call quads('ATMOSPHERE_HEAT',[o%surface%atmosphere])
  call quads('SKIN_CONTACT',[o%surface%contact]);call quads('SKIN_INTERFACE',[o%surface%contact_residual, &
   o%surface%atmosphere_residual,o%surface%skin_residual,o%surface%interface_error])
  call quads('GLOBAL_INCREMENT',[o%surface%exterior_increment,o%surface%water_increment,o%surface%gas_increment])
  do j=1,n
   write(*,*)'CELL',j
   call bits('U0',o%ledgers(j)%u0);call bits('U1',o%ledgers(j)%u1);call bits('NET',o%ledgers(j)%net_energy)
  enddo
  call commit_joint90(c,s,trial,status);if(status/=FS87_OK)error stop 'commit rejected'
  call export_joint90(c,s,accepted,status);if(status/=J90_OK)error stop 'joint accepted export'
  call save(trim(stem)//'-accepted.bin',accepted)
  call export_joint90_soil(c,s,after,status);if(status/=J90_OK)error stop 'soil accepted export'
  call save(trim(stem)//'-soil-accepted.bin',after)
  call commit_joint90(c,s,trial,status);if(status==FS87_OK)error stop 'stale commit accepted'
  call export_joint90(c,s,after,status);if(any(after/=accepted))error stop 'stale changed state'
  do j=1,4
   damaged=accepted
   if(j==1)at=5
   if(j==2)at=5+18+67*n
   if(j==3)at=size(damaged)
   if(j<=3)then
    damaged(at)=ieor(damaged(at),shiftl(1_int64,50))
   else
    ! Coherent checksum: generation>0 may not be relabelled as no leaf history.
    damaged(4:13)=0;damaged(size(damaged))=reseal_words90(damaged(:size(damaged)-1))
   endif
   write(arg,'(i0)')j;call save(trim(stem)//'-forged'//trim(arg)//'-request.bin',damaged)
   call import_joint90(c,damaged,s,status);if(status==FS87_OK)error stop 'forged frame accepted'
   call export_joint90(c,s,after,status);if(any(after/=accepted))error stop 'bad import mutated state'
  enddo
  call inspect_joint90(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior,book=book90,combined=combined90,stocks=stock90)
  call bits('HEAD1',heads);call bits('REFERENCE1',refs);call bits('ICE1',ice);call bits('T1',t);call bits('THETA1',theta)
  call bits('SURFACE_MASS',[surface%water%liquid,surface%water%ice,surface%water%temperature])
  write(*,*)'SURFACE_T_AVAILABLE',surface%temperature_available
  call quads('GLOBAL_EXTERIOR1',exterior);write(*,*)'STALE_AND_FORGED_REFUSALS',1,4
  call quads('JOINT_BOOK1',book90);call quads('JOINT_EXTERIOR1',combined90);call quads('JOINT_STOCK1',stock90)
 enddo
999 continue
 write(*,*)'ACTUAL90_PROCESS_COUNTS',trial_calls,leaf_refusals,exact_retries,last-first+1
 write(*,*)'BOUNDED90_JOINT_TRANSACTION_NO_WHOLE_CROP_OR_SWAP_CLAIM'
contains
 function request_words(q)result(w)
  type(cold_root_leaf89_request_t),intent(in)::q
  integer(int64),allocatable::w(:)
  integer(int64)::sizes(4)
  sizes=-1
  if(allocated(q%leaf%root_withdrawal))sizes(1)=size(q%leaf%root_withdrawal)
  if(allocated(q%leaf%soil_withdrawal))sizes(2)=size(q%leaf%soil_withdrawal)
  if(allocated(q%leaf%donor_temperature))sizes(3)=size(q%leaf%donor_temperature)
  if(allocated(q%donor_liquid_known))sizes(4)=size(q%donor_liquid_known)
  w=[REQUEST_MAGIC,1_int64,2_int64,0_int64, &
   int(merge(1,0,q%leaf%forcing_available),int64),int(merge(1,0,q%leaf%actual_water_owned),int64), &
   int(merge(1,0,q%leaf%donors_available),int64),int(merge(1,0,q%leaf%caloric_range_available),int64), &
   int(merge(1,0,q%leaf%dry_massless_warm_leaf_declared),int64),int(merge(1,0,q%leaf%other_heat_or_storage_active),int64), &
   int(merge(1,0,q%instantaneous_liquid_root_transport_declared),int64),sizes, &
   transfer([q%leaf%radiation,q%leaf%air_contact,q%leaf%air_temperature,q%leaf%transpiration,q%leaf%temperature_range,q%donor_temperature_range_C],[0_int64])]
  if(allocated(q%leaf%root_withdrawal))w=[w,transfer(q%leaf%root_withdrawal,[0_int64])]
  if(allocated(q%leaf%soil_withdrawal))w=[w,transfer(q%leaf%soil_withdrawal,[0_int64])]
  if(allocated(q%leaf%donor_temperature))w=[w,transfer(q%leaf%donor_temperature,[0_int64])]
  if(allocated(q%donor_liquid_known))w=[w,int(merge(1,0,q%donor_liquid_known),int64)]
  w(4)=size(w)-4
 end function
 function old_words(v)result(w)
  type(dry_canopy19_result_t),intent(in)::v
  integer(int64),allocatable::w(:)
  w=[int(v%status,int64),int(merge(1,0,v%produced),int64),int(merge(1,0,v%complete_for_declared_leaf),int64), &
   int(merge(1,0,v%whole_crop_energy_complete),int64),int(merge(1,0,v%full_swap_energy_complete),int64), &
   transfer([v%leaf_temperature,v%root_energy,v%air_energy,v%vapor_energy,v%mass_residual,v%energy_residual],[0_int64])]
 end function
 function result_words(v)result(w)
  type(cold_root_leaf89_result_t),intent(in)::v
  integer(int64),allocatable::w(:)
  w=[RESULT_MAGIC,1_int64,2_int64,18_int64,int(v%status,int64),int(v%parent_status,int64), &
   int(merge(1,0,v%produced),int64),int(merge(1,0,v%complete_for_declared_cold_root_warm_leaf),int64), &
   int(merge(1,0,v%legacy_warm_entry_reused),int64),int(merge(1,0,v%whole_crop_energy_complete),int64), &
   int(merge(1,0,v%full_swap_energy_complete),int64),old_words(v%leaf)]
 end function
 function reseal_words90(w)result(v)
  integer(int64),intent(in)::w(:)
  integer(int64)::v
  integer::i
  v=int(z'53354A4F494E5439',int64)
  do i=1,size(w)
   v=ieor(ishftc(v,7),w(i))
  enddo
 end function
 subroutine save(path,words)
  character(*),intent(in)::path
  integer(int64),intent(in)::words(:)
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new');write(unit)words;close(unit)
 end subroutine
 subroutine bits(label,values)
  character(*),intent(in)::label
  real(real64),intent(in)::values(:)
  write(*,'(a,*(1x,z16.16))')label,transfer(values,spread(0_int64,1,size(values)))
 end subroutine
 subroutine quads(label,values)
  character(*),intent(in)::label
  real(real128),intent(in)::values(:)
  write(*,'(a,*(1x,z16.16))')label,transfer(values,spread(0_int64,1,2*size(values)))
 end subroutine
end program
