"""Tiny actual-production driver, explicit packets and byte-level read-only checks."""
FIELDS = dict(phase='i1', cp='r1', href='r1', t0='r1', t1='r1', solid='r1',
 m0='r2', m1='r2', face='r2', source_in='r2', source_out='r2', source_t='r2',
 boundary_t='r2', transfer='r3', conduction='r1', heat='r1', inventory_known='l2',
 source_t_known='l2', boundary_t_known='l2', solid_known='l1', conduction_known='l1',
 heat_known='l1', transfer_known='l1')

def source():
    # One routine covers every public request field, including allocation/shape.
    scalar = ['tref','tmin','tmax','properties_available','conduction_role','solid_role',
              'phase_owner','conduction_owner']
    snap = '\n'.join('write(u) r%'+k for k in scalar)
    for k in FIELDS:
        snap += f'\nwrite(u) allocated(r%{k})\nif(allocated(r%{k})) then\nwrite(u) shape(r%{k}),r%{k}\nend if'
    read = '\n'.join('read(u,*) r%'+k for k in FIELDS)
    return '''program driver
use iso_fortran_env, only: real64
use ieee_arithmetic, only: ieee_value,ieee_quiet_nan
use mod_phase_energy13
implicit none
type(phase_energy13_request_t) :: r,c
type(phase_energy13_result_t) :: a,b,v
character(len=1024) :: path,attack
integer :: u,p,n
call get_command_argument(1,path)
call load(trim(path),c)
call evaluate_phase_energy13(c,a)
call emit('control-before.txt',a)
call get_command_argument(2,path)
call load(trim(path),r)
call get_command_argument(3,attack)
select case(trim(attack))
case('missing-face'); deallocate(r%face)
case('short-m1'); p=size(r%phase);n=size(r%t0);deallocate(r%m1);allocate(r%m1(p,n+1));r%m1=0
case('missing-availability');deallocate(r%inventory_known)
case('nan-last');r%m1(size(r%phase),size(r%t0))=ieee_value(0._real64,ieee_quiet_nan)
end select
call snapshot('request-before.bin',r)
call evaluate_phase_energy13(r,v)
call snapshot('request-after.bin',r)
call emit('result.txt',v)
call evaluate_phase_energy13(c,b)
call emit('control-retry.txt',b)
contains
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
''' + read + '''
close(u)
end subroutine
subroutine snapshot(path,r)
character(len=*),intent(in) :: path
type(phase_energy13_request_t),intent(in) :: r
integer :: u
open(newunit=u,file=path,access='stream',form='unformatted',status='replace')
''' + snap + '''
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
'''
