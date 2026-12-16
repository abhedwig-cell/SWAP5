"""Reuse literal E13 packet/snapshot/ledger routines around the new binding."""
from tests.nomacro_energy13.driver import source as original_source


def source():
    tail=original_source().split('\ncontains\n',1)[1]
    prefix='''program driver56
use iso_fortran_env,only:real64
use mod_phase_energy13
use mod_soil_phase_inventory_binding56
implicit none
type(phase_energy13_request_t)::r,c
type(hydraulic_inventory56_t)::h,hc
type(soil_phase_observation56_t)::b,bc
type(soil_phase_binding56_result_t)::v,retry
character(len=1024)::path
integer::i,j,n,u
call get_command_argument(1,path);call load(trim(path),c)
n=size(c%t0);allocate(hc%water0(n),hc%water1(n))
hc%ports_known=.true.;allocate(hc%face(n+1),hc%source_in(n),hc%source_out(n))
hc%face=0;hc%source_in=0;hc%source_out=0
hc%ready=.true.;hc%context=repeat('a',64);hc%owner='manufactured-control-water-receipt'
hc%generation=7;hc%water_convention=SP56_ALL_WATER_PHASES;hc%t0=.125d0;hc%t1=.25d0
hc%water0=0;hc%water1=0
do j=1,n
 do i=1,size(c%phase)
  if(c%phase(i)==PE_DRY_GAS)cycle
  hc%water0(j)=hc%water0(j)+c%m0(i,j);hc%water1(j)=hc%water1(j)+c%m1(i,j)
  hc%source_in(j)=hc%source_in(j)+c%source_in(i,j);hc%source_out(j)=hc%source_out(j)+c%source_out(i,j)
 enddo
enddo
do j=1,n+1
 do i=1,size(c%phase)
  if(c%phase(i)==PE_DRY_GAS)cycle
  hc%face(j)=hc%face(j)+c%face(i,j)
 enddo
enddo
bc%ready=.true.;bc%partition_known=.true.;bc%context=hc%context
bc%owner='manufactured-explicit-phase-inventory';bc%generation=7;bc%t0=hc%t0;bc%t1=hc%t1
bc%caloric=c
call evaluate_soil_phase_binding56(hc,bc,v)
if(.not.v%admissible)error stop 'control binding failed'
call emit_binding('control-binding-before.txt',v);call emit('control-before.txt',v%ledger)
call get_command_argument(2,path);call load(trim(path),r)
call get_command_argument(3,path);call load_binding(trim(path),h,b)
b%caloric=r
call snapshot('phase-before.bin',b%caloric);call snapshot_binding('binding-before.bin',h,b)
! Reuse a previously admissible output to test rejection clears that result.
call evaluate_soil_phase_binding56(h,b,v)
call snapshot('phase-after.bin',b%caloric);call snapshot_binding('binding-after.bin',h,b)
call emit_binding('binding-result.txt',v);call emit('parent-result.txt',v%ledger)
call evaluate_soil_phase_binding56(hc,bc,retry)
call emit_binding('control-binding-retry.txt',retry);call emit('control-retry.txt',retry%ledger)
contains
subroutine load_binding(path,h,b)
character(*),intent(in)::path
type(hydraulic_inventory56_t),intent(out)::h
type(soil_phase_observation56_t),intent(out)::b
integer::u,n
open(newunit=u,file=path,status='old',action='read')
read(u,*)n,h%ready,h%ports_known,b%ready,b%partition_known,h%water_convention
read(u,*)h%t0,h%t1,h%generation
read(u,*)b%t0,b%t1,b%generation
read(u,'(a)')h%context
read(u,'(a)')b%context
read(u,'(a)')h%owner
read(u,'(a)')b%owner
allocate(h%water0(n),h%water1(n),h%face(n+1),h%source_in(n),h%source_out(n))
read(u,*)h%water0;read(u,*)h%water1
read(u,*)h%face;read(u,*)h%source_in;read(u,*)h%source_out
close(u)
end subroutine
subroutine snapshot_binding(path,h,b)
character(*),intent(in)::path
type(hydraulic_inventory56_t),intent(in)::h
type(soil_phase_observation56_t),intent(in)::b
integer::u
open(newunit=u,file=path,access='stream',form='unformatted',status='replace')
write(u)h%ready,h%ports_known,h%context,h%owner,h%generation,h%water_convention,h%t0,h%t1
write(u)b%ready,b%partition_known,b%context,b%owner,b%generation,b%t0,b%t1
write(u)allocated(h%water0);if(allocated(h%water0))write(u)shape(h%water0),h%water0
write(u)allocated(h%water1);if(allocated(h%water1))write(u)shape(h%water1),h%water1
write(u)allocated(h%face);if(allocated(h%face))write(u)shape(h%face),h%face
write(u)allocated(h%source_in);if(allocated(h%source_in))write(u)shape(h%source_in),h%source_in
write(u)allocated(h%source_out);if(allocated(h%source_out))write(u)shape(h%source_out),h%source_out
close(u)
end subroutine
subroutine emit_binding(path,v)
character(*),intent(in)::path
type(soil_phase_binding56_result_t),intent(in)::v
integer::u
open(newunit=u,file=path,status='replace')
write(u,*)v%status,v%parent_status,v%admissible,v%soil_freezing_curve_qualified,v%whole_swap_energy_qualified
write(u,'(es46.36e4)')v%maximum_binding_residual
write(u,'(es46.36e4)')v%maximum_port_residual
write(u,'(es46.36e4)')v%maximum_hydraulic_residual
if(allocated(v%binding0))write(u,'(*(es46.36e4,1x))')v%binding0
if(allocated(v%binding1))write(u,'(*(es46.36e4,1x))')v%binding1
if(allocated(v%binding_face))write(u,'(*(es46.36e4,1x))')v%binding_face
if(allocated(v%binding_source_in))write(u,'(*(es46.36e4,1x))')v%binding_source_in
if(allocated(v%binding_source_out))write(u,'(*(es46.36e4,1x))')v%binding_source_out
if(allocated(v%hydraulic_balance))write(u,'(*(es46.36e4,1x))')v%hydraulic_balance
if(.not.v%admissible.and.v%ledger%admissible)error stop 'rejected binding leaked admissible ledger'
close(u)
end subroutine
'''
    result=prefix+tail
    assert result.endswith(tail)
    return result
