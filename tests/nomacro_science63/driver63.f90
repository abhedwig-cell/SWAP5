program driver63
use iso_fortran_env,only:real64,real128,int64
use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
use mod_phase_energy13
use mod_soil_phase_inventory_binding56
use mod_closed_soil_freezing57
use mod_pure_water_phase31
use mod_open_water_phase33
use mod_profile_gas_soil_energy62
use mod_surface_gas_energy63
implicit none
type(surface_gas63_parameters_t)::p,badp
type(surface_gas63_initial_t)::initial,badi
type(surface_gas63_context_t)::c,badc,foreign
type(surface_gas63_state_t)::s,direct,candidate
type(surface_gas63_interval_t)::interval,badinterval
type(surface_gas63_water_t)::water,badwater
type(surface_gas63_forcing_t)::f,badf
type(surface_gas63_numerics_t)::policy,badpolicy
type(surface_gas63_trial_t)::control,trial
type(surface_gas63_observation_t)::obs
type(open_water33_state_t)::surface
integer(int64),allocatable::before(:),after(:),reference(:),words(:),damaged(:)
integer(int64)::generation
real(real64)::times(5),clock
real(real64),allocatable::forcing(:,:),t(:),mass(:),theta(:)
real(real128)::origins(3),exterior(3)
integer::n,u,i,j,k,status,rc,start,logunit,middle
logical::ready,selected
character(2048)::path,sequence,mode,checkpoint
character(128)::header,stem,negative
character(64)::identity,soil_id
call get_command_argument(1,path);call get_command_argument(2,sequence)
call get_command_argument(3,mode);call get_command_argument(4,checkpoint)
open(newunit=u,file=trim(path),status='old');read(u,'(a)')header
if(trim(header)/='SG63_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_V1')error stop 'unknown actual model'
read(u,*)n;if(n<1.or.n>256)error stop 'unknown actual grid'
read(u,'(a)')identity;read(u,'(a)')soil_id
allocate(p%soil%material(n),p%interior_conductance(n-1),initial%soil%temperature(n),initial%soil%water(n),initial%soil%theta(n))
allocate(forcing(6*n+11,5),water%interior_face(n-1),water%source_in(n),water%source_out(n))
allocate(f%soil_heat(n),f%soil_source_temperature(n),f%gas_source_temperature(n),f%soil_heat_known(n),f%soil_source_known(n),f%gas_source_known(n))
read(u,*)p%known,p%surface_conductance,p%retention,p%albedo,p%emissivity,p%sigma,p%air_contact_W_m2_K,p%seconds_per_time_unit
p%owner='EXPLICIT_COMPLETE_SURFACE_SOIL_GAS63';p%soil%known=.true.;p%soil%owner=p%owner
read(u,*)p%interior_conductance
do j=1,n
 p%soil%material(j)%soil%known=.true.;p%soil%material(j)%soil%owner=p%owner
 read(u,*)p%soil%material(j)%soil%theta_r,p%soil%material(j)%soil%theta_s,p%soil%material(j)%soil%alpha, &
  p%soil%material(j)%soil%n,p%soil%material(j)%soil%m,p%soil%material(j)%soil%psi0,p%soil%material(j)%soil%rho, &
  p%soil%material(j)%soil%dz,p%soil%material(j)%soil%tm,p%soil%material(j)%soil%g,p%soil%material(j)%soil%latent, &
  p%soil%material(j)%soil%water_cp,p%soil%material(j)%soil%ice_cp,p%soil%material(j)%soil%background_capacity, &
  p%soil%material(j)%soil%tmin,p%soil%material(j)%soil%tmax,p%soil%material(j)%gas_density,p%soil%material(j)%gas_cp, &
  p%soil%material(j)%saturated_reference_known,p%soil%material(j)%saturated_reference
