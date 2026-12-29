program ice_surface_driver80
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_profile_gas_soil_energy62
 use mod_surface_gas_energy63
 use mod_open_water_phase33,only:open_water33_state_t
 use mod_frozen_ice_surface_energy80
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
 type(frozen_ice80_context_t),target::c
 type(frozen_ice80_state_t)::s,candidate,pristine,refused
 type(frozen_ice80_trial_t)::trial,badtrial,retry
 type(frozen_ice80_observation_t)::o,bado,ro
 type(open_water33_state_t)::surface
 real(real64),allocatable::coeff(:,:),heads(:),refs(:),ice(:),t(:),theta(:),v(:),k(:),cap(:),dk(:)
 real(real128)::origins(3),exterior(3)
 real(real128)::actual_seconds
 real(real64),parameter::dt=1e-3_real64,heats(3)=[500d0,-200d0,300d0],sw(3)=[1d0,2d0,.5d0]
 real(real64)::time
 integer(int64)::generation
 integer(int64),allocatable::before(:),after(:),accepted(:),direct(:),damaged(:)
 integer::j,step,first,last,status,u,code,at
 logical::ready
 character(64),parameter::identity='8011801180118011801180118011801180118011801180118011801180118011'
 character(64),parameter::soil_id='8055805580558055805580558055805580558055805580558055805580558055'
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
 p%known=.true.;p%owner='DECLARED_PURE_ICE_ATMOSPHERE_FROZEN_REFERENCE80';p%soil=material
 p%surface_conductance=2;p%retention=0;p%albedo=.2d0;p%emissivity=.95d0
 p%sigma=5.670374419e-8_real64;p%air_contact_W_m2_K=5;p%seconds_per_time_unit=86400
 p%interior_conductance=spread(.02d0,1,n-1)
 p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100
 p%surface%tmin=-20;p%surface%tmax=20
 si%known=.true.;si%owner=p%owner;si%soil=initial
 si%surface%water%liquid=0;si%surface%water%ice=10;si%surface%water%temperature=-1
 si%surface%temperature_available=.true.
 call create_frozen_ice80(geometry,hydraulic,p,si,7d0,identity,soil_id,c,status)
 write(*,*)'CONSTRUCTOR',status;if(status/=FI80_OK)error stop 'pure ice context'
 call seed_frozen_ice80(c,s,status);if(status/=FI80_OK)error stop 'pure ice seed'
 first=1;last=3
 if(trim(mode)=='cold')then
  call get_command_argument(4,arg);read(arg,*)first;last=first
  call export_frozen_ice80(c,s,before,status)
  open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old');read(u)before;close(u)
  call import_frozen_ice80(c,before,s,status);if(status/=FI80_OK)error stop 'own cold import'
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
 f%bottom_conduction=0;f%bottom_conduction_known=.true.
 f%bottom_temperature=0;f%bottom_temperature_known=.false.
 allocate(f%soil_heat(n),f%soil_source_temperature(n),f%gas_source_temperature(n), &
  f%soil_heat_known(n),f%soil_source_known(n),f%gas_source_known(n))
 f%soil_heat_known=.true.;f%soil_source_known=.true.;f%gas_source_known=.true.
 f%soil_source_temperature=0;f%gas_source_temperature=-.02d0
 do step=first,last
  write(stem,'(a,i0)')'step',step
  call export_frozen_ice80(c,s,before,status);if(status/=FI80_OK)error stop 'before export'
  call save(trim(stem)//'-before.bin',before)
  call inspect_frozen_ice80(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior)
  if(.not.ready.or.ice(1)<=0)error stop 'missing frozen top cell'
  write(*,*)'STEP',step,n,generation
  write(*,'(a,1x,a)')'SCENARIO',trim(scenario)
  call bits('DT',[dt]);call bits('HEAD0',heads);call bits('REFERENCE0',refs);call bits('ICE0',ice)
  call bits('T0',t);call bits('THETA0',theta);
  call bits('SURFACE0',[surface%water%liquid,surface%water%ice,surface%water%temperature]);call quads('GLOBAL_ORIGINS',origins);call quads('GLOBAL_EXTERIOR0',exterior)
  actual_seconds=(real(time+dt,real128)-real(time,real128))*86400
  f%snow=.001d0;f%snow_temperature=-2;f%snow_temperature_known=.true.;f%sublimation=.00001d0
  call bits('SNOW_SOURCE',[f%snow,f%snow_temperature]);call bits('SUBLIMATION_MASS',[f%sublimation])
  f%soil_heat=heats(step);f%shortwave=real(real(sw(step),real128)*actual_seconds,real64)
  f%longwave_down=real(310._real128*actual_seconds,real64)
  call bits('ATMOSPHERE_RATES_W_M2',[sw(step),310d0])
  call quads('ACTUAL_DURATION_SECONDS',[actual_seconds])
  call bits('ATMOSPHERE_FORCING',[f%shortwave,f%longwave_down,f%air_temperature])
  call trial_frozen_ice80(c,s,dt,f,wp,hp,trial)
  call inspect_trial_frozen_ice80(trial,o,candidate)
  write(*,*)'STATUS',o%status,o%water_status,o%packet_status,o%heat_status,o%heat_iterations,o%heat_evaluations
  write(*,*)'PARENT_DIAGNOSTIC',o%surface%status,o%surface%soil_status,o%surface%iterations
  if(.not.o%available.or.o%status/=FI80_OK)error stop 'pure ice cold coupled trial'
  call export_frozen_ice80(c,s,after,status);if(any(after/=before))error stop 'trial mutated committed state'
  if(trim(mode)=='hot'.and.step==2)then
   ! Independent malformed mass-owner/rate probes never enter a physical solve.
   badf=f;badf%evaporation=.001d0
   call trial_frozen_ice80(c,s,dt,badf,wp,hp,badtrial)
   call inspect_trial_frozen_ice80(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FI80_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'duplicate evaporation owner accepted'
   call commit_frozen_ice80(c,s,badtrial,status);if(status==FI80_OK)error stop 'duplicate owner committed'
   call export_frozen_ice80(c,s,after,status);if(any(after/=before))error stop 'duplicate owner mutated state'
   call trial_frozen_ice80(c,s,-dt,f,wp,hp,badtrial)
   call inspect_trial_frozen_ice80(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FI80_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'negative duration accepted'
   call commit_frozen_ice80(c,s,badtrial,status);if(status==FI80_OK)error stop 'negative duration committed'
   call export_frozen_ice80(c,s,after,status);if(any(after/=before))error stop 'negative duration mutated state'
   call trial_frozen_ice80(c,s,ieee_value(dt,ieee_quiet_nan),f,wp,hp,badtrial)
   call inspect_trial_frozen_ice80(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FI80_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'nonfinite duration accepted'
   call commit_frozen_ice80(c,s,badtrial,status);if(status==FI80_OK)error stop 'nonfinite duration committed'
   call export_frozen_ice80(c,s,after,status);if(any(after/=before))error stop 'nonfinite duration mutated state'
   write(*,*)'UNSELECTED_EVAPORATION_NEGATIVE_NONFINITE_DURATION_REFUSALS',3
   badwp=wp;badwp%max_iterations=1
   call trial_frozen_ice80(c,s,dt,f,badwp,hp,badtrial)
   call inspect_trial_frozen_ice80(badtrial,bado,refused)
   write(*,*)'ACTUAL_ONE_NEWTON_OUTCOME',bado%status,bado%water_status,merge(1,0,bado%available)
   if(.not.bado%available)then
    if(bado%status/=FI80_WATER.or.bado%water_status==SW_SOLVE_CONVERGED)error stop 'unexpected single Newton outcome'
    call commit_frozen_ice80(c,s,badtrial,status);if(status==FI80_OK)error stop 'water refusal committed'
   endif
   call export_frozen_ice80(c,s,after,status);if(any(after/=before))error stop 'single Newton probe mutated state'
   badhp=hp;badhp%max_iterations=1
   call trial_frozen_ice80(c,s,dt,f,wp,badhp,badtrial)
   call inspect_trial_frozen_ice80(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FI80_HEAT.or.bado%water_status/=SW_SOLVE_CONVERGED)error stop 'outer heat refusal absent'
   call commit_frozen_ice80(c,s,badtrial,status);if(status==FI80_OK)error stop 'heat refusal committed'
   call export_frozen_ice80(c,s,after,status);if(any(after/=before))error stop 'heat refusal mutated state'
   write(*,*)'ACTUAL_OUTER_HEAT_REFUSAL',bado%status,bado%heat_status,bado%surface%iterations
   if(maxval(o%surface%active_soil%source_in(2,:))<=0)error stop 'no active incoming gas selected'
   badf=f;badf%gas_source_known=.false.
   call trial_frozen_ice80(c,s,dt,badf,wp,hp,badtrial)
   call inspect_trial_frozen_ice80(badtrial,bado,refused)
   if(bado%available.or.bado%water_status/=SW_SOLVE_CONVERGED.or.bado%status/=FI80_HEAT.or. &
    bado%surface%soil_status/=PG62_WATER)error stop 'late actual gas donor refusal absent'
   call commit_frozen_ice80(c,s,badtrial,status);if(status==FI80_OK)error stop 'gas refusal committed'
   call export_frozen_ice80(c,s,after,status);if(any(after/=before))error stop 'gas refusal mutated state'
   call trial_frozen_ice80(c,s,dt,f,wp,hp,retry)
   call inspect_trial_frozen_ice80(retry,ro,pristine);if(.not.ro%available)error stop 'direct retry refused'
   call export_frozen_ice80(c,pristine,direct,status)
   call export_frozen_ice80(c,candidate,accepted,status);if(any(direct/=accepted))error stop 'retry differs'
   write(*,*)'ACTIVE_GAS_DONOR_REFUSAL_AND_DIRECT_RETRY',bado%status,bado%heat_status,bado%surface%soil_status
  endif
  call bits('WATER_HEAD1',o%water%head_end_cm);call bits('WATER_THETA1',o%water%theta_end)
  call bits('FACE',o%water%face_kg_m2);call bits('KMEAN',o%water%actual_kmean_cm_day);call bits('GRADIENT',o%water%actual_head_gradient)
  call quads('LOCAL_WATER',o%water%local_mass_kg_m2);call quads('NATIVE_LOCAL_WATER',o%water%native_local_mass_kg_m2)
  call quads('HYDRAULIC_THERMAL_INVENTORY_ERROR',o%hydraulic_thermal_inventory_error)
  call bits('CALORIC_T0',o%caloric%t0);call bits('CALORIC_T1',o%caloric%t1);call bits('CALORIC_SOLID',o%caloric%solid)
  call bits('CALORIC_M0',reshape(o%caloric%m0,[3*n]));call bits('CALORIC_M1',reshape(o%caloric%m1,[3*n]))
  call bits('CALORIC_FACE',reshape(o%caloric%face,[3*(n+1)]))
  call bits('CALORIC_SOURCE_IN',reshape(o%caloric%source_in,[3*n]));call bits('CALORIC_SOURCE_OUT',reshape(o%caloric%source_out,[3*n]))
  call bits('CALORIC_SOURCE_T',reshape(o%caloric%source_t,[3*n]));call bits('CALORIC_BOUNDARY_T',reshape(o%caloric%boundary_t,[6]))
  call bits('CALORIC_CONDUCTION',o%caloric%conduction);call bits('CALORIC_HEAT',o%caloric%heat)
  call bits('ACTUAL_EVAPORATED_MASS',[-o%water%face_kg_m2(1)])
  call bits('SKIN_T',[o%surface%surface_temperature_used])
  call bits('PHASE_MIXED',[o%surface%phase%mixed%liquid,o%surface%phase%mixed%ice,o%surface%phase%mixed%temperature])
  call bits('PHASE_AFTER_SUBLIMATION',[o%surface%phase%after_sublimation%liquid, &
   o%surface%phase%after_sublimation%ice,o%surface%phase%after_sublimation%temperature])
  call bits('PHASE_HEATED',[o%surface%phase%heated%liquid,o%surface%phase%heated%ice,o%surface%phase%heated%temperature])
  call bits('PHASE_EXPORTS',[o%surface%phase%liquid_export,o%surface%phase%liquid_export_t, &
   o%surface%phase%vapor_export,o%surface%phase%vapor_export_t])
  call bits('PHASE_RESIDUALS',[o%surface%phase%full_mass_residual,o%surface%phase%full_energy_residual])
  call bits('SURFACE_STAGE_HEAT',[o%surface%active_surface%heat,o%surface%phase%allocated_sublimation_heat, &
   o%surface%phase%remaining_heat])
  call quads('ATMOSPHERE_PARTS',o%surface%atmosphere_parts);call quads('ATMOSPHERE_HEAT',[o%surface%atmosphere])
  call quads('SKIN_CONTACT',[o%surface%contact]);call quads('SKIN_INTERFACE',[o%surface%contact_residual, &
   o%surface%atmosphere_residual,o%surface%skin_residual,o%surface%interface_error])
  call quads('GLOBAL_INCREMENT',[o%surface%exterior_increment,o%surface%water_increment,o%surface%gas_increment])
  do j=1,n
   write(*,*)'CELL',j
   call bits('U0',o%ledgers(j)%u0);call bits('U1',o%ledgers(j)%u1);call bits('NET',o%ledgers(j)%net_energy)
  enddo
  call commit_frozen_ice80(c,s,trial,status);if(status/=FI80_OK)error stop 'commit rejected'
  call export_frozen_ice80(c,s,accepted,status);call save(trim(stem)//'-accepted.bin',accepted)
  call commit_frozen_ice80(c,s,trial,status);if(status==FI80_OK)error stop 'stale commit accepted'
  call export_frozen_ice80(c,s,after,status);if(any(after/=accepted))error stop 'stale changed state'
  do j=1,3
   damaged=accepted
   if(j==1)at=5
   if(j==2)at=5+14+67*n
   if(j==3)at=size(damaged)
   damaged(at)=ieor(damaged(at),shiftl(1_int64,50))
   call import_frozen_ice80(c,damaged,s,status);if(status==FI80_OK)error stop 'forged frame accepted'
   call export_frozen_ice80(c,s,after,status);if(any(after/=accepted))error stop 'bad import mutated state'
  enddo
  call inspect_frozen_ice80(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior)
  call bits('HEAD1',heads);call bits('REFERENCE1',refs);call bits('ICE1',ice);call bits('T1',t);call bits('THETA1',theta)
  call bits('SURFACE_MASS',[surface%water%liquid,surface%water%ice,surface%water%temperature])
  write(*,*)'SURFACE_T_AVAILABLE',surface%temperature_available
  call quads('GLOBAL_EXTERIOR1',exterior);write(*,*)'STALE_AND_FORGED_REFUSALS',1,3
 enddo
contains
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
