"""Actual opaque two-cell physical owner, shared caloric ports and atomic native."""
from tests.nomacro_science57.driver57 import source as closed_driver_source

def source():
 helpers=closed_driver_source().split('\ncontains\n',1)[1]
 prefix=r"""program driver59
use iso_fortran_env,only:real64,real128,int64
use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
use mod_phase_energy13
use mod_soil_phase_inventory_binding56
use mod_closed_soil_freezing57
use mod_open_soil_energy58
use mod_coupled_soil_energy59
implicit none
type(coupled_soil59_parameters_t)::p,badp
type(coupled_soil59_initial_t)::initial,badi
type(coupled_soil59_context_t)::c,badc
type(coupled_soil59_state_t)::s,candidate,direct,imported
type(coupled_soil59_forcing_t)::f,badf
type(coupled_soil59_numerics_t)::policy,badpolicy
type(coupled_soil59_trial_t)::trial,control
type(hydraulic_inventory56_t)::h,badh,observed,ch
type(soil_phase_observation56_t)::b,cb
type(soil_phase_binding56_result_t)::binding,cbind
type(open_soil58_context_t)::query_context(2),empty_query_context
type(open_soil58_initial_t)::query_initial
type(open_soil58_state_t)::child_candidate
type(open_soil58_trial_t)::children(2)
type(phase_energy13_request_t)::badq
integer(int64),allocatable::words(:),before(:),after(:),reference(:),damaged(:),childwords(:)
character(2048)::path,sequence,mode,checkpoint
character(128)::header,stem,negative,childstem
character(64)::identity,ids(2),badids(2),badidentity
real(real64)::times(5),forcing(15,5),clock,temp(2),mass(2),used_t(2),cond_used,cond_final
real(real64)::query_t(8),qm,qt,liquid,ice
real(real128)::eorigin,morigin,exterior,water,er,mr,interface_error,increment,total,stock,ce,cm,queried
integer(int64)::generation,childgen
integer::u,i,j,k,status,rc,parent,iterations,start,logunit,calls,cell_status(2),childstatus,childiterations,childparent
logical::ready,available,childavailable
call get_command_argument(1,path);call get_command_argument(2,sequence)
call get_command_argument(3,mode);call get_command_argument(4,checkpoint)
open(newunit=u,file=trim(path),status='old',action='read')
read(u,'(a)')header
if(trim(header)/='CS59_EXPLICIT_TWO_CELL_FULL_THERMAL_INTERFACE_V1')error stop 'unknown physical profile'
read(u,*)p%known,p%conductance,p%seconds_per_time_unit
read(u,'(a)')p%owner;read(u,'(a)')identity;read(u,'(a)')ids(1);read(u,'(a)')ids(2)
read(u,*)p%soil(1)%known,p%soil(1)%vapor_active,p%soil(1)%solute_active,p%soil(1)%expansion_active
read(u,'(a)')p%soil(1)%owner
read(u,*)p%soil(1)%theta_r,p%soil(1)%theta_s,p%soil(1)%alpha,p%soil(1)%n,p%soil(1)%m,p%soil(1)%psi0, &
 p%soil(1)%rho,p%soil(1)%dz,p%soil(1)%tm,p%soil(1)%g,p%soil(1)%latent,p%soil(1)%water_cp,p%soil(1)%ice_cp, &
 p%soil(1)%background_capacity,p%soil(1)%tmin,p%soil(1)%tmax
p%soil(2)=p%soil(1)
read(u,*)initial%known,initial%time,initial%temperature,initial%total_water
read(u,'(a)')initial%owner;read(u,*)policy%max_iterations,policy%relaxation;close(u)
call create_coupled_soil59(p,initial,identity,ids,c,status);if(status/=0)error stop 'physical context refused'
call seed_coupled_soil59(c,s,status);if(status/=0)error stop 'physical seed refused'
call seed_coupled_soil59(c,s,status);if(status/=CS59_STATE)error stop 'seed reset accepted'
open(newunit=u,file=trim(sequence),status='old',action='read');read(u,*)times
do i=1,5
 read(u,*)forcing(:,i)
enddo
close(u);start=1
if(trim(mode)=='cold')then
 allocate(words(CS59_WORDS));open(newunit=u,file=trim(checkpoint),status='old',access='stream',form='unformatted');read(u)words;close(u)
 call import_coupled_soil59(c,words,imported,status);if(status/=0)error stop 'own cold state refused'
 s=imported;start=3
elseif(trim(mode)/='hot')then
 error stop 'unknown continuation mode'
endif
open(newunit=logunit,file='witness.txt',status='replace')
call export_coupled_soil59(c,s,before,status);if(status/=0)error stop 'initial export'
call save_words('initial.bin',before)
! Constructor controls keep an already accepted full two-cell state untouched.
do j=1,12
 badp=p;badi=initial;badids=ids;badidentity=identity
 select case(j)
 case(1);badp%known=.false.
 case(2);badp%owner=''
 case(3);badp%conductance=-1
 case(4);badp%seconds_per_time_unit=0
 case(5);badp%soil(2)%known=.false.
 case(6);badp%soil(2)%water_cp=p%soil(2)%water_cp+1
 case(7);badidentity=repeat('g',64)
 case(8);badids(2)=ids(1)
 case(9);badi%known=.false.
 case(10);badi%time=ieee_value(0d0,ieee_quiet_nan)
 case(11);badi%total_water(2)=0
 case(12);badi%temperature(2)=21
 end select
 call create_coupled_soil59(badp,badi,badidentity,badids,badc,status)
 if(status==0)error stop 'bad factory accepted'
 write(logunit,*)'FACTORY_REFUSAL59',j,status
 call export_coupled_soil59(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'factory mutated accepted state'
enddo
! True read-only endpoint observations at different water/temperature references.
open(newunit=u,file='query-stock-grid.txt',status='replace')
query_t=[20d0,10d0,0d0,-.001d0,-.008d0,-.0081d0,-.02d0,-20d0]
do i=1,2
 query_initial%known=.true.;query_initial%owner=initial%owner;query_initial%time=initial%time
 query_initial%temperature=initial%temperature(i);query_initial%total_water=initial%total_water(i)
 call create_open_soil58(p%soil(i),query_initial,ids(i),query_context(i),status)
 if(status/=0)error stop 'query context refused'
 do j=1,8
  qm=initial%total_water(i)+.125d0*(mod(j-1,3)-1);qt=query_t(j)
  call query_open_soil58(query_context(i),qm,qt,liquid,ice,total,stock,status)
  if(status/=0)error stop 'valid stock query refused'
  write(u,'(3(i0,1x),4es27.18e3,1x,2es46.36e4)')i,j,status,qm,qt,liquid,ice,total,stock
 enddo
enddo
close(u)
do j=1,6
 qm=initial%total_water(1);qt=initial%temperature(1);liquid=-123;ice=-123;total=-123;stock=-123
 select case(j)
 case(1);qm=0
 case(2);qm=-1
 case(3);qt=21
 case(4);qm=ieee_value(0d0,ieee_quiet_nan)
 case(5);qt=ieee_value(0d0,ieee_quiet_nan)
 end select
 if(j==6)then
  call query_open_soil58(empty_query_context,qm,qt,liquid,ice,total,stock,status)
 else
  call query_open_soil58(query_context(1),qm,qt,liquid,ice,total,stock,status)
 endif
 if(status==0.or.liquid/=0.or.ice/=0.or.total/=0.or.stock/=0)error stop 'bad stock query published values'
 write(logunit,*)'STOCK_QUERY_REFUSAL59',j,status
 call export_coupled_soil59(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'query mutated accepted state'
enddo
call save_words('after-readonly-controls.bin',after)
do i=start,5
 write(stem,'(a,i0)')'step-',i
 call inspect_coupled_soil59(c,s,ready,generation,clock,temp,mass,eorigin,morigin,exterior,water)
 if(.not.ready)error stop 'invalid committed state'
 h%ready=.true.;h%ports_known=.true.;h%context=identity;h%owner='EXPLICIT_PRESCRIBED_TWO_CELL_TOTAL_WATER59'
 h%water_convention=SP56_ALL_WATER_PHASES;h%generation=int(generation+1);h%t0=clock;h%t1=times(i)
 h%water0=mass;h%face=forcing(1:3,i);h%source_in=forcing(4:5,i);h%source_out=forcing(6:7,i)
 h%water1=mass+h%face(:2)-h%face(2:)+h%source_in-h%source_out
 f%owner='EXPLICIT_KNOWN_PHYSICAL_TWO_CELL_THERMAL_PORTS59';f%liquid_only_known=.true.
 f%boundary_temperature=forcing(8:9,i);f%source_temperature=forcing(10:11,i);f%heat=forcing(12:13,i)
 f%conduction_boundary=forcing(14:15,i);f%boundary_known=.true.;f%source_known=.true.;f%heat_known=.true.;f%conduction_known=.true.
 call export_coupled_soil59(c,s,before,status);if(status/=0)error stop 'before export'
 call save_words(trim(stem)//'-before.bin',before)
 call trial_coupled_soil59(c,s,h,f,policy,control)
 call inspect_trial_coupled_soil59(control,status,available,iterations,calls,cell_status,parent, &
  interface_error,er,mr,increment,used_t,cond_used,cond_final,direct,observed,b,binding,children)
 if(status/=0.or..not.available.or..not.binding%admissible)then
  write(logunit,*)'DIRECT_FAILURE59',i,status,available,iterations,calls,cell_status,parent,interface_error
  flush(logunit)
  error stop 'direct physical coupled trial refused'
 endif
 call export_coupled_soil59(c,direct,reference,status);if(status/=0)error stop 'direct export'
 call save_words(trim(stem)//'-direct.bin',reference)
 call emit_request(trim(stem)//'-direct-request.txt',b%caloric);call emit(trim(stem)//'-direct-ledger.txt',binding%ledger)
 if(i==3)then
  do j=1,18
   badh=h;badf=f;badpolicy=policy
   select case(j)
   case(1);badf%liquid_only_known=.false.
   case(2);badf%heat_known(2)=.false.
   case(3);badf%conduction_known(1)=.false.
   case(4);badf%source_known(1)=.false.
   case(5);badf%boundary_known(2)=.false.
   case(6);badf%boundary_known(1)=.false.
   case(7);badh%context=repeat('0',64)
   case(8);badh%generation=h%generation+1
   case(9);badh%t0=initial%time
   case(10);badh%water0(2)=h%water0(2)+.5d0
   case(11);badh%water1(2)=h%water1(2)+.5d0
   case(12);badf%heat(2)=1d20
   case(13);badpolicy%max_iterations=1
   case(14);badh%source_in(2)=-1
   case(15);deallocate(badh%face)
   case(16);badf%source_temperature(2)=ieee_value(0d0,ieee_quiet_nan)
   case(17);badpolicy%relaxation=0
   case(18);badf%conduction_boundary(1)=1d20
   end select
   call trial_coupled_soil59(c,s,badh,badf,badpolicy,trial)
   call inspect_trial_coupled_soil59(trial,status,available,iterations,calls,cell_status,parent, &
    interface_error,er,mr,increment,used_t,cond_used,cond_final,candidate,observed,b,binding,children)
   if(status==0.or.available.or.binding%admissible.or.binding%ledger%admissible)error stop 'bad parent published candidate'
   write(logunit,*)'RAW_PARENT_REFUSAL59',j,status,iterations,calls,cell_status,parent,interface_error
   flush(logunit)
   if(j==12)then
    if(status/=CS59_CELL.or.calls/=2.or.any(cell_status/=[OS58_OK,OS58_DOMAIN]))error stop 'late child refusal not genuine'
   elseif(j==13)then
    if(status/=CS59_COUPLING.or.calls/=2.or.iterations/=1.or.any(cell_status/=OS58_OK))error stop 'strict coupled refusal not genuine'
    if(interface_error<=real(PE_ENERGY_LIMIT,real128)/64)error stop 'strict coupled control was already converged'
   endif
   write(logunit,'(a,1x,8(i0,1x),2l2,1x,es46.36e4)')'REFUSAL59',j,status,iterations,calls,cell_status,parent,0,available,binding%admissible,interface_error
   write(negative,'(a,i0)')'refusal-',j;call emit(trim(negative)//'-parent.txt',binding%ledger)
   call export_coupled_soil59(c,candidate,words,rc)
   if(rc==0.or.allocated(words))error stop 'bad parent exposed exportable candidate'
   call commit_coupled_soil59(c,s,trial,rc);if(rc==0)error stop 'bad coupled trial committed'
   call export_coupled_soil59(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'late refusal mutated accepted parent'
   call save_words(trim(negative)//'-after.bin',after)
  enddo
  do j=1,17
   damaged=before
   select case(j)
   case(1);damaged(1)=0
   case(2);damaged(2)=2
   case(3);damaged(3)=3
   case(4);damaged(4:11)=0
   case(5);damaged(12)=ieor(damaged(12),1_int64)
   case(6);damaged(14)=ieor(damaged(14),1_int64)
   case(7);damaged(16:17)=0
   case(8);damaged(18:19)=transfer(1.0_real128,damaged(18:19))
   case(9);damaged(20:41)=before(42:63);damaged(42:63)=before(20:41)
   case(10);damaged(34:41)=0
   case(11);damaged(56:63)=0
   case(12);damaged(26)=ieor(damaged(26),1_int64)
   case(13);damaged(48)=ieor(damaged(48),1_int64)
   case(14);damaged(22)=1
   case(15);damaged(22)=1;damaged(44)=1
   case(16);damaged(45)=transfer(ieee_value(0d0,ieee_quiet_nan),damaged(45))
   case(17);damaged=damaged(:62)
   end select
   call import_coupled_soil59(c,damaged,s,status);if(status/=CS59_NATIVE)error stop 'bad composed native admitted'
   write(logunit,*)'NATIVE_REFUSAL59',j,status;write(negative,'(a,i0)')'native-refusal-',j
   call save_words(trim(negative)//'-attempt.bin',damaged)
   call export_coupled_soil59(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'native import partially changed parent'
   call save_words(trim(negative)//'-after.bin',after)
  enddo
 endif
 call trial_coupled_soil59(c,s,h,f,policy,trial)
 call export_coupled_soil59(c,s,after,status);if(status/=0.or.any(before/=after))error stop 'trial mutated committed parent'
 call save_words(trim(stem)//'-after-trial.bin',after)
 call inspect_trial_coupled_soil59(trial,status,available,iterations,calls,cell_status,parent, &
  interface_error,er,mr,increment,used_t,cond_used,cond_final,candidate,observed,b,binding,children)
 if(status/=0.or..not.available.or..not.binding%admissible)error stop 'coupled retry refused'
 call emit_request(trim(stem)//'-request.txt',b%caloric);call emit(trim(stem)//'-ledger.txt',binding%ledger)
 call save_water(trim(stem)//'-water.txt',observed,b,binding)
 open(newunit=u,file=trim(stem)//'-coupling.txt',status='replace')
 write(u,*)iterations,calls,cell_status,parent
 write(u,'(4es27.18e3)')used_t,cond_used,cond_final
 write(u,'(4es46.36e4)')interface_error,er,mr,increment;close(u)
 call observe_exterior_phase_energy13(b%caloric,queried,rc)
 if(rc/=0.or.queried/=increment)error stop 'real exterior observer mismatch'
 if(i==3)then
  do j=1,5
   badq=b%caloric
   select case(j)
   case(1);badq%source_t_known(1,1)=.false.
   case(2);badq%heat_known(2)=.false.
   case(3);badq%conduction_known(2)=.false.
   case(4);badq%conduction_role=PE_LEGACY_APPARENT
   case(5);badq%heat(2)=badq%heat(2)+1
   end select
   queried=-123
   call observe_exterior_phase_energy13(badq,queried,rc)
   if(rc==0.or.queried/=0)error stop 'invalid exterior query published heat'
   write(logunit,*)'EXTERIOR_QUERY_REFUSAL59',j,rc
   call export_coupled_soil59(c,s,after,rc);if(rc/=0.or.any(before/=after))error stop 'exterior query mutated accepted parent'
  enddo
 endif
 do j=1,2
  call inspect_trial_open_soil58(children(j),childstatus,childavailable,childiterations,childparent,ce,cm,child_candidate,ch,cb,cbind)
  if(childstatus/=0.or..not.childavailable.or..not.cbind%admissible)error stop 'valid parent lost actual child'
  write(childstem,'(a,a,i0)')trim(stem),'-child-',j
  call emit_request(trim(childstem)//'-request.txt',cb%caloric);call emit(trim(childstem)//'-ledger.txt',cbind%ledger)
  call save_water(trim(childstem)//'-water.txt',ch,cb,cbind)
  call export_open_soil58(query_context(j),child_candidate,childwords,rc);if(rc/=0)error stop 'actual child export'
  call save_words(trim(childstem)//'-candidate.bin',childwords)
 enddo
 call export_coupled_soil59(c,candidate,words,status);if(status/=0.or.any(words/=reference))error stop 'direct retry native mismatch'
 call save_words(trim(stem)//'-candidate.bin',words)
 call commit_coupled_soil59(c,s,trial,status);if(status/=0)error stop 'valid atomic commit refused'
 call export_coupled_soil59(c,s,words,status);if(status/=0.or.any(words/=reference))error stop 'atomic commit mismatch'
 call save_words(trim(stem)//'-committed.bin',words)
 call commit_coupled_soil59(c,s,trial,status);if(status/=CS59_STATE)error stop 'stale atomic commit accepted'
 call export_coupled_soil59(c,s,after,status);if(status/=0.or.any(words/=after))error stop 'stale commit changed parent'
 call inspect_coupled_soil59(c,s,ready,generation,clock,temp,mass,eorigin,morigin,exterior,water)
 write(logunit,'(a,1x,i0,1x,5es27.18e3,1x,4es46.36e4)')'STATE59',generation,clock,temp,mass,eorigin,morigin,exterior,water
 if(i==2)call save_words('checkpoint.bin',words)
enddo
call save_words('final.bin',words);close(logunit)
contains
"""
 return prefix+helpers
