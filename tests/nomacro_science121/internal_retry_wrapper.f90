! Qualification observer only. No default or original physical equation changes.
subroutine energy08_temperature(task)bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')
 use iso_c_binding,only:c_int,c_int8_t
 use iso_fortran_env,only:int8
 use mod_energy24_original_temperature,only:energy24_try_temperature,E14_OK
 use mod_soiltemperature,only:get_b1_private105,tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
 use mod_canopy_state24,only:snapshot_export26
 use mod_grid,only:numnod
 use mod_re_global,only:qrosum
 use variables,only:theta,thetm1,t1900,dt,q,qtop,qrot,qimmob
 implicit none
 integer(c_int),intent(in)::task
 integer(c_int)::status
 logical,parameter::OMIT121=.false.
 logical,save::done121=.false.
 integer(c_int8_t),allocatable,target::private0(:),private1(:)
 real(8)::root121
 integer::u,s
 logical::private_equal,thermal_equal,water_equal,canopy_equal
 if(task==2.and..not.done121.and.qrosum/=0d0)then
  call capture121('BEFORE',private0)
  root121=qrosum;qrosum=2d0*root121
  call energy24_try_temperature(task,status)
  qrosum=root121
  call capture121('REFUSED',private1)
  private_equal=size(private0)==size(private1)
  if(private_equal)private_equal=all(private0==private1)
  thermal_equal=same_file121('THERMAL_BEFORE.bin','THERMAL_REFUSED.bin')
  water_equal=same_file121('WATER_BEFORE.bin','WATER_REFUSED.bin')
  canopy_equal=same_file121('CANOPY_BEFORE.bin','CANOPY_REFUSED.bin')
  open(newunit=u,file='INTERNAL_RETRY121.txt',status='new',action='write')
  write(u,'(a,1x,i0,4(1x,es26.17e3),4(1x,l1),2(1x,i0))')'REFUSAL121',status,t1900,dt,root121,2d0*root121, &
   private_equal,thermal_equal,water_equal,canopy_equal,size(private0),size(private1)
  flush(u)
  if(status/=2006)error stop 'Expected actual late original root-owner thermal refusal'
  if(.not.thermal_equal.or..not.water_equal.or..not.canopy_equal)error stop 'Internal managed physical state not restored'
  if(OMIT121)then
   if(private_equal)error stop 'Omitted private restore did not discriminate actual B1 memory'
   write(u,'(a)')'OMITTED_PRIVATE_RESTORE121_DETECTED';close(u)
   error stop 'Qualification negative control: actual B1 rollback deliberately omitted'
  endif
  if(.not.private_equal)error stop 'Internal opaque numeric B1 state not restored'
  call energy24_try_temperature(task,status)
  write(u,'(a,1x,i0,2(1x,es26.17e3))')'DIRECT_RETRY121',status,t1900,dt
  close(u);done121=.true.
 else
  call energy24_try_temperature(task,status)
 endif
 if(status/=E14_OK)then
  write(*,'(a,i0)')'ENERGY08_REFUSAL ',status
  error stop 'Energy08 physical step refused; thermal state restored and accepted checkpoints remain authoritative'
 endif
contains
 subroutine capture121(label,body)
  character(*),intent(in)::label
  integer(c_int8_t),allocatable,target,intent(out)::body(:)
  integer::unit,st
  call get_b1_private105(body,st)
  if(st/=0)error stop 'Actual B1 private capture unavailable'
  open(newunit=unit,file='B1_'//label//'.bin',status='new',access='stream',form='unformatted',action='write')
  write(unit)body;close(unit)
  open(newunit=unit,file='THERMAL_'//label//'.bin',status='new',access='stream',form='unformatted',action='write')
  write(unit)tsoil(1:numnod),heacon(1:numnod),heacap(1:numnod),tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
  close(unit)
  open(newunit=unit,file='WATER_'//label//'.bin',status='new',access='stream',form='unformatted',action='write')
  write(unit)theta(1:numnod),thetm1(1:numnod),q(1:numnod),qtop,qrot(1:numnod),qimmob(1:numnod),qrosum,t1900,dt
  close(unit)
  open(newunit=unit,file='CANOPY_'//label//'.bin',status='new',access='stream',form='unformatted',action='write')
  call snapshot_export26(unit);close(unit)
 end subroutine
 logical function same_file121(first,second)result(same)
  character(*),intent(in)::first,second
  integer(int8),allocatable::a(:),b(:)
  integer::unit,n,m
  inquire(file=first,size=n);inquire(file=second,size=m)
  same=.false.;if(n/=m.or.n<1)return
  allocate(a(n),b(m))
  open(newunit=unit,file=first,status='old',access='stream',form='unformatted',action='read');read(unit)a;close(unit)
  open(newunit=unit,file=second,status='old',access='stream',form='unformatted',action='read');read(unit)b;close(unit)
  same=all(a==b)
 end function
end subroutine
