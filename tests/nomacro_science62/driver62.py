"""Actual dynamic gas/ice producer; literal57 serialization helpers only."""
from tests.nomacro_science57.driver57 import source as helper_source
def source():
 helpers=helper_source().split('\ncontains\n',1)[1]
 return r'''program driver62
use iso_fortran_env,only:real64,real128,int64
use mod_phase_energy13
use mod_soil_phase_inventory_binding56
use mod_closed_soil_freezing57
use mod_profile_gas_soil_energy62
implicit none
type(profile_gas62_parameters_t)::p,badp
type(profile_gas62_initial_t)::initial
type(profile_gas62_context_t)::c,badc
type(profile_gas62_state_t)::s,direct_candidate,candidate,scratch
type(profile_gas62_forcing_t)::f,badf
type(profile_gas62_numerics_t)::policy,badpolicy
type(profile_gas62_trial_t)::direct,trial,bad
type(phase_energy13_request_t)::q
type(soil_phase_binding56_result_t)::binding
type(phase_energy13_request_t),allocatable::leaves(:)
type(phase_energy13_result_t),allocatable::ledgers(:)
integer(int64),allocatable::before(:),after(:),reference(:),words(:),corrupt(:)
integer,allocatable::cell_status(:),root_calls(:)
real(real64),allocatable::used_t(:),used_q(:),final_q(:)
real(real128)::interface_error,residuals(3),exterior
integer::n,u,i,j,k,status,code,iterations,attempts,evaluations,logunit,at,which
integer(int64)::filebytes
real(real64)::previous
logical::available,selected
character(2048)::folder,mode,checkpoint
character(128)::header,identity
character(256)::stem,label
call get_command_argument(1,folder);call get_command_argument(2,mode);call get_command_argument(3,checkpoint)
if(trim(mode)/='hot'.and.trim(mode)/='cold')error stop 'unknown driver mode'
open(newunit=u,file=trim(folder)//'/parameters.txt',status='old')
read(u,'(a)')header;if(trim(header)/='PG62_EXPLICIT_WATER_GAS_PHASE_V2')error stop 'wrong model'
read(u,*)n;if(n<1.or.n>256)error stop 'wrong grid'
read(u,'(a)')identity;p%known=.true.;p%owner='EXPLICIT_PRESCRIBED_WATER_GAS_PHASE62'
allocate(p%material(n));initial%known=.true.;initial%owner='NEW_MANUFACTURED_THERMAL_INITIAL62'
read(u,*)initial%time;allocate(initial%temperature(n),initial%water(n),initial%theta(n))
read(u,*)initial%temperature;read(u,*)initial%water;read(u,*)initial%theta
do j=1,n
 p%material(j)%soil%known=.true.;p%material(j)%soil%owner='EXPLICIT_SELECTED_RIGID_PHASE_AND_GAS62'
 read(u,*)p%material(j)%soil%theta_r,p%material(j)%soil%theta_s,p%material(j)%soil%alpha, &
  p%material(j)%soil%n,p%material(j)%soil%m,p%material(j)%soil%psi0,p%material(j)%soil%rho, &
  p%material(j)%soil%dz,p%material(j)%soil%tm,p%material(j)%soil%g,p%material(j)%soil%latent, &
  p%material(j)%soil%water_cp,p%material(j)%soil%ice_cp,p%material(j)%soil%background_capacity, &
  p%material(j)%soil%tmin,p%material(j)%soil%tmax,p%material(j)%gas_density,p%material(j)%gas_cp, &
  p%material(j)%saturated_reference_known,p%material(j)%saturated_reference
enddo
read(u,*)policy%max_iterations,policy%relaxation;close(u)
call create_profile_gas62(p,initial,trim(identity),c,status)
write(*,*)'CONSTRUCTOR62',n,status
if(status/=0)error stop 'declared profile constructor refused'
call seed_profile_gas62(c,s,status);if(status/=0)error stop 'seed refused'
call export_profile_gas62(c,s,before,status);if(status/=0)error stop 'seed export refused'
call save_words('initial.bin',before)
open(newunit=logunit,file='controls.txt',status='replace')
if(trim(mode)=='hot')then
 do which=1,3
  badp=p
  if(which==1)badp%known=.false.
  if(which==2)badp%material(n)%gas_density=-1
  if(which==3)badp%material(n)%soil%expansion_active=.true.
  call create_profile_gas62(badp,initial,trim(identity),badc,status)
  if(status==0)error stop 'invalid constructor accepted'
  call seed_profile_gas62(badc,scratch,code);if(code==0)error stop 'rejected context seeded'
  write(logunit,*)'CONSTRUCTOR_REFUSAL',which,status,code
 enddo
 if(any(initial%theta==[(p%material(j)%soil%theta_s,j=1,n)]))then
  badp=p;badp%material%saturated_reference_known=.false.
  call create_profile_gas62(badp,initial,trim(identity),badc,status)
  if(status==0)error stop 'unknown saturated reference accepted'
  write(logunit,*)'UNKNOWN_SATURATED_REFERENCE_REFUSED',status
 endif
else
 inquire(file=trim(checkpoint),size=filebytes);allocate(words(filebytes/8))
 open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted');read(u)words;close(u)
 call import_profile_gas62(c,words,s,status);if(status/=0)error stop 'own cold import refused'
 call export_profile_gas62(c,s,after,status);if(status/=0.or.any(after/=words))error stop 'own cold import unequal'
 deallocate(words)
endif
call export_profile_gas62(c,s,after,status);if(status/=0)error stop 'after initial controls export refused'
call save_words('after-initial-controls.bin',after)
allocate(f%water0(n),f%water1(n),f%theta0(n),f%theta1(n),f%face(2,n+1),f%source_in(2,n), &
 f%source_out(2,n),f%source_t(2,n),f%source_known(2,n),f%conductance(n-1),f%heat(n),f%heat_known(n))
f%known=.true.;f%conductance_known=.true.;f%owner='EXPLICIT_ORIGINAL_PRESCRIBED_OR_SYNTHETIC_GAS62';f%context=trim(identity)
open(newunit=u,file=trim(folder)//'/forcing.txt',status='old');previous=initial%time
do i=1,2
 f%generation=int(i,int64);f%t0=previous;read(u,*)f%t1;previous=f%t1
 read(u,*)f%water0;read(u,*)f%water1;read(u,*)f%theta0;read(u,*)f%theta1
 read(u,*)f%face;read(u,*)f%source_in;read(u,*)f%source_out;read(u,*)f%source_t;read(u,*)f%source_known
 read(u,*)f%boundary_t;read(u,*)f%boundary_known;read(u,*)f%conductance;read(u,*)f%heat;read(u,*)f%heat_known
 read(u,*)f%boundary_heat;read(u,*)f%boundary_contact;read(u,*)f%boundary_contact_t
 read(u,*)f%boundary_heat_known;read(u,*)f%boundary_contact_known
 if(trim(mode)=='cold'.and.i==1)cycle
 write(stem,'(a,i0)')'step-',i
 call export_profile_gas62(c,s,before,status);if(status/=0)error stop 'before export refused'
 call save_words(trim(stem)//'-before.bin',before)
 call trial_profile_gas62(c,s,f,policy,direct);call observe(trim(stem)//'-direct',direct,direct_candidate)
 call export_profile_gas62(c,direct_candidate,reference,status)
 write(*,*)'DIRECT62',n,i,status
 if(status/=0)error stop 'direct valid profile refused'
 call save_words(trim(stem)//'-direct.bin',reference)
 call export_profile_gas62(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'direct trial mutated accepted state'
 if(trim(mode)=='hot')then
  do which=1,10
   badf=f;badpolicy=policy;selected=.true.
   select case(which)
   case(1)
    selected=any(f%source_in(1,:)>0).or.f%face(1,1)>0.or.f%face(1,n+1)<0
    badf%source_known(1,:)=.false.;badf%boundary_known(1,:)=.false.
   case(2)
    selected=any(f%source_in(2,:)>0).or.f%face(2,1)>0.or.f%face(2,n+1)<0
    badf%source_known(2,:)=.false.;badf%boundary_known(2,:)=.false.
   case(3)
    badf%heat(n)=f%heat(n)+1d8
   case(4)
    badf%theta1(n)=p%material(n)%soil%theta_s+.001d0
   case(5)
    selected=n>1;badpolicy%max_iterations=1
   case(6)
    badf%source_out(2,n)=f%source_out(2,n)+.001d0
   case(7)
    badf%water1(n)=f%water1(n)+.001d0
   case(8)
    badf%conductance=[f%conductance,0d0]
   case(9)
    selected=any(f%boundary_contact>0);badf%boundary_contact_known=.false.
   case(10)
    badf%boundary_heat_known=.false.
   end select
   if(.not.selected)then
    write(logunit,*)'NOT_SELECTED_NO_ACTIVE_CHANNEL_OR_NO_INTERNAL_INTERFACE',i,which;cycle
   endif
   call trial_profile_gas62(c,s,badf,badpolicy,bad)
   write(label,'(a,a,i0)')trim(stem),'-negative-',which
   call observe(trim(label),bad,candidate)
   call inspect_trial_profile_gas62(bad,status,available,iterations,attempts,evaluations,cell_status,root_calls, &
    interface_error,residuals,exterior,used_t,used_q,final_q,candidate,q,binding,leaves,ledgers)
   if(status==0.or.available.or.binding%admissible.or.size(leaves)/=0.or.size(ledgers)/=0)error stop 'refused profile exposed accepted packets'
   if(which==3.and.status/=PG62_DOMAIN)error stop 'late heat did not produce actual domain refusal'
   if(which==4.and.status/=PG62_PHASE)error stop 'late volume did not produce actual phase refusal'
   if(which==5.and.status/=PG62_COUPLING)error stop 'strict one-iteration coupling did not genuinely refuse'
   if(which==3.or.which==4)then
    if(n>1)then
     if(any(cell_status(1:n-1)/=PG62_OK))error stop 'late failure did not follow actual earlier successful roots'
    endif
   endif
   call export_profile_gas62(c,candidate,words,code);if(code==0.or.size(words)/=0)error stop 'rejected candidate exported'
   call save_words(trim(label)//'-rejected-candidate.bin',words)
   call export_profile_gas62(c,s,after,code);if(code/=0.or.any(after/=before))error stop 'rejection mutated accepted full native'
   call save_words(trim(label)//'-after.bin',after)
   write(logunit,*)'REAL_TRIAL_REFUSAL',i,which,status,iterations,attempts,evaluations
  enddo
  do which=1,12
   corrupt=reference
   select case(which)
   case(1);corrupt=reference(:size(reference)-1)
   case(2);corrupt=[reference,0_int64]
   case(3);corrupt(1)=0
   case(4);corrupt(2)=2
   case(5);corrupt(3)=int(n+1,int64)
   case(6);corrupt(6)=ieor(corrupt(6),1_int64)
   case(7);corrupt(14)=ieor(corrupt(14),1_int64)
   case(8);corrupt(4)=0
   case(9)
    at=26+9*(n-1)+2;corrupt(at)=transfer(f%theta1(n)+.001d0,corrupt(at))
   case(10)
    at=26+9*(n-1)+1;corrupt(at)=transfer(f%water1(n)+.001d0,corrupt(at))
   case(11)
    at=26+9*(n-1);corrupt(at)=transfer(initial%temperature(n)+5d0,corrupt(at))
   case(12);corrupt(24:25)=transfer(.001_real128,corrupt(24:25))
   end select
   write(label,'(a,a,i0)')trim(stem),'-native-',which
   call save_words(trim(label)//'-input.bin',corrupt)
   call import_profile_gas62(c,corrupt,s,status);code=status;if(status/=PG62_NATIVE)error stop 'corrupt full native accepted'
   call export_profile_gas62(c,s,after,status);if(status/=0.or.any(after/=before))error stop 'native refusal mutated accepted full state'
   call save_words(trim(label)//'-after.bin',after)
   write(logunit,*)'NATIVE_REFUSAL',i,which,code
  enddo
 endif
 call trial_profile_gas62(c,s,f,policy,trial);call observe(trim(stem)//'-retry',trial,candidate)
 call export_profile_gas62(c,candidate,words,status);if(status/=0.or.any(words/=reference))error stop 'direct/retry full native unequal'
 call save_words(trim(stem)//'-candidate.bin',words)
 scratch=s;call import_profile_gas62(c,words,scratch,status);if(status/=0)error stop 'candidate full positive import refused'
 call export_profile_gas62(c,scratch,after,status);if(status/=0.or.any(after/=words))error stop 'candidate full import unequal'
 call save_words(trim(stem)//'-imported.bin',after)
 call commit_profile_gas62(c,s,trial,status);if(status/=0)error stop 'valid atomic commit refused'
 call export_profile_gas62(c,s,after,status);if(status/=0.or.any(after/=words))error stop 'atomic commit differs'
 call save_words(trim(stem)//'-committed.bin',after)
 call commit_profile_gas62(c,s,trial,status);code=status;if(status/=PG62_STATE)error stop 'stale commit accepted'
 call export_profile_gas62(c,s,after,status);if(status/=0.or.any(after/=words))error stop 'stale commit mutated accepted full state'
 call save_words(trim(stem)//'-stale-after.bin',after)
 write(logunit,*)'STALE_COMMIT_REFUSED',i,code
 if(i==1)call save_words('checkpoint.bin',words)
enddo
close(u);close(logunit);call save_words('final.bin',words)
contains
subroutine observe(stem,parent,candidate)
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
'''+helpers
