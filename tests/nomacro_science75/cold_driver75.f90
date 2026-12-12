program cold_driver75
 use iso_fortran_env,only:real64,real128,int64
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_profile_gas_soil_energy62
 use mod_frozen_water_energy75
 implicit none
 type(soil_water_parameter_set_t)::geometry
 type(b110_default_mvg_parameters_t)::hydraulic
 type(b110_default_mvg_provider_t)::warm
 type(profile_gas62_parameters_t)::material
 type(profile_gas62_initial_t)::initial
 type(profile_gas62_forcing_t)::f,badf
 type(profile_gas62_numerics_t)::hp,badhp
 type(soil_water_numerical_config_t)::wp,badwp
 type(frozen_water75_context_t),target::c
 type(frozen_water75_state_t)::s,candidate,pristine,refused
 type(frozen_water75_trial_t)::trial,badtrial,retry
 type(frozen_water75_observation_t)::o,bado,ro
 real(real64),allocatable::coeff(:,:),heads(:),refs(:),ice(:),t(:),theta(:),v(:),k(:),cap(:),dk(:)
 real(real128),allocatable::cells(:,:),origins(:,:)
 real(real128)::exterior(3)
 real(real64),parameter::dt=1e-4_real64,heats(3)=[500d0,-200d0,300d0]
 real(real64)::time
 integer(int64)::generation
 integer(int64),allocatable::before(:),after(:),accepted(:),direct(:),damaged(:)
 integer::n,j,step,first,last,status,u,code,at
 logical::ready
 character(64),parameter::identity='7511751175117511751175117511751175117511751175117511751175117511'
 character(1024)::checkpoint
 character(16)::mode,arg,stem
 call get_command_argument(1,arg);read(arg,*)n
 call get_command_argument(2,mode);call get_command_argument(3,checkpoint)
 if(.not.any(n==[1,2]))error stop 'unselected cold column'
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
 call create_frozen_water75(geometry,hydraulic,material,initial,7d0,identity,c,status)
 write(*,*)'CONSTRUCTOR',status;if(status/=FW75_OK)error stop 'frozen context'
 call seed_frozen_water75(c,s,status);if(status/=FW75_OK)error stop 'frozen seed'
 first=1;last=3
 if(trim(mode)=='cold'.or.trim(mode)=='probe')then
  call get_command_argument(4,arg);read(arg,*)first;last=first
  call export_frozen_water75(c,s,before,status)
  open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old');read(u)before;close(u)
  call import_frozen_water75(c,before,s,status);if(status/=FW75_OK)error stop 'own cold import'
 elseif(trim(mode)/='hot')then
  error stop 'unselected process mode'
 endif
 wp%max_iterations=64;wp%max_backtracking=24;wp%conductivity_implicit_mode=0;wp%conductivity_mean_method=1
 wp%compartment_balance_tolerance=1e-11_real64;wp%total_balance_tolerance=1e-11_real64
 wp%head_abs_tolerance=1e-13_real64;wp%head_rel_tolerance=1e-13_real64;wp%ponding_tolerance=1e-13_real64
 wp%min_step_duration=1e-12_real64;hp%max_iterations=128;hp%relaxation=.5d0
 f%known=.true.;f%conductance_known=.true.;f%owner='DECLARED_THERMAL_CONTACTS_AND_LOCAL_DRY_GAS_VENTS75'
 f%boundary_t=-.02d0;f%boundary_known=.true.;f%boundary_heat=0;f%boundary_heat_known=.true.
 f%boundary_contact=0;f%boundary_contact_known=.false.
 allocate(f%source_t(2,n),f%source_known(2,n),f%conductance(n-1),f%heat(n),f%heat_known(n))
 f%source_t=-.02d0;f%source_known=.true.;f%conductance=2;f%heat_known=.true.
 do step=first,last
  write(stem,'(a,i0)')'step',step
  call export_frozen_water75(c,s,before,status);if(status/=FW75_OK)error stop 'before export'
  call save(trim(stem)//'-before.bin',before)
  call inspect_frozen_water75(c,s,ready,generation,time,heads,refs,ice,t,theta,cells,exterior,origins)
  if(.not.ready.or.any(ice<=0))error stop 'missing actual frozen state'
  write(*,*)'STEP',step,n,generation
  call bits('DT',[dt]);call bits('HEAD0',heads);call bits('REFERENCE0',refs);call bits('ICE0',ice)
  call bits('T0',t);call bits('THETA0',theta);call quads('ORIGINS',reshape(origins,[3*n]));call quads('CELL_EXTERIOR0',reshape(cells,[3*n]))
  f%heat=heats(step);f%boundary_t(1,1)=.1d0*step
  call trial_frozen_water75(c,s,dt,-.1d0*step,0d0,f,wp,hp,trial)
  call inspect_trial_frozen_water75(trial,o,candidate)
  write(*,*)'STATUS',o%status,o%water_status,o%packet_status,o%heat_status,o%heat_iterations,o%heat_evaluations
  if(.not.o%available.or.o%status/=FW75_OK)error stop 'cold coupled trial'
  call export_frozen_water75(c,s,after,status);if(any(after/=before))error stop 'trial mutated committed state'
  if((trim(mode)=='hot'.or.trim(mode)=='probe').and.step==2)then
   if(trim(mode)=='probe')then
    badwp=wp;badwp%max_iterations=1
    call trial_frozen_water75(c,s,dt,-.1d0*step,0d0,f,badwp,hp,badtrial)
    call inspect_trial_frozen_water75(badtrial,bado,refused)
    if(bado%available.or.bado%status/=FW75_WATER.or.bado%water_status==SW_SOLVE_CONVERGED)error stop 'one Newton refusal absent'
    call commit_frozen_water75(c,s,badtrial,status);if(status==FW75_OK)error stop 'inner water failure committed'
    call export_frozen_water75(c,s,after,status);if(any(after/=before))error stop 'inner water failure mutated state'
    write(*,*)'INTERNAL_ONE_NEWTON_REFUSAL',bado%status,bado%water_status
    if(n==2)then
     badhp=hp;badhp%max_iterations=1
     call trial_frozen_water75(c,s,dt,-.1d0*step,0d0,f,wp,badhp,badtrial)
     call inspect_trial_frozen_water75(badtrial,bado,refused)
     if(bado%available.or.bado%status/=FW75_HEAT.or.bado%water_status/=SW_SOLVE_CONVERGED.or. &
        bado%heat_status/=PG62_COUPLING.or.bado%heat_iterations/=1)error stop 'one heat iteration refusal absent'
     call commit_frozen_water75(c,s,badtrial,status);if(status==FW75_OK)error stop 'inner heat failure committed'
     call export_frozen_water75(c,s,after,status);if(any(after/=before))error stop 'inner heat failure mutated state'
     write(*,*)'INTERNAL_ONE_HEAT_ITERATION_REFUSAL',bado%status,bado%heat_status,bado%heat_iterations
    endif
   endif
   badf=f;badf%boundary_known(1,1)=.false.
   call trial_frozen_water75(c,s,dt,-.1d0*step,0d0,badf,wp,hp,badtrial)
   call inspect_trial_frozen_water75(badtrial,bado,refused)
   if(bado%available.or.bado%water_status/=SW_SOLVE_CONVERGED.or.bado%status/=FW75_HEAT)error stop 'late donor refusal absent'
   call commit_frozen_water75(c,s,badtrial,status);if(status==FW75_OK)error stop 'failed trial committed'
   call export_frozen_water75(c,s,after,status);if(any(after/=before))error stop 'late refusal mutated state'
   call trial_frozen_water75(c,s,dt,-.1d0*step,0d0,f,wp,hp,retry)
   call inspect_trial_frozen_water75(retry,ro,pristine);if(.not.ro%available)error stop 'retry refused'
   call export_frozen_water75(c,pristine,direct,status)
   call export_frozen_water75(c,candidate,accepted,status);if(any(direct/=accepted))error stop 'direct retry differs'
   write(*,*)'LATE_DONOR_REFUSAL_AND_DIRECT_RETRY',bado%status,bado%heat_status
  endif
  call bits('WATER_HEAD1',o%water%head_end_cm);call bits('FACE',o%water%face_kg_m2)
  call bits('KMEAN',o%water%actual_kmean_cm_day);call bits('GRADIENT',o%water%actual_head_gradient)
  call quads('LOCAL_WATER',o%water%local_mass_kg_m2);call quads('NATIVE_LOCAL_WATER',o%water%native_local_mass_kg_m2)
  call bits('CALORIC_T0',o%caloric%t0);call bits('CALORIC_T1',o%caloric%t1);call bits('CALORIC_SOLID',o%caloric%solid)
  call bits('CALORIC_M0',reshape(o%caloric%m0,[3*n]));call bits('CALORIC_M1',reshape(o%caloric%m1,[3*n]))
  call bits('CALORIC_FACE',reshape(o%caloric%face,[3*(n+1)]))
  call bits('CALORIC_SOURCE_IN',reshape(o%caloric%source_in,[3*n]));call bits('CALORIC_SOURCE_OUT',reshape(o%caloric%source_out,[3*n]))
  call bits('CALORIC_SOURCE_T',reshape(o%caloric%source_t,[3*n]));call bits('CALORIC_BOUNDARY_T',reshape(o%caloric%boundary_t,[6]))
  call bits('CALORIC_CONDUCTION',o%caloric%conduction);call bits('CALORIC_HEAT',o%caloric%heat)
  do j=1,n
   write(*,*)'CELL',j
   call bits('U0',o%ledgers(j)%u0);call bits('U1',o%ledgers(j)%u1);call bits('NET',o%ledgers(j)%net_energy)
  enddo
  call quads('RESIDUAL',o%cumulative_residual);call quads('ENERGY_EXTERIOR',[o%energy_exterior_increment])
  call commit_frozen_water75(c,s,trial,status);if(status/=FW75_OK)error stop 'commit rejected'
  call export_frozen_water75(c,s,accepted,status);call save(trim(stem)//'-accepted.bin',accepted)
  call commit_frozen_water75(c,s,trial,status);if(status==FW75_OK)error stop 'stale commit accepted'
  call export_frozen_water75(c,s,after,status);if(any(after/=accepted))error stop 'stale refusal changed state'
  do j=1,3
   damaged=accepted
   ! Explicit own frame fields, not unknown child word guesses.
   if(j==1)at=5
   if(j==2)at=5+1+66*n
   ! PG62 uses binary128 low/high pairs. Perturb the HIGH word so the
   ! gas-integral corruption exceeds ML; low-word noise can be admissible.
   if(j==3)at=size(damaged)
   damaged(at)=ieor(damaged(at),shiftl(1_int64,50))
   call import_frozen_water75(c,damaged,s,status);if(status==FW75_OK)error stop 'forged frame accepted'
   call export_frozen_water75(c,s,after,status);if(any(after/=accepted))error stop 'bad import mutated state'
  enddo
  call inspect_frozen_water75(c,s,ready,generation,time,heads,refs,ice,t,theta,cells,exterior,origins)
  call bits('HEAD1',heads);call bits('REFERENCE1',refs);call bits('ICE1',ice);call bits('T1',t);call bits('THETA1',theta)
  call quads('CELL_EXTERIOR1',reshape(cells,[3*n]));call quads('EXTERIOR1',exterior)
  write(*,*)'STALE_AND_FORGED_REFUSALS',1,3
 enddo
 write(*,*)'BOUNDED_COLD_REFERENCE_PG62_ONLY_GLOBAL_ENERGY_NOT_QUALIFIED'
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