enddo
read(u,*)p%surface%available,p%surface%ice_cp,p%surface%tmin,p%surface%tmax;p%surface%owner=p%owner
initial%known=.true.;initial%owner=p%owner;initial%soil%known=.true.;initial%soil%owner=p%owner
read(u,*)initial%soil%time;read(u,*)initial%soil%temperature;read(u,*)initial%soil%water;read(u,*)initial%soil%theta
read(u,*)initial%surface%temperature_available,initial%surface%water%liquid,initial%surface%water%ice,initial%surface%water%temperature
read(u,*)policy%max_iterations,policy%max_bare_iterations,policy%relaxation,policy%soil%max_iterations,policy%soil%relaxation;close(u)
call create_surface_gas63(p,initial,identity,soil_id,c,status);if(status/=0)error stop 'real parent constructor refused'
call seed_surface_gas63(c,s,status);if(status/=0)error stop 'real parent seed refused'
call seed_surface_gas63(c,s,status);if(status/=SG63_STATE)error stop 'real state reseeded'
call create_surface_gas63(p,initial,repeat('e',64),soil_id,foreign,status);if(status/=0)error stop 'foreign context setup refused'
open(newunit=u,file=trim(sequence),status='old');read(u,*)times
do i=1,5
 read(u,*)forcing(:,i)
enddo
close(u);start=1
if(trim(mode)=='cold')then
 allocate(words(surface_gas63_words(c)));open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted');read(u)words;close(u)
 call import_surface_gas63(c,words,s,status);if(status/=0)error stop 'complete own cold import refused'
 start=3
elseif(trim(mode)/='hot')then
 error stop 'invalid continuation mode'
endif
open(newunit=logunit,file='witness.txt',status='replace')
call export_surface_gas63(c,s,before,status);if(status/=0)error stop 'initial full frame refused'
call save_words('initial.bin',before)
do j=1,10
 badp=p;badi=initial
 select case(j)
 case(1);badp%known=.false.
 case(2);badp%retention=1.1d0
 case(3);badp%soil%material(1)%soil%water_cp=4181
 case(4);badp%surface%ice_cp=p%surface%ice_cp+1
 case(5);badp%soil%material(n)%gas_density=-1
 case(6);badp%soil%material(n)%soil%expansion_active=.true.
 case(7);badp%soil%material(n)%soil%known=.false.
 case(8);badi%soil%theta(n)=p%soil%material(n)%soil%theta_s+.01d0
 case(9);badi%known=.false.
 case(10);badp%interior_conductance=[badp%interior_conductance,0d0]
 end select
 call create_surface_gas63(badp,badi,identity,soil_id,badc,status)
 if(status==0)error stop 'invalid physical constructor accepted'
 write(logunit,*)'FACTORY_REFUSAL63',j,status
