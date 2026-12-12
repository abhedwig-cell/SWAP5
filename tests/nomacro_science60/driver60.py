"""Actual public surface/frozen-column trial, all staged ledgers and full native."""
from tests.nomacro_science57.driver57 import source as old_helper_source
def source():
 helpers=old_helper_source().split('\ncontains\n',1)[1]
 return r"""program driver60
use iso_fortran_env,only:real64,real128,int64
use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
use mod_phase_energy13
use mod_soil_phase_inventory_binding56
use mod_closed_soil_freezing57
use mod_open_soil_energy58
use mod_pure_water_phase31
use mod_open_water_phase33
use mod_atmosphere_phase_soil39
use mod_coupled_soil_energy59
use mod_surface_frozen_energy60
implicit none
type(surface_frozen60_parameters_t)::p,badp
type(surface_frozen60_initial_t)::initial,badi
type(surface_frozen60_context_t)::c,badc,foreign
type(surface_frozen60_state_t)::s,direct,candidate
type(surface_frozen60_trial_t)::control,trial
type(surface_frozen60_interval_t)::interval,badinterval
type(surface_frozen60_water_t)::water,badwater
type(surface_frozen60_forcing_t)::f,badf
type(surface_frozen60_numerics_t)::policy,badpolicy
type(surface_frozen60_observation_t)::obs
type(open_water33_state_t)::surface,empty
type(open_water33_forcing_t)::zero
type(open_water33_result_t)::material
type(atmosphere39_forcing_t)::a,bada
type(phase_energy13_request_t)::badq
integer(int64),allocatable::before(:),after(:),reference(:),words(:),damaged(:)
integer(int64)::generation
character(2048)::path,sequence,mode,checkpoint
character(128)::header,stem,negative
character(64)::identity,soil_id,ids(2),badid,badids(2)
real(real64)::times(5),forcing(21,5),clock,t(2),mass(2),qt
real(real128)::eo,mo,ex,wa,hq,top,bottom,heat,parts(4)
integer::u,i,j,k,status,rc,start,logunit
logical::ready
call get_command_argument(1,path);call get_command_argument(2,sequence)
call get_command_argument(3,mode);call get_command_argument(4,checkpoint)
open(newunit=u,file=trim(path),status='old',action='read');read(u,'(a)')header
if(trim(header)/='SF60_EXPLICIT_STAGED_SURFACE_ATMOSPHERE_FROZEN_COLUMN_V1')error stop 'wrong physical contract'
read(u,*)p%known,p%surface_conductance,p%retention,p%albedo,p%emissivity,p%sigma,p%air_contact_W_m2_K
read(u,'(a)')p%owner;read(u,'(a)')identity;read(u,'(a)')soil_id;read(u,'(a)')ids(1);read(u,'(a)')ids(2)
read(u,*)p%soil%known,p%soil%conductance,p%soil%seconds_per_time_unit;read(u,'(a)')p%soil%owner
read(u,*)p%soil%soil(1)%known,p%soil%soil(1)%vapor_active,p%soil%soil(1)%solute_active,p%soil%soil(1)%expansion_active
read(u,'(a)')p%soil%soil(1)%owner
read(u,*)p%soil%soil(1)%theta_r,p%soil%soil(1)%theta_s,p%soil%soil(1)%alpha,p%soil%soil(1)%n,p%soil%soil(1)%m, &
 p%soil%soil(1)%psi0,p%soil%soil(1)%rho,p%soil%soil(1)%dz,p%soil%soil(1)%tm,p%soil%soil(1)%g,p%soil%soil(1)%latent, &
 p%soil%soil(1)%water_cp,p%soil%soil(1)%ice_cp,p%soil%soil(1)%background_capacity,p%soil%soil(1)%tmin,p%soil%soil(1)%tmax
p%soil%soil(2)=p%soil%soil(1)
read(u,*)p%surface%available,p%surface%ice_cp,p%surface%tmin,p%surface%tmax;read(u,'(a)')p%surface%owner
read(u,*)initial%known,initial%soil%known,initial%soil%time,initial%soil%temperature,initial%soil%total_water
read(u,'(a)')initial%soil%owner
read(u,*)initial%surface%temperature_available,initial%surface%water%liquid,initial%surface%water%ice,initial%surface%water%temperature
read(u,'(a)')initial%owner
read(u,*)policy%max_iterations,policy%max_bare_iterations,policy%relaxation,policy%soil%max_iterations,policy%soil%relaxation;close(u)
call create_surface_frozen60(p,initial,identity,soil_id,ids,c,status);if(status/=0)error stop 'actual60 factory refused'
call seed_surface_frozen60(c,s,status);if(status/=0)error stop 'actual60 seed refused'
call seed_surface_frozen60(c,s,status);if(status/=SF60_STATE)error stop 'seed rebased state'
call create_surface_frozen60(p,initial,repeat('e',64),soil_id,ids,foreign,status);if(status/=0)error stop 'foreign context setup'
open(newunit=u,file=trim(sequence),status='old');read(u,*)times
do i=1,5
 read(u,*)forcing(:,i)
enddo
close(u);start=1
if(trim(mode)=='cold')then
 allocate(words(SF60_WORDS));open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted');read(u)words;close(u)
 call import_surface_frozen60(c,words,s,status);if(status/=0)error stop 'actual own cold import refused'
 start=3
elseif(trim(mode)/='hot')then
 error stop 'invalid continuation mode'
endif
open(newunit=logunit,file='witness.txt',status='replace')
call export_surface_frozen60(c,s,before,status);if(status/=0)error stop 'initial export'
call save_words('initial.bin',before)
do j=1,16
 badp=p;badi=initial;badid=identity;badids=ids
 select case(j)
 case(1);badp%known=.false.
 case(2);badp%owner=''
 case(3);badp%surface_conductance=0
 case(4);badp%retention=1.1d0
 case(5);badp%soil%soil(1)%water_cp=4181
 case(6);badp%surface%ice_cp=p%surface%ice_cp+1
 case(7);badp%soil%soil(1)%tm=273
 case(8);badp%sigma=0
 case(9);badp%air_contact_W_m2_K=-1
 case(10);badp%albedo=-.1d0
 case(11);badi%known=.false.
 case(12);badi%surface%temperature_available=.false.
 case(13);badids(2)=ids(1)
 case(14);badid=repeat('z',64)
 case(15);badi%surface%water%liquid=-1
 case(16);badi%soil%total_water(2)=0
 end select
 call create_surface_frozen60(badp,badi,badid,soil_id,badids,badc,status)
 if(status==0)error stop 'invalid context accepted'
 write(logunit,*)'FACTORY_REFUSAL60',j,status
enddo
zero%available=.true.;zero%owner=p%owner;zero%retention=p%retention
call trial_open_water33(p%surface,empty,zero,material)
if(.not.material%mix_ledger%admissible)error stop 'caloric material query setup'
call emit_request('query-material-request.txt',material%mix_request)
open(newunit=u,file='specific-enthalpy-grid.txt',status='replace')
do i=1,3
 do j=1,3
  qt=real((j-2)*20,real64)
  call observe_specific_enthalpy_phase_energy13(material%mix_request,i,qt,.true.,hq,status)
  if(status/=0)error stop 'valid enthalpy observer refused'
  write(u,'(2(i0,1x),es27.18e3,1x,es46.36e4)')i,status,qt,hq
 enddo
enddo
close(u)
a%forcing_available=.true.;a%properties_available=.true.;a%owner=p%owner
a%albedo=p%albedo;a%emissivity=p%emissivity;a%sigma_j_m2_s_K4=p%sigma
a%duration_seconds=(times(1)-initial%soil%time)*p%soil%seconds_per_time_unit
a%air_contact_j_m2_K=p%air_contact_W_m2_K*a%duration_seconds
a%shortwave_j_m2=forcing(13,1);a%longwave_down_j_m2=forcing(14,1);a%air_temperature_c=forcing(15,1)
open(newunit=u,file='atmosphere-query-grid.txt',status='replace')
do j=1,3
 qt=real((j-2)*20,real64);call query_atmosphere_heat39(a,qt,.true.,heat,parts,status)
 if(status/=0)error stop 'valid atmosphere observer refused'
 write(u,'(i0,1x,es27.18e3,1x,5es46.36e4)')status,qt,heat,parts
enddo
close(u)
do j=1,12
 badq=material%mix_request;bada=a;hq=-123;top=-123;bottom=-123;heat=-123;parts=-123
 select case(j)
 case(1);call observe_specific_enthalpy_phase_energy13(badq,0,0d0,.true.,hq,status)
 case(2);call observe_specific_enthalpy_phase_energy13(badq,1,0d0,.false.,hq,status)
 case(3);call observe_specific_enthalpy_phase_energy13(badq,1,ieee_value(0d0,ieee_quiet_nan),.true.,hq,status)
 case(4);call observe_specific_enthalpy_phase_energy13(badq,1,21d0,.true.,hq,status)
 case(5);badq%properties_available=.false.;call observe_specific_enthalpy_phase_energy13(badq,1,0d0,.true.,hq,status)
 case(6);badq%heat_known(1)=.false.;call observe_outer_advective_phase_energy13(badq,top,bottom,status)
 case(7);badq%heat(1)=1;call observe_outer_advective_phase_energy13(badq,top,bottom,status)
 case(8);bada%properties_available=.false.;call query_atmosphere_heat39(bada,0d0,.true.,heat,parts,status)
 case(9);call query_atmosphere_heat39(bada,0d0,.false.,heat,parts,status)
 case(10);call query_atmosphere_heat39(bada,ieee_value(0d0,ieee_quiet_nan),.true.,heat,parts,status)
 case(11);bada%albedo=1.5d0;call query_atmosphere_heat39(bada,0d0,.true.,heat,parts,status)
 case(12);bada%shortwave_j_m2=-1;call query_atmosphere_heat39(bada,0d0,.true.,heat,parts,status)
 end select
 if(status==0)error stop 'invalid observation accepted'
 if(j<=5.and.hq/=0)error stop 'invalid specific enthalpy exposed value'
 if(j>=6.and.j<=7)then
  if(top/=0.or.bottom/=0)error stop 'invalid exterior query exposed values'
 endif
 if(j>=8)then
  if(heat/=0.or.any(parts/=0))error stop 'invalid atmosphere query exposed values'
 endif
 write(logunit,*)'QUERY_REFUSAL60',j,status
enddo
call export_surface_frozen60(c,s,after,status);if(status/=0.or.any(before/=after))error stop 'readonly setup mutated accepted state'
call save_words('after-readonly-controls.bin',after)
do i=start,5
 write(stem,'(a,i0)')'step-',i
 call inspect_surface_frozen60(c,s,ready,generation,clock,surface,t,mass,eo,mo,ex,wa)
 if(.not.ready)error stop 'invalid before state'
 interval%ready=.true.;interval%context=identity;interval%generation=generation+1;interval%t0=clock;interval%t1=times(i)
 water%known=.true.;water%liquid_only_known=.true.;water%owner='PRESCRIBED_LIQUID_INTERIOR_BOTTOM_AND_GROSS_SOURCES60'
 water%interior_face=forcing(1,i);water%bottom_face=forcing(2,i);water%source_in=forcing(3:4,i);water%source_out=forcing(5:6,i)
 f%known=.true.;f%owner='EXPLICIT_STAGED_SURFACE_ATMOSPHERE_FROZEN_THERMAL60'
 f%soil_heat=forcing(7:8,i);f%soil_source_temperature=forcing(9:10,i);f%bottom_temperature=forcing(11,i);f%bottom_conduction=forcing(12,i)
 f%shortwave=forcing(13,i);f%longwave_down=forcing(14,i);f%air_temperature=forcing(15,i)
 f%rain=forcing(16,i);f%snow=forcing(17,i);f%rain_temperature=forcing(18,i);f%snow_temperature=forcing(19,i)
 f%sublimation=forcing(20,i);f%evaporation=forcing(21,i)
 f%soil_heat_known=.true.;f%soil_source_known=.true.;f%bottom_temperature_known=.true.;f%bottom_conduction_known=.true.
 f%atmosphere_known=.true.;f%rain_temperature_known=.true.;f%snow_temperature_known=.true.
 call export_surface_frozen60(c,s,before,status);if(status/=0)error stop 'before frame unavailable'
 call save_words(trim(stem)//'-before.bin',before)
 call trial_surface_frozen60(c,s,interval,water,f,policy,control)
 call inspect_trial_surface_frozen60(control,obs,direct);call save_observation(trim(stem)//'-direct-observation.txt',obs)
 if(.not.obs%available.or.obs%status/=0)then
  write(logunit,*)'DIRECT_FAILURE60',i,obs%status,obs%phase_status,obs%phase_stages,obs%soil_status,obs%soil_cell_status,obs%interface_error
  flush(logunit);error stop 'actual direct surface frozen trial refused'
 endif
 call export_surface_frozen60(c,direct,reference,status);if(status/=0)error stop 'valid direct frame unavailable'
 call save_words(trim(stem)//'-direct.bin',reference)
 if(i==2)then
  do j=1,19
   badinterval=interval;badwater=water;badf=f;badpolicy=policy
   select case(j)
   case(1);badf%known=.false.
   case(2);badwater%liquid_only_known=.false.
   case(3);badf%atmosphere_known(1)=.false.
   case(4);badf%rain_temperature_known=.false.
   case(5);badf%soil_source_known(2)=.false.
   case(6);badf%soil_heat_known(2)=.false.
   case(7);badf%bottom_conduction_known=.false.
   case(8);badinterval%context=repeat('0',64)
   case(9);badinterval%generation=interval%generation+1
   case(10);badinterval%t0=initial%soil%time
   case(11);badf%sublimation=100
   case(12);badf%soil_heat(2)=1d8
   case(13);badpolicy%max_iterations=1
   case(14);badwater%source_in(2)=-1
   case(15);badf%shortwave=-1
   case(16);badf%evaporation=.001d0
   case(17);badpolicy%relaxation=0
   case(18);badf%soil_source_temperature(2)=ieee_value(0d0,ieee_quiet_nan)
   case(19);badpolicy%soil%max_iterations=1
   end select
   call trial_surface_frozen60(c,s,badinterval,badwater,badf,badpolicy,trial)
   call inspect_trial_surface_frozen60(trial,obs,candidate)
   write(negative,'(a,i0)')'refusal-',j;call save_observation(trim(negative)//'-observation.txt',obs)
   write(logunit,*)'REFUSAL60',j,obs%status,obs%phase_status,obs%phase_stages,obs%soil_status,obs%soil_cell_status,obs%phase_calls,obs%soil_calls
   flush(logunit)
   if(obs%available.or.obs%status==0.or.obs%soil_binding%ledger%admissible.or.obs%phase%mix_ledger%admissible)error stop 'refused parent exposed candidate or ledger'
   if(j==12)then
    if(obs%status/=SF60_SOIL.or.obs%phase_status/=OW33_OK.or.obs%phase_stages/=4.or.obs%phase_calls/=1.or.obs%soil_calls/=1)error stop 'late soil control not real'
    if(any(obs%soil_cell_status/=[OS58_OK,OS58_DOMAIN]))error stop 'late second cell refusal not real'
   endif
   if(j==13)then
    if(obs%status/=SF60_COUPLING.or.obs%phase_status/=OW33_OK.or.obs%soil_status/=CS59_OK.or.obs%iterations/=1)error stop 'strict surface coupling not real'
    if(obs%interface_error<=real(PE_ENERGY_LIMIT,real128)/64)error stop 'strict surface coupling was converged'
   endif
   if(j==19)then
    if(obs%status/=SF60_SOIL.or.obs%phase_status/=OW33_OK.or.obs%soil_status/=CS59_COUPLING.or.any(obs%soil_cell_status/=0))error stop 'strict inner coupling not real'
   endif
   call emit(trim(negative)//'-soil-ledger.txt',obs%soil_binding%ledger);call emit(trim(negative)//'-phase-ledger.txt',obs%phase%mix_ledger)
   call export_surface_frozen60(c,candidate,words,rc);if(rc==0.or.allocated(words))error stop 'bad candidate export succeeded'
   call commit_surface_frozen60(c,s,trial,rc);if(rc==0)error stop 'refused parent committed'
   call export_surface_frozen60(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'refused trial changed full accepted state'
   call save_words(trim(negative)//'-after.bin',after)
  enddo
  do j=1,22
   damaged=before
   select case(j)
   case(1);damaged(1)=0
   case(2);damaged(2)=7
   case(3);damaged(3)=0
   case(4);damaged(4:11)=0
   case(5);damaged(12)=ieor(damaged(12),1_int64)
   case(6);damaged(14)=ieor(damaged(14),1_int64)
   case(7);damaged(16:17)=0
   case(8);damaged(18:19)=transfer(1._real128,damaged(18:19))
   case(9);damaged(20)=7
   case(10);damaged(21)=transfer(-1d0,damaged(21))
   case(11);damaged(22)=transfer(-1d0,damaged(22))
   case(12);damaged(23)=transfer(ieee_value(0d0,ieee_quiet_nan),damaged(23))
   case(13);damaged(20)=0
   case(14);damaged(20:23)=0
   case(15);damaged(23)=transfer(1d0,damaged(23))
   case(16);damaged(24)=0
   case(17);damaged(27)=0
   case(18);damaged(35)=ieor(damaged(35),1_int64)
   case(19);damaged(45)=damaged(45)+1
   case(20);damaged=before(:SF60_WORDS-1)
   case(21);damaged=[before,0_int64]
   end select
   if(j==22)then
    call import_surface_frozen60(foreign,damaged,s,status)
   else
    call import_surface_frozen60(c,damaged,s,status)
   endif
   if(status/=SF60_NATIVE)error stop 'invalid native import accepted'
   write(negative,'(a,i0)')'native-refusal-',j;call save_words(trim(negative)//'-attempt.bin',damaged)
   call export_surface_frozen60(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'native refusal changed accepted state'
   call save_words(trim(negative)//'-after.bin',after);write(logunit,*)'NATIVE_REFUSAL60',j,status
  enddo
 endif
 if(i==3)then
  do j=1,5
   badf=f;badpolicy=policy
   select case(j)
   case(1);badf%atmosphere_known(2)=.false.
   case(2);badf%soil_heat(2)=1d8
   case(3);badpolicy%max_iterations=1
   case(4);badf%evaporation=-1
   case(5);badf%soil_source_known(1)=.false.
   end select
   call trial_surface_frozen60(c,s,interval,water,badf,badpolicy,trial)
   call inspect_trial_surface_frozen60(trial,obs,candidate)
   write(negative,'(a,i0)')'bare-refusal-',j;call save_observation(trim(negative)//'-observation.txt',obs)
   if(obs%available.or.obs%status==0.or.obs%soil_binding%ledger%admissible.or.obs%phase%mix_ledger%admissible)error stop 'bad bare trial published values'
   if(j==2)then
    if(obs%status/=SF60_SOIL.or.obs%phase_calls/=0.or.obs%phase_status/=-1.or.obs%soil_calls/=1)error stop 'late bare soil refusal not real'
    if(any(obs%soil_cell_status/=[OS58_OK,OS58_DOMAIN]))error stop 'bare second cell refusal not real'
   endif
   if(j==3)then
    if(obs%status/=SF60_COUPLING.or.obs%soil_status/=CS59_OK.or.obs%iterations/=1.or.obs%bare_evaluations<3)error stop 'strict bare coupling not real'
    if(obs%interface_error<=real(PE_ENERGY_LIMIT,real128)/64)error stop 'strict bare coupling was converged'
   endif
   call emit(trim(negative)//'-soil-ledger.txt',obs%soil_binding%ledger)
   call export_surface_frozen60(c,candidate,words,rc);if(rc==0.or.allocated(words))error stop 'bad bare candidate export succeeded'
   call commit_surface_frozen60(c,s,trial,rc);if(rc==0)error stop 'bad bare trial committed'
   call export_surface_frozen60(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'bare refusal mutated accepted state'
   call save_words(trim(negative)//'-after.bin',after);write(logunit,*)'BARE_REFUSAL60',j,obs%status
  enddo
  do j=1,4
   damaged=before
   select case(j)
   case(1);damaged(23)=transfer(1d0,damaged(23))
   case(2);damaged(20)=1
   case(3);damaged(12)=ieor(damaged(12),1_int64)
   end select
   if(j==4)then
    call import_surface_frozen60(foreign,damaged,s,status)
   else
    call import_surface_frozen60(c,damaged,s,status)
   endif
   if(status/=SF60_NATIVE)error stop 'invalid empty native accepted'
   write(negative,'(a,i0)')'bare-native-refusal-',j;call save_words(trim(negative)//'-attempt.bin',damaged)
   call export_surface_frozen60(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'empty native refusal changed state'
   call save_words(trim(negative)//'-after.bin',after);write(logunit,*)'BARE_NATIVE_REFUSAL60',j,status
  enddo
 endif
 call trial_surface_frozen60(c,s,interval,water,f,policy,trial)
 call inspect_trial_surface_frozen60(trial,obs,candidate)
 if(.not.obs%available.or.obs%status/=0)error stop 'surface frozen direct retry refused'
 call save_observation(trim(stem)//'-observation.txt',obs)
 call export_surface_frozen60(c,s,after,status);if(status/=0.or.any(before/=after))error stop 'trial mutated full state'
 call save_words(trim(stem)//'-after-trial.bin',after)
 call emit_request(trim(stem)//'-soil-request.txt',obs%soil_phase%caloric);call emit(trim(stem)//'-soil-ledger.txt',obs%soil_binding%ledger)
 call save_water(trim(stem)//'-soil-water.txt',obs%hydraulic,obs%soil_phase,obs%soil_binding)
 if(.not.obs%bare)then
  call emit_request(trim(stem)//'-mix-request.txt',obs%phase%mix_request);call emit(trim(stem)//'-mix-ledger.txt',obs%phase%mix_ledger)
  call emit_request(trim(stem)//'-sublimation-request.txt',obs%phase%sublimation_request);call emit(trim(stem)//'-sublimation-ledger.txt',obs%phase%sublimation_ledger)
  call emit_request(trim(stem)//'-drain-request.txt',obs%phase%drain_request);call emit(trim(stem)//'-drain-ledger.txt',obs%phase%drain_ledger)
  call emit(trim(stem)//'-thermal-ledger.txt',obs%phase%thermal_inverse%ledger)
  open(newunit=u,file=trim(stem)//'-phase-actual-interface.txt',status='replace')
  write(u,*)obs%phase%status,obs%phase%completed_stages,obs%phase%candidate_available,obs%phase%export_available
  write(u,'(4es27.18e3)')surface%water%liquid,surface%water%ice,surface%water%temperature,obs%active_surface%heat
  write(u,'(4es27.18e3)')obs%phase%mixed%liquid,obs%phase%mixed%ice,obs%phase%mixed%temperature,obs%phase%allocated_sublimation_heat
  write(u,'(4es27.18e3)')obs%phase%after_sublimation%liquid,obs%phase%after_sublimation%ice,obs%phase%after_sublimation%temperature,obs%phase%remaining_heat
  write(u,'(4es27.18e3)')obs%phase%heated%liquid,obs%phase%heated%ice,obs%phase%heated%temperature,obs%phase%liquid_export
  write(u,'(4es27.18e3)')obs%phase%liquid_export_t,obs%phase%vapor_export,obs%phase%vapor_export_t,obs%phase%full_energy_residual
  write(u,'(3es27.18e3,1x,l2)')obs%phase%candidate%water%liquid,obs%phase%candidate%water%ice,obs%phase%candidate%water%temperature,obs%phase%candidate%temperature_available
  close(u)
 endif
 call export_surface_frozen60(c,candidate,words,status);if(status/=0.or.any(words/=reference))error stop 'direct retry native unequal'
 call save_words(trim(stem)//'-candidate.bin',words);call save_words(trim(stem)//'-child59-native.bin',words(24:86))
 call commit_surface_frozen60(c,s,trial,status);if(status/=0)error stop 'valid atomic commit refused'
 call export_surface_frozen60(c,s,after,status);if(status/=0.or.any(after/=words))error stop 'atomic commit differs'
 call save_words(trim(stem)//'-committed.bin',after)
 call commit_surface_frozen60(c,s,trial,status);if(status/=SF60_STATE)error stop 'stale commit accepted'
 call export_surface_frozen60(c,s,after,status);if(status/=0.or.any(after/=words))error stop 'stale commit changed accepted state'
 call inspect_surface_frozen60(c,s,ready,generation,clock,surface,t,mass,eo,mo,ex,wa)
 write(logunit,'(a,1x,i0,1x,8es27.18e3,1x,l2,1x,4es46.36e4)')'STATE60',generation,clock,t,mass,surface%water%liquid,surface%water%ice,surface%water%temperature,surface%temperature_available,eo,mo,ex,wa
 if(i==2)call save_words('checkpoint.bin',words)
enddo
call save_words('final.bin',words);close(logunit)
contains
subroutine save_observation(name,v)
 character(*),intent(in)::name
 type(surface_frozen60_observation_t),intent(in)::v
 integer::unit
 open(newunit=unit,file=name,status='replace')
 write(unit,*)'SF60_ACTUAL_OBSERVATION_V1'
 write(unit,*)v%status,v%available,v%bare,v%liquid_donor_known
 write(unit,*)v%iterations,v%phase_calls,v%soil_calls,v%soil_cell_calls,v%phase_status,v%phase_stages,v%soil_status,v%soil_iterations, &
  v%soil_cell_status,v%parent_status,v%bare_evaluations,v%atmosphere_queries,v%caloric_queries
 write(unit,'(3es27.18e3)')v%surface_temperature_used,v%liquid_face,v%liquid_donor_temperature
 write(unit,'(15es46.36e4)')v%contact,v%atmosphere,v%atmosphere_parts,v%interface_error,v%contact_residual,v%atmosphere_residual, &
  v%skin_residual,v%heat_rounding,v%energy_residual,v%mass_residual,v%exterior_increment,v%water_increment
 close(unit)
end subroutine
"""+helpers
