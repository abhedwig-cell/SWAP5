"""Actual opaque thermal owner, physical parent packets and own cold continuation."""
from tests.nomacro_energy13.driver import source as caloric_source,FIELDS

def source():
    tail=caloric_source().split('\ncontains\n',1)[1]
    writer='\n'.join("write(u,'(*(es27.18e3,1x))') q%"+k if kind[0]=='r'else'write(u,*)q%'+k for k,kind in FIELDS.items())
    prefix=r'''program driver57
use iso_fortran_env,only:real64,real128,int64
use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
use mod_phase_energy13
use mod_soil_phase_inventory_binding56
use mod_closed_soil_freezing57
implicit none
type(soil_freezing57_parameters_t)::p,badp
type(soil_freezing57_initial_t)::initial,badi
type(soil_freezing57_context_t)::c,badc
type(soil_freezing57_state_t)::s,candidate,direct,imported
type(soil_freezing57_forcing_t)::f,badf
type(soil_freezing57_trial_t)::trial,control
type(hydraulic_inventory56_t)::h
type(soil_phase_observation56_t)::b
type(soil_phase_binding56_result_t)::binding
integer(int64),allocatable::words(:),before(:),after(:),reference(:),damaged(:)
character(2048)::path,sequence,mode,checkpoint
character(128)::header,stem
character(64)::identity
real(real64)::times(5),heat(5),temp,clock,l,ice,total,grid(12)
real(real128)::origin,exterior,threshold,residual
integer(int64)::generation
integer::u,j,i,k,status,rc,parent,iterations,start,logunit
logical::ready,available
call get_command_argument(1,path);call get_command_argument(2,sequence)
call get_command_argument(3,mode);call get_command_argument(4,checkpoint)
open(newunit=u,file=trim(path),status='old',action='read')
read(u,'(a)')header
if(trim(header)/='SOIL57_CLOSED_RIGID_PUBLISHED_APPROXIMATION_V1')error stop 'unknown physical profile'
read(u,*)p%known,p%vapor_active,p%solute_active,p%expansion_active
read(u,'(a)')p%owner
read(u,'(a)')identity
read(u,*)p%theta_r,p%theta_s,p%alpha,p%n,p%m,p%psi0,p%rho,p%dz,p%tm,p%g,p%latent, &
 p%water_cp,p%ice_cp,p%background_capacity,p%tmin,p%tmax
read(u,*)initial%known,initial%temperature,initial%time
read(u,'(a)')initial%owner
close(u)
call create_soil_freezing57(p,initial,identity,c,status)
if(status/=SF57_OK)error stop 'physical context refused'
call seed_soil_freezing57(c,s,status)
if(status/=SF57_OK)error stop 'physical seed refused'
call seed_soil_freezing57(c,s,status)
if(status/=SF57_STATE)error stop 'seed reset accepted'
open(newunit=u,file=trim(sequence),status='old',action='read');read(u,*)times;read(u,*)heat;close(u)
start=1
if(trim(mode)=='cold')then
 allocate(words(17));open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted');read(u)words;close(u)
 call import_soil_freezing57(c,words,imported,status)
 if(status/=SF57_OK)error stop 'actual own cold state refused'
 s=imported;start=3
elseif(trim(mode)/='hot')then
 error stop 'unknown continuation mode'
endif
open(newunit=logunit,file='witness.txt',status='replace')
call export_soil_freezing57(c,s,before,status);if(status/=0)error stop 'seed export'
call save_words('initial.bin',before)
! Full physically explicit parameter and depressed-threshold observations.
call partition_soil_freezing57(c,initial%temperature,l,ice,total,threshold,status)
if(status/=0)error stop 'initial partition'
write(logunit,*)'ORIGIN57',initial%time,initial%temperature
write(logunit,'(a,es46.36e4)')'THRESHOLD57 ',threshold
write(logunit,'(a,es27.18e3)')'TOTAL57 ',total
grid=[10d0,0d0,-.001d0,real(threshold,real64)+1d-6,real(threshold,real64)-1d-6, &
 -.02d0,-.1d0,-.5d0,-1d0,-5d0,-10d0,-20d0]
open(newunit=u,file='partition-grid.txt',status='replace')
do j=1,size(grid)
 call partition_soil_freezing57(c,grid(j),l,ice,total,threshold,status)
 if(status/=SF57_OK)error stop 'phase curve refused'
 write(u,'(i0,1x,4es27.18e3,1x,es46.36e4)')status,grid(j),l,ice,total,threshold
enddo
close(u)
! Every unavailable/unsupported material is an actual constructor refusal.
do j=1,11
 badp=p;badi=initial
 select case(j)
 case(1);badp%known=.false.
 case(2);badp%vapor_active=.true.
 case(3);badp%solute_active=.true.
 case(4);badp%expansion_active=.true.
 case(5);badp%theta_s=badp%theta_r
 case(6);badp%alpha=0
 case(7);badi%known=.false.
 case(8);badi%temperature=30
 case(9);badp%owner=''
 case(10);badi%time=ieee_value(0d0,ieee_quiet_nan)
 case(11);badp%tm=300d0
 end select
 call create_soil_freezing57(badp,badi,identity,badc,status)
 if(status/=SF57_INPUT)error stop 'bad factory accepted'
 write(logunit,*)'FACTORY_REFUSAL57',j,status
enddo
! Exact native refusals must preserve the already accepted target.
call export_soil_freezing57(c,s,words,status)
do j=1,12
 damaged=words
 select case(j)
 case(1);damaged(1)=0
 case(2);damaged(2)=2
 case(3);damaged(3)=0
 case(4);damaged(4)=transfer(ieee_value(0d0,ieee_quiet_nan),damaged(4))
 case(5);damaged(5)=transfer(30d0,damaged(5))
 case(6);damaged(6)=ieor(damaged(6),1_int64)
 case(7);damaged(6:7)=0
 case(8);damaged(8:9)=transfer(1e6_real128,damaged(8:9))
 case(9);damaged(10)=ieor(damaged(10),1_int64)
 case(10);damaged(3)=2;damaged(4)=transfer(initial%time,damaged(4))
 end select
 if(j==11)then
  call import_soil_freezing57(c,damaged(:16),s,status)
 elseif(j==12)then
  deallocate(damaged);allocate(damaged(18));damaged(:17)=words;damaged(18)=0
  call import_soil_freezing57(c,damaged,s,status)
 else
  call import_soil_freezing57(c,damaged,s,status)
 endif
 if(status/=SF57_NATIVE)error stop 'invalid native state accepted'
 call export_soil_freezing57(c,s,after,rc)
 if(rc/=0.or.any(after/=words))error stop 'native refusal changed accepted state'
 write(logunit,*)'NATIVE_REFUSAL57',j,status
 write(stem,'(a,i0)')'native-refusal-',j
 call save_words(trim(stem)//'-after.bin',after)
enddo
do i=start,5
 call inspect_soil_freezing57(c,s,ready,generation,clock,temp,origin,exterior)
 if(.not.ready)error stop 'accepted owner invalid'
 f%heat_known=.true.;f%owner='MANUFACTURED_PRESCRIBED_CLOSED_CONTROL_HEAT57';f%context=identity
 f%generation=generation+1;f%t0=clock;f%t1=times(i);f%heat=heat(i)
 call export_soil_freezing57(c,s,before,status)
 write(stem,'(a,i0)')'step-',i
 call save_words(trim(stem)//'-before.bin',before)
 ! Establish the clean direct result, then actual independent refusals/retry.
 call trial_soil_freezing57(c,s,f,control)
 call inspect_trial_soil_freezing57(control,status,available,iterations,parent,residual,direct,h,b,binding)
 if(status/=0.or..not.available.or..not.binding%admissible)error stop 'clean thermal step refused'
 call export_soil_freezing57(c,direct,reference,status)
 call save_words(trim(stem)//'-direct.bin',reference)
 trial=control
 if(i==3)then
  do k=1,9
   badf=f
   select case(k)
   case(1);badf%heat_known=.false.
   case(2);badf%owner=''
   case(3);badf%context=repeat('b',64)
   case(4);badf%generation=generation
   case(5);badf%t0=clock-1
   case(6);badf%t1=clock
   case(7);badf%heat=ieee_value(0d0,ieee_quiet_nan)
   case(8);badf%heat=-1d20
   case(9);badf%heat=1d20
   end select
   call trial_soil_freezing57(c,s,badf,trial)
   call inspect_trial_soil_freezing57(trial,status,available,iterations,parent,residual,candidate,h,b,binding)
   if(available.or.binding%admissible.or.binding%ledger%admissible)error stop 'refusal published candidate'
   select case(k)
   case(1,2,7);if(status/=SF57_INPUT)error stop 'wrong input refusal'
   case(3:6);if(status/=SF57_CONTEXT)error stop 'wrong context refusal'
   case(8,9);if(status/=SF57_DOMAIN)error stop 'wrong bracket refusal'
   end select
   call commit_soil_freezing57(c,s,trial,rc)
   if(rc/=SF57_STATE)error stop 'refused trial committed'
   call export_soil_freezing57(c,s,after,rc)
   if(rc/=0.or.any(after/=before))error stop 'trial refusal changed accepted state'
   call export_soil_freezing57(c,candidate,damaged,rc)
   if(rc/=SF57_STATE.or.allocated(damaged))error stop 'refusal exported candidate continuation'
   call emit('refusal-'//achar(48+k)//'-parent.txt',binding%ledger)
   write(logunit,*)'TRIAL_REFUSAL57',i,k,status,available,binding%admissible,binding%ledger%admissible,rc
   call save_words('refusal-'//achar(48+k)//'-after.bin',after)
  enddo
 endif
 call trial_soil_freezing57(c,s,f,trial)
 call export_soil_freezing57(c,s,after,rc)
 if(rc/=0.or.any(after/=before))error stop 'trial mutated committed state'
 call save_words(trim(stem)//'-after-trial.bin',after)
 call inspect_trial_soil_freezing57(trial,status,available,iterations,parent,residual,candidate,h,b,binding)
 if(status/=0.or..not.available.or..not.binding%admissible)error stop 'actual good retry refused'
 call export_soil_freezing57(c,candidate,words,rc)
 if(rc/=0.or.any(words/=reference))error stop 'retry differs from clean direct'
 call save_words(trim(stem)//'-candidate.bin',words)
 call emit_request(trim(stem)//'-caloric.txt',b%caloric)
 call snapshot(trim(stem)//'-caloric.bin',b%caloric)
 call emit(trim(stem)//'-parent.txt',binding%ledger)
 call save_water(trim(stem)//'-water.txt',h,b,binding)
 call commit_soil_freezing57(c,s,trial,rc)
 if(rc/=0)error stop 'valid thermal commit failed'
 call export_soil_freezing57(c,s,after,rc)
 if(rc/=0.or.any(after/=words))error stop 'committed state differs from candidate'
 call save_words(trim(stem)//'-committed.bin',after)
 call commit_soil_freezing57(c,s,trial,rc)
 if(rc/=SF57_STATE)error stop 'stale trial committed twice'
 call export_soil_freezing57(c,s,words,rc)
 if(rc/=0.or.any(words/=after))error stop 'stale commit changed state'
 write(logunit,*)'STEP57',i,status,iterations,parent,f%t0,f%t1,f%heat
 call inspect_soil_freezing57(c,s,ready,generation,clock,temp,origin,exterior)
 write(logunit,'(a,1x,i0,1x,2es27.18e3,1x,3es46.36e4)')'STATE57',generation,clock,temp,origin,exterior,residual
 if(i==2)call save_words('checkpoint.bin',words)
enddo
call save_words('final.bin',words)
close(logunit)
contains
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
__WRITE_FIELDS__
close(u)
end subroutine
'''
    result=prefix.replace('__WRITE_FIELDS__',writer)+tail
    assert result.endswith(tail)
    return result