enddo
call export_surface_gas63(c,s,after,status);if(status/=0.or.any(before/=after))error stop 'constructor controls mutated accepted state'
call save_words('after-constructor-controls.bin',after)
do i=start,5
 write(stem,'(a,i0)')'step-',i
 call inspect_surface_gas63(c,s,ready,generation,clock,surface,t,mass,theta,origins,exterior)
 if(.not.ready)error stop 'invalid actual before state'
 interval%ready=.true.;interval%context=identity;interval%generation=generation+1;interval%t0=clock;interval%t1=times(i)
 water%known=.true.;water%liquid_only_known=.true.;water%owner='EXPLICIT_PRESCRIBED_WATER63'
 water%interior_face=forcing(1:n-1,i);water%bottom_face=forcing(n,i)
 water%source_in=forcing(n+1:2*n,i);water%source_out=forcing(2*n+1:3*n,i)
 f%known=.true.;f%owner='EXPLICIT_ALL_HEAT_WATER_GAS_DONORS63'
 f%soil_heat=forcing(3*n+1:4*n,i);f%soil_source_temperature=forcing(4*n+1:5*n,i);f%gas_source_temperature=forcing(5*n+1:6*n,i)
 f%bottom_temperature=forcing(6*n+1,i);f%bottom_conduction=forcing(6*n+2,i)
 f%shortwave=forcing(6*n+3,i);f%longwave_down=forcing(6*n+4,i);f%air_temperature=forcing(6*n+5,i)
 f%rain=forcing(6*n+6,i);f%snow=forcing(6*n+7,i);f%rain_temperature=forcing(6*n+8,i);f%snow_temperature=forcing(6*n+9,i)
 f%sublimation=forcing(6*n+10,i);f%evaporation=forcing(6*n+11,i)
 f%soil_heat_known=.true.;f%soil_source_known=.true.;f%gas_source_known=.true.;f%bottom_temperature_known=.true.;f%bottom_conduction_known=.true.
 f%atmosphere_known=.true.;f%rain_temperature_known=.true.;f%snow_temperature_known=.true.
 call export_surface_gas63(c,s,before,status);if(status/=0)error stop 'actual before native unavailable'
 call save_words(trim(stem)//'-before.bin',before)
 call trial_surface_gas63(c,s,interval,water,f,policy,control)
 call inspect_trial_surface_gas63(control,obs,direct);call save_observation(trim(stem)//'-direct-observation.txt',obs)
 write(*,*)'ACTUAL_DIRECT63',n,i,obs%status,obs%soil_status,obs%soil_cell_status
 if(.not.obs%available.or.obs%status/=0)error stop 'real direct complete thermal trial refused'
 call save_actual(trim(stem)//'-direct',control,obs)
 call export_surface_gas63(c,direct,reference,status);if(status/=0)error stop 'actual direct native refused'
 call save_words(trim(stem)//'-direct.bin',reference)
 call export_surface_gas63(c,s,after,status);if(status/=0.or.any(before/=after))error stop 'direct trial mutated full accepted state'
 if(any(obs%active_soil%source_in(2,:)>0))then
  badf=f;badf%gas_source_known=.false.;call trial_surface_gas63(c,s,interval,water,badf,policy,trial)
  call inspect_trial_surface_gas63(trial,obs,candidate);write(negative,'(a,i0)')'unknown-gas-step-',i
  call refused(trim(negative),trial,obs,candidate)
 endif
 if(i==2.or.i==3)then
  do j=1,18
   if(j==17.and.n==1)cycle
   if(j==18.and.n<3)cycle
   badinterval=interval;badwater=water;badf=f;badpolicy=policy
   select case(j)
   case(1);badf%known=.false.
   case(2);badwater%liquid_only_known=.false.
   case(3);badf%atmosphere_known(1)=.false.
   case(4);badf%soil_source_known(n)=.false.
   case(5);badf%soil_heat_known(n)=.false.
   case(6);badf%bottom_conduction_known=.false.
   case(7);badinterval%context=repeat('0',64)
   case(8);badinterval%generation=interval%generation+1
   case(9);badf%soil_heat(n)=1d8
   case(10);badpolicy%max_iterations=1
   case(11);badwater%source_in(n)=-1
   case(12);badpolicy%relaxation=0
   case(13);badwater%source_in=water%source_in(:n-1)
   case(14);badf%gas_source_temperature=f%gas_source_temperature(:n-1)
   case(15);deallocate(badf%soil_heat)
   case(16);badf%soil_source_temperature(n)=ieee_value(0d0,ieee_quiet_nan)
   case(17);badpolicy%soil%max_iterations=1
   case(18);middle=(n+1)/2;badf%soil_heat(middle)=1d8
   end select
   call trial_surface_gas63(c,s,badinterval,badwater,badf,badpolicy,trial)
   call inspect_trial_surface_gas63(trial,obs,candidate)
   write(negative,'(a,i0,a,i0)')'step-',i,'-refusal-',j
   call refused(trim(negative),trial,obs,candidate)
   if(j==9.or.j==18)then
    k=n;if(j==18)k=middle
    if(obs%status/=SG63_SOIL.or.obs%soil_calls/=1)error stop 'late actual soil refusal not real'
    if(any(obs%soil_cell_status(:k-1)/=PG62_OK).or.obs%soil_cell_status(k)==PG62_OK)error stop 'late actual cell statuses not real'
    if(i==2.and.(obs%phase_status/=OW33_OK.or.obs%phase_stages/=4))error stop 'late refusal did not follow actual surface stages'
    if(i==3.and.obs%phase_calls/=0)error stop 'bare late refusal called surface phase'
   endif
   if(j==10)then
    if(obs%status/=SG63_COUPLING.or.obs%soil_status/=PG62_OK.or.obs%iterations/=1)error stop 'strict outer refusal not real'
    if(obs%interface_error<=real(PE_ENERGY_LIMIT,real128)/64)error stop 'strict outer was converged'
   endif
   if(j==17)then
    if(obs%status/=SG63_SOIL.or.obs%soil_status/=PG62_COUPLING)error stop 'strict child refusal not real'
   endif
  enddo
 endif
 if(i==2)then
  do j=1,26
   damaged=before
   select case(j)
   case(1);damaged(1)=0
   case(2);damaged(2)=7
   case(3);damaged(3)=0
   case(4);damaged(4:11)=0
   case(5);damaged(12)=ieor(damaged(12),1_int64)
   case(6);damaged(14)=ieor(damaged(14),1_int64)
   case(7);damaged(16)=ieor(damaged(16),1_int64)
   case(8);damaged(18:19)=transfer(1e9_real128,damaged(18:19))
   case(9);damaged(20:21)=transfer(1._real128,damaged(20:21))
   case(10);damaged(22:23)=transfer(1._real128,damaged(22:23))
   case(11);damaged(24)=7
   case(12);damaged(25)=transfer(-1d0,damaged(25))
   case(13);damaged(26)=transfer(-1d0,damaged(26))
   case(14);damaged(27)=transfer(ieee_value(0d0,ieee_quiet_nan),damaged(27))
   case(15);damaged(24)=0
   case(16);damaged(28)=0
   case(17);damaged(29)=7
   case(18);damaged(30)=0
   case(19);damaged(31)=0
   case(20);damaged(33:40)=0
   case(21);damaged(41)=ieor(damaged(41),1_int64)
   case(22);damaged(51:52)=transfer(1._real128,damaged(51:52))
   case(23);damaged(55+9*(n-1))=transfer(p%soil%material(n)%soil%theta_s+.01d0,damaged(55+9*(n-1)))
   case(24);damaged=before(:size(before)-1)
   case(25);damaged=[before,0_int64]
   end select
   if(j==26)then
    call import_surface_gas63(foreign,damaged,s,status)
   else
    call import_surface_gas63(c,damaged,s,status)
   endif
   if(status/=SG63_NATIVE)error stop 'invalid complete native accepted'
   write(negative,'(a,i0)')'native-refusal-',j;call save_words(trim(negative)//'-attempt.bin',damaged)
   call export_surface_gas63(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'invalid native partially published'
   call save_words(trim(negative)//'-after.bin',after);write(logunit,*)'NATIVE_REFUSAL63',j,status
  enddo
 endif
 if(i==3)then
  do j=1,3
   damaged=before
   if(j==1)damaged(24)=1
   if(j==2)damaged(27)=transfer(1d0,damaged(27))
   if(j==3)damaged(22:23)=transfer(1._real128,damaged(22:23))
   call import_surface_gas63(c,damaged,s,status);if(status/=SG63_NATIVE)error stop 'invalid bare complete native accepted'
   write(negative,'(a,i0)')'bare-native-refusal-',j;call save_words(trim(negative)//'-attempt.bin',damaged)
   call export_surface_gas63(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'bare invalid native partially published'
   call save_words(trim(negative)//'-after.bin',after);write(logunit,*)'BARE_NATIVE_REFUSAL63',j,status
  enddo
 endif
 call trial_surface_gas63(c,s,interval,water,f,policy,trial)
 call inspect_trial_surface_gas63(trial,obs,candidate);if(.not.obs%available.or.obs%status/=0)error stop 'valid immediate retry refused'
 call save_observation(trim(stem)//'-observation.txt',obs);call save_actual(trim(stem),trial,obs)
 call export_surface_gas63(c,s,after,status);if(status/=0.or.any(before/=after))error stop 'retry trial mutated full state'
 call save_words(trim(stem)//'-after-trial.bin',after)
 call export_surface_gas63(c,candidate,words,status);if(status/=0.or.any(words/=reference))error stop 'immediate retry differed from direct'
 call save_words(trim(stem)//'-candidate.bin',words);call save_words(trim(stem)//'-profile62-native.bin',words(28:))
 call commit_surface_gas63(c,s,trial,status);if(status/=0)error stop 'valid atomic commit refused'
 call export_surface_gas63(c,s,after,status);if(status/=0.or.any(after/=words))error stop 'atomic parent commit differed'
 call save_words(trim(stem)//'-committed.bin',after)
 call commit_surface_gas63(c,s,trial,status);if(status/=SG63_STATE)error stop 'stale commit accepted'
 call export_surface_gas63(c,s,after,status);if(status/=0.or.any(after/=words))error stop 'stale commit changed full state'
 call save_words(trim(stem)//'-after-stale.bin',after)
 write(logunit,*)'ACCEPTED63',i,obs%iterations,obs%soil_cell_calls,obs%soil_root_evaluations
 if(i==2)call save_words('checkpoint.bin',words)
enddo
call save_words('final.bin',words);close(logunit)
contains
subroutine refused(name,parent,v,candidate_state)
 character(*),intent(in)::name
 type(surface_gas63_trial_t),intent(in)::parent
 type(surface_gas63_observation_t),intent(in)::v
 type(surface_gas63_state_t),intent(in)::candidate_state
 type(profile_gas62_trial_t)::child
 integer::code,unit
 call save_observation(trim(name)//'-observation.txt',v)
 if(v%available.or.v%status==0.or.v%soil_binding%ledger%admissible.or.v%phase%mix_ledger%admissible)error stop 'refused parent exposed candidate/ledger'
 call observe_surface_gas63_child(parent,child,code);if(code==SG63_OK)error stop 'refused parent exposed actual child trial'
 call export_surface_gas63(c,candidate_state,words,code)
 if(code==0.or.allocated(words))error stop 'refused parent exported candidate'
 open(newunit=unit,file=trim(name)//'-candidate-unavailable.txt',status='replace');write(unit,*)code,allocated(words);close(unit)
 call commit_surface_gas63(c,s,parent,code);if(code==0)error stop 'refused parent committed'
 call export_surface_gas63(c,s,after,code);if(code/=0.or.any(after/=before))error stop 'refusal mutated accepted parent/child state'
 call save_words(trim(name)//'-after.bin',after)
 write(logunit,*)'ACTUAL_REFUSAL63',trim(name),v%status,v%soil_status,v%soil_cell_status,v%soil_cell_calls,v%soil_root_evaluations
 flush(logunit)
end subroutine
subroutine save_observation(name,v)
 character(*),intent(in)::name
 type(surface_gas63_observation_t),intent(in)::v
 integer::unit
 open(newunit=unit,file=name,status='replace')
 write(unit,*)'SG63_ACTUAL_OBSERVATION_V1'
 write(unit,*)v%status,v%available,v%bare,v%liquid_donor_known
 write(unit,*)v%iterations,v%phase_calls,v%soil_calls,v%soil_cell_calls,v%soil_root_evaluations, &
  v%phase_status,v%phase_stages,v%soil_status,v%soil_iterations,v%soil_cell_status,v%parent_status, &
  v%bare_evaluations,v%atmosphere_queries,v%caloric_queries
 write(unit,'(*(es27.18e3,1x))')v%surface_temperature_used,v%liquid_face,v%liquid_donor_temperature
 write(unit,'(*(es46.36e4,1x))')v%contact,v%atmosphere,v%atmosphere_parts,v%interface_error, &
  v%contact_residual,v%atmosphere_residual,v%skin_residual,v%heat_rounding,v%energy_residual,v%mass_residual, &
  v%gas_residual,v%exterior_increment,v%water_increment,v%gas_increment
 close(unit)
end subroutine
subroutine save_actual(stem,parent,v)
 character(*),intent(in)::stem
 type(surface_gas63_trial_t),intent(in)::parent
 type(surface_gas63_observation_t),intent(in)::v
 type(profile_gas62_trial_t)::child
 type(profile_gas62_state_t)::child_candidate
 integer::code,unit
 call observe_surface_gas63_child(parent,child,code);if(code/=SG63_OK)error stop 'actual winning child unavailable'
 call observe_child(trim(stem)//'-soil',child,child_candidate)
 call emit_request(trim(stem)//'-parent-soil-request.txt',v%soil_request)
 call emit(trim(stem)//'-parent-soil-ledger.txt',v%soil_binding%ledger)
 call save_forcing(trim(stem)//'-active-soil-forcing.txt',v%active_soil)
 if(.not.v%bare)then
  call emit_request(trim(stem)//'-mix-request.txt',v%phase%mix_request);call emit(trim(stem)//'-mix-ledger.txt',v%phase%mix_ledger)
  call emit_request(trim(stem)//'-sublimation-request.txt',v%phase%sublimation_request);call emit(trim(stem)//'-sublimation-ledger.txt',v%phase%sublimation_ledger)
  call emit_request(trim(stem)//'-drain-request.txt',v%phase%drain_request);call emit(trim(stem)//'-drain-ledger.txt',v%phase%drain_ledger)
  call emit(trim(stem)//'-thermal-ledger.txt',v%phase%thermal_inverse%ledger)
  open(newunit=unit,file=trim(stem)//'-phase-actual-interface.txt',status='replace')
  write(unit,*)v%phase%status,v%phase%completed_stages,v%phase%candidate_available,v%phase%export_available
  write(unit,'(4es27.18e3)')surface%water%liquid,surface%water%ice,surface%water%temperature,v%active_surface%heat
  write(unit,'(4es27.18e3)')v%phase%mixed%liquid,v%phase%mixed%ice,v%phase%mixed%temperature,v%phase%allocated_sublimation_heat
  write(unit,'(4es27.18e3)')v%phase%after_sublimation%liquid,v%phase%after_sublimation%ice,v%phase%after_sublimation%temperature,v%phase%remaining_heat
  write(unit,'(4es27.18e3)')v%phase%heated%liquid,v%phase%heated%ice,v%phase%heated%temperature,v%phase%liquid_export
  write(unit,'(4es27.18e3)')v%phase%liquid_export_t,v%phase%vapor_export,v%phase%vapor_export_t,v%phase%full_energy_residual
  write(unit,'(3es27.18e3,1x,l2)')v%phase%candidate%water%liquid,v%phase%candidate%water%ice,v%phase%candidate%water%temperature,v%phase%candidate%temperature_available
  close(unit)
 endif
end subroutine
subroutine save_forcing(name,f)
 character(*),intent(in)::name
 type(profile_gas62_forcing_t),intent(in)::f
 integer::unit
 open(newunit=unit,file=name,status='replace')
 write(unit,*)'ACTUAL_PRESCRIBED_WATER_LOCAL_GAS_PROFILE_FORCING63_V1'
 write(unit,*)n,f%known,f%conductance_known,f%generation
 write(unit,'(a)')f%context;write(unit,'(a)')f%owner
 write(unit,'(*(es27.18e3,1x))')f%t0,f%t1
 write(unit,'(*(es27.18e3,1x))')f%water0,f%water1,f%theta0,f%theta1
 write(unit,'(*(es27.18e3,1x))')f%face
 write(unit,'(*(es27.18e3,1x))')f%source_in,f%source_out,f%source_t
 write(unit,*)f%source_known
 write(unit,'(*(es27.18e3,1x))')f%boundary_t
 write(unit,*)f%boundary_known
 write(unit,'(*(es27.18e3,1x))')f%conductance
 write(unit,'(*(es27.18e3,1x))')f%heat;write(unit,*)f%heat_known
 write(unit,'(*(es27.18e3,1x))')f%boundary_heat,f%boundary_contact,f%boundary_contact_t
 write(unit,*)f%boundary_heat_known,f%boundary_contact_known
 close(unit)
end subroutine
subroutine observe_child(stem,parent,candidate)
 character(*),intent(in)::stem
 type(profile_gas62_trial_t),intent(in)::parent
 type(profile_gas62_state_t),intent(out)::candidate
 type(phase_energy13_request_t)::request
 type(soil_phase_binding56_result_t)::binding
 type(phase_energy13_request_t),allocatable::leaf(:)
 type(phase_energy13_result_t),allocatable::ledger(:)
 integer,allocatable::cell_status(:),root_calls(:)
 real(real64),allocatable::used_t(:),used_q(:),final_q(:)
 real(real128)::err,res(3),ex
 integer::status,iterations,attempts,evaluations,unit,j
 logical::available
 character(256)::name
 call inspect_trial_profile_gas62(parent,status,available,iterations,attempts,evaluations,cell_status,root_calls, &
  err,res,ex,used_t,used_q,final_q,candidate,request,binding,leaf,ledger)
 open(newunit=unit,file=trim(stem)//'-observation.txt',status='replace')
 write(unit,*)'PG62_ACTUAL_TRIAL_V1'
 write(unit,*)status,available,iterations,attempts,evaluations
 write(unit,*)size(cell_status),cell_status
 write(unit,*)size(root_calls),root_calls
 write(unit,'(5es46.36e4)')err,res,ex
 write(unit,*)size(used_t);write(unit,'(*(es27.18e3,1x))')used_t
 write(unit,*)size(used_q);write(unit,'(*(es27.18e3,1x))')used_q
 write(unit,*)size(final_q);write(unit,'(*(es27.18e3,1x))')final_q
 close(unit)
 if(.not.available)return
 if(size(leaf)/=n.or.size(ledger)/=n.or..not.binding%admissible)error stop 'actual winning leaf packets unavailable'
 call emit_request(trim(stem)//'-request.txt',request);call emit(trim(stem)//'-ledger.txt',binding%ledger)
 do j=1,n
  write(name,'(a,a,i0)')trim(stem),'-leaf-',j
  call emit_request(trim(name)//'-request.txt',leaf(j));call emit(trim(name)//'-ledger.txt',ledger(j))
 enddo
end subroutine
subroutine save_words(path,words)
character(*),intent(in)::path
integer(int64),intent(in)::words(:)
integer::u
open(newunit=u,file=path,status='replace',access='stream',form='unformatted');write(u)words;close(u)
end subroutine
subroutine save_water(path,h,b,v)
character(*),intent(in)::path
type(hydraulic_inventory56_t),intent(in)::h
type(soil_phase_observation56_t),intent(in)::b
type(soil_phase_binding56_result_t),intent(in)::v
integer::u
open(newunit=u,file=path,status='replace')
write(u,*)h%ready,h%ports_known,b%ready,b%partition_known,h%water_convention
write(u,'(a)')h%context
write(u,'(a)')b%context
write(u,'(a)')h%owner
write(u,'(a)')b%owner
write(u,*)h%generation,b%generation
write(u,'(4es27.18e3)')h%t0,h%t1,b%t0,b%t1
write(u,'(*(es27.18e3,1x))')h%water0,h%water1,h%face,h%source_in,h%source_out
write(u,*)v%status,v%parent_status,v%admissible
write(u,'(3es46.36e4)')v%maximum_binding_residual,v%maximum_port_residual,v%maximum_hydraulic_residual
close(u)
end subroutine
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
