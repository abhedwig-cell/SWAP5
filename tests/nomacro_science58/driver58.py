"""Real OS58 driver; unchanged E13/SF57 helpers only serialize physical packets."""
from tests.nomacro_science57.driver57 import source as closed_driver_source

def source():
    helpers=closed_driver_source().split('\ncontains\n',1)[1]
    prefix=r"""program driver58
use iso_fortran_env,only:real64,real128,int64
use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
use mod_phase_energy13
use mod_soil_phase_inventory_binding56
use mod_closed_soil_freezing57
use mod_open_soil_energy58
implicit none
type(soil_freezing57_parameters_t)::p
type(open_soil58_initial_t)::initial
type(open_soil58_context_t)::c
type(open_soil58_state_t)::s,candidate,direct,imported
type(open_soil58_forcing_t)::f,badf
type(open_soil58_trial_t)::trial,control
type(hydraulic_inventory56_t)::h,badh,observed
type(soil_phase_observation56_t)::b
type(soil_phase_binding56_result_t)::binding
integer(int64),allocatable::words(:),before(:),after(:),reference(:),damaged(:)
character(2048)::path,sequence,mode,checkpoint
character(128)::header,stem,negative
character(64)::identity,mixing_identity
real(real64)::times(5),forcing(8,5),clock,temp,mass
real(real128)::eorigin,morigin,exterior,water,er,mr
integer(int64)::generation
integer::u,i,j,k,status,rc,parent,iterations,start,logunit
logical::ready,available
call get_command_argument(1,path);call get_command_argument(2,sequence)
call get_command_argument(3,mode);call get_command_argument(4,checkpoint);call get_command_argument(5,mixing_identity)
open(newunit=u,file=trim(path),status='old',action='read')
read(u,'(a)')header
if(trim(header)/='OS58_EXPLICIT_LIQUID_FLUX_RIGID_SOIL_V1')error stop 'unknown physical profile'
read(u,*)p%known,p%vapor_active,p%solute_active,p%expansion_active
read(u,'(a)')p%owner;read(u,'(a)')identity
read(u,*)p%theta_r,p%theta_s,p%alpha,p%n,p%m,p%psi0,p%rho,p%dz,p%tm,p%g,p%latent, &
 p%water_cp,p%ice_cp,p%background_capacity,p%tmin,p%tmax
read(u,*)initial%known,initial%temperature,initial%time,initial%total_water
read(u,'(a)')initial%owner;close(u)
call create_open_soil58(p,initial,identity,c,status)
if(status/=OS58_OK)error stop 'physical context refused'
call seed_open_soil58(c,s,status)
if(status/=OS58_OK)error stop 'physical seed refused'
call seed_open_soil58(c,s,status)
if(status/=OS58_STATE)error stop 'seed reset accepted'
open(newunit=u,file=trim(sequence),status='old',action='read');read(u,*)times
do i=1,5
 read(u,*)forcing(:,i)
enddo
close(u);start=1
if(trim(mode)=='cold')then
 allocate(words(22));open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted');read(u)words;close(u)
 call import_open_soil58(c,words,imported,status)
 if(status/=OS58_OK)error stop 'own cold state refused'
 s=imported;start=3
elseif(trim(mode)/='hot')then
 error stop 'unknown continuation mode'
endif
open(newunit=logunit,file='witness.txt',status='replace')
call export_open_soil58(c,s,before,status);if(status/=0)error stop 'seed export'
call save_words('initial.bin',before)
if(trim(mode)=='hot')call mixing58(p,initial,mixing_identity)
do i=start,5
 write(stem,'(a,i0)')'step-',i
 call inspect_open_soil58(c,s,ready,generation,clock,temp,mass,eorigin,morigin,exterior,water)
 if(.not.ready)error stop 'invalid committed state'
 h%ready=.true.;h%ports_known=.true.;h%context=identity;h%owner='EXPLICIT_PRESCRIBED_TOTAL_WATER_PRODUCER58'
 h%water_convention=SP56_ALL_WATER_PHASES;h%generation=int(generation+1);h%t0=clock;h%t1=times(i)
 h%water0=[mass];h%face=forcing(1:2,i);h%source_in=[forcing(3,i)];h%source_out=[forcing(4,i)]
 h%water1=[mass+h%face(1)-h%face(2)+h%source_in(1)-h%source_out(1)]
 f%owner='EXPLICIT_KNOWN_LIQUID_DONORS_AND_EXTERNAL_HEAT58';f%liquid_only_known=.true.;f%heat_known=.true.
 f%top_temperature=forcing(5,i);f%bottom_temperature=forcing(6,i);f%source_temperature=forcing(7,i);f%heat=forcing(8,i)
 f%top_known=.true.;f%bottom_known=.true.;f%source_known=.true.
 call export_open_soil58(c,s,before,status);if(status/=0)error stop 'before export'
 call save_words(trim(stem)//'-before.bin',before)
 ! Direct route is evaluated before any invalid trial.
 call trial_open_soil58(c,s,h,f,control)
 call inspect_trial_open_soil58(control,status,available,iterations,parent,er,mr,direct,observed,b,binding)
 if(status/=OS58_OK.or..not.available.or..not.binding%admissible)error stop 'direct physical trial refused'
 call export_open_soil58(c,direct,reference,status);if(status/=0)error stop 'direct export'
 call save_words(trim(stem)//'-direct.bin',reference)
 if(i==3)then
  do j=1,16
   badh=h;badf=f
   select case(j)
   case(1);badf%heat_known=.false.
   case(2);badf%liquid_only_known=.false.
   case(3);badf%source_known=.false.
   case(4);badf%top_known=.false.
   case(5)
    badh%face(2)=-.125d0;badh%water1=h%water1+.25d0;badf%bottom_known=.false.
   case(6);badh%context=repeat('0',64)
   case(7);badh%generation=h%generation+1
   case(8);badh%water0=h%water0+.5d0
   case(9);badh%water1=h%water1+.5d0
   case(10);badh%face(1)=h%face(1)+.5d0
   case(11);badf%heat=1d20
   case(12);badh%source_in=-1d0
   case(13);badf%top_temperature=ieee_value(0d0,ieee_quiet_nan)
   case(14);deallocate(badh%face)
   case(15)
    badh%face=0;badh%source_in=1d0;badh%source_out=1d0;badh%water1=badh%water0;badf%source_known=.false.
   case(16);badh%water_convention=0
   end select
   call trial_open_soil58(c,s,badh,badf,trial)
   call inspect_trial_open_soil58(trial,status,available,iterations,parent,er,mr,candidate,observed,b,binding)
   if(status==OS58_OK.or.available.or.binding%admissible.or.binding%ledger%admissible)error stop 'bad trial published candidate'
   write(logunit,*)'REFUSAL58',j,status,parent,available,binding%admissible
   write(negative,'(a,i0)')'refusal-',j
   call emit(trim(negative)//'-parent.txt',binding%ledger)
   call export_open_soil58(c,candidate,words,rc)
   if(rc==OS58_OK.or.allocated(words))error stop 'bad trial exposed exportable candidate'
   call commit_open_soil58(c,s,trial,rc);if(rc==OS58_OK)error stop 'bad trial committed'
   call export_open_soil58(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'refusal mutated accepted state'
   call save_words(trim(negative)//'-after.bin',after)
  enddo
  do j=1,13
   damaged=before
   select case(j)
   case(1);damaged(1)=0
   case(2);damaged(2)=2
   case(3);damaged(3)=0
   case(4);damaged(3)=1
   case(5);damaged(4)=transfer(initial%time,damaged(4))
   case(6);damaged(5)=transfer(21d0,damaged(5))
   case(7);damaged(6)=transfer(0d0,damaged(6))
   case(8);damaged(7)=ieor(damaged(7),1_int64)
   case(9);damaged(9)=ieor(damaged(9),1_int64)
   case(10);damaged(11:12)=0
   case(11);damaged(13:14)=transfer(1.0_real128,damaged(13:14))
   case(12);damaged(15:22)=0
   case(13);damaged=damaged(:21)
   end select
   call import_open_soil58(c,damaged,s,status)
   if(status/=OS58_NATIVE)error stop 'bad native accepted'
   write(logunit,*)'NATIVE_REFUSAL58',j,status
   write(negative,'(a,i0)')'native-refusal-',j
   call save_words(trim(negative)//'-attempt.bin',damaged)
   call export_open_soil58(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'native refusal mutated state'
   call save_words(trim(negative)//'-after.bin',after)
  enddo
 endif
 call trial_open_soil58(c,s,h,f,trial)
 call export_open_soil58(c,s,after,status);if(status/=0.or.any(before/=after))error stop 'trial mutated committed state'
 call save_words(trim(stem)//'-after-trial.bin',after)
 call inspect_trial_open_soil58(trial,status,available,iterations,parent,er,mr,candidate,observed,b,binding)
 if(status/=OS58_OK.or..not.available.or..not.binding%admissible)error stop 'retry physical trial refused'
 call emit_request(trim(stem)//'-request.txt',b%caloric)
 call emit(trim(stem)//'-ledger.txt',binding%ledger)
 call save_water(trim(stem)//'-water.txt',observed,b,binding)
 call export_open_soil58(c,candidate,words,status)
 if(status/=0.or.any(words/=reference))error stop 'direct retry mismatch'
 call save_words(trim(stem)//'-candidate.bin',words)
 call commit_open_soil58(c,s,trial,status);if(status/=0)error stop 'valid commit refused'
 call export_open_soil58(c,s,words,status);if(status/=0.or.any(words/=reference))error stop 'commit mismatch'
 call save_words(trim(stem)//'-committed.bin',words)
 call commit_open_soil58(c,s,trial,status);if(status/=OS58_STATE)error stop 'stale commit accepted'
 call export_open_soil58(c,s,after,status);if(status/=0.or.any(words/=after))error stop 'stale commit mutated'
 call inspect_open_soil58(c,s,ready,generation,clock,temp,mass,eorigin,morigin,exterior,water)
 write(logunit,'(a,1x,i0,1x,3es27.18e3,1x,6es46.36e4)')'STATE58',generation,clock,temp,mass,eorigin,morigin,exterior,water,er,mr
 if(i==2)call save_words('checkpoint.bin',words)
enddo
call save_words('final.bin',words);close(logunit)
contains
subroutine mixing58(p,initial,identity)
type(soil_freezing57_parameters_t),intent(in)::p
type(open_soil58_initial_t),intent(in)::initial
character(*),intent(in)::identity
type(open_soil58_initial_t)::init
type(open_soil58_context_t)::c
type(open_soil58_state_t)::seed,active,candidate
type(open_soil58_forcing_t)::f,badf
type(open_soil58_trial_t)::trial,bad
type(hydraulic_inventory56_t)::h,observed
type(soil_phase_observation56_t)::phase
type(soil_phase_binding56_result_t)::binding
integer(int64),allocatable::before(:),after(:),words(:)
real(real64)::donors(3),time,t,mass
real(real128)::eo,mo,exterior,water,er,mr
integer(int64)::gen
integer::status,j,iterations,parent,u
logical::ready,available
character(128)::stem
init=initial;init%temperature=-1d0
call create_open_soil58(p,init,identity,c,status);if(status/=0)error stop 'mixing context'
call seed_open_soil58(c,seed,status);if(status/=0)error stop 'mixing seed'
call export_open_soil58(c,seed,before,status);if(status/=0)error stop 'mixing native seed'
call save_words('mixing-initial.bin',before)
donors=[-1d0,0d0,15d0]
open(newunit=u,file='mixing-witness.txt',status='replace')
do j=1,3
 active=seed
 h%ready=.true.;h%ports_known=.true.;h%context=identity;h%owner='EXPLICIT_ZERO_NET_GROSS_WATER_PRODUCER58'
 h%water_convention=SP56_ALL_WATER_PHASES;h%generation=2;h%t0=init%time;h%t1=init%time+.125d0
 h%water0=[init%total_water];h%water1=h%water0;h%face=[0d0,0d0];h%source_in=[1d0];h%source_out=[1d0]
 f%owner='EXPLICIT_ZERO_HEAT_GROSS_DONOR_CONTROL58';f%liquid_only_known=.true.;f%heat_known=.true.
 f%heat=0;f%source_temperature=donors(j);f%source_known=.true.
 call trial_open_soil58(c,active,h,f,trial)
 call inspect_trial_open_soil58(trial,status,available,iterations,parent,er,mr,candidate,observed,phase,binding)
 if(status/=0.or..not.available.or..not.binding%admissible)error stop 'mixing positive refused'
 write(stem,'(a,i0)')'mixing-',j
 call emit_request(trim(stem)//'-request.txt',phase%caloric)
 call emit(trim(stem)//'-ledger.txt',binding%ledger)
 call save_water(trim(stem)//'-water.txt',observed,phase,binding)
 call export_open_soil58(c,active,after,status)
 if(status/=0.or.any(before/=after))error stop 'mixing trial mutated state'
 call save_words(trim(stem)//'-after-trial.bin',after)
 call export_open_soil58(c,candidate,words,status);if(status/=0)error stop 'mixing candidate'
 call save_words(trim(stem)//'-candidate.bin',words)
 badf=f;badf%source_known=.false.
 call trial_open_soil58(c,active,h,badf,bad)
 call inspect_trial_open_soil58(bad,status,available,iterations,parent,er,mr,candidate,observed,phase,binding)
 if(status==0.or.available.or.binding%admissible.or.binding%ledger%admissible)error stop 'unknown gross donor admitted'
 call emit(trim(stem)//'-refusal-parent.txt',binding%ledger)
 call commit_open_soil58(c,active,bad,status);if(status==0)error stop 'mixing bad commit'
 call export_open_soil58(c,active,after,status)
 if(status/=0.or.any(before/=after))error stop 'mixing refusal mutated state'
 call save_words(trim(stem)//'-after-refusal.bin',after)
 ! The previously calculated good trial remains bound to the exact same before.
 call commit_open_soil58(c,active,trial,status);if(status/=0)error stop 'mixing good commit'
 call export_open_soil58(c,active,after,status)
 if(status/=0.or.any(words/=after))error stop 'mixing commit changed candidate'
 call save_words(trim(stem)//'-committed.bin',after)
 call commit_open_soil58(c,active,trial,status);if(status/=OS58_STATE)error stop 'mixing stale commit'
 call inspect_open_soil58(c,active,ready,gen,time,t,mass,eo,mo,exterior,water)
 if(.not.ready.or.water/=0.or.mass/=init%total_water)error stop 'mixing mass changed'
 if(j==1.and.abs(t+1d0)>1d-10)error stop 'same-temperature mixing changed temperature'
 if(j>1.and.t<=-1d0)error stop 'warmer donor did not heat'
 write(u,'(a,1x,i0,1x,3es27.18e3,1x,2es46.36e4)')'MIXING58',j,donors(j),t,mass,exterior,water
enddo
close(u)
end subroutine
"""
    return prefix+helpers
