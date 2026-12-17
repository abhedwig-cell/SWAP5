program rwu_endpoint_component
 use iso_fortran_env,only:real64
 use MOD_arrays,only:fillen
 use swap_exchange
 use MOD_swap_base,only:sw_animo
 use MOD_grid,only:numnod,dz
 use MOD_cropdevelopment,only:croprotation
 use mod_RWU_micro
 implicit none
 interface
  subroutine SWAP(iCaller,iTask,tstart_in,tend_in,swp_file,outfile,toswap,fromswap)
   use swap_exchange
   use MOD_arrays,only:fillen
   integer,intent(in)::iCaller,iTask
   real(8),intent(inout)::tstart_in,tend_in
   character(len=fillen),optional,intent(in)::swp_file,outfile
   type(swap_input),optional,intent(in)::toswap
   type(swap_output),optional,intent(out)::fromswap
  end subroutine
 end interface
 real(real64)::ts,te,tp(2),heat(2),total(2),alpha,tact,tact1,tact2
 real(real64),allocatable::heads(:),lrv(:),stress(:),donor(:),upw(:),wanted(:,:)
 logical::checks(3)
 integer::nl,i,u1,u2,insets,j
 integer,external::getun
 character(16)::mode
 call get_environment_variable('SWAP_OPERATIONAL_B2',mode)
 if(trim(mode)=='1')then
  mode='ON'
 else
  mode='OFF'
 endif
 sw_animo=1
 u1=getun(400,900);u2=getun(u1+1,900)
 call fopens(u1,'reruns.log','new','del')
 call rdsets(u2,u1,'reruns.dat',insets)
 if(insets/=0)error stop 'fixture disallows reruns'
 close(u1,status='delete')
 call rdfrom(0,.true.)
 ts=0;te=0
 call SWAP(0,1,ts,te)
 ! Native first-day crop preparation only: task2 time loop is NEVER called.
 call croprotation(2)
 if(.not.allocated(M_table))error stop 'native init did not produce M table'
 open(81,file='captured.in',status='old')
 read(81,*)nl
 allocate(heads(nl),lrv(nl),stress(nl),donor(nl),upw(nl),wanted(nl,2))
 read(81,*)heads;read(81,*)lrv;read(81,*)stress;read(81,*)donor;read(81,*)tp
 read(81,*)wanted(:,1);read(81,*)wanted(:,2)
 close(81)
 open(91,file='physical.dat',access='stream',form='unformatted',status='replace')
 do i=1,2
  test_branch=0;test_refreshes=0
  call RWU_micro(2,1,nl,dz(1:nl),heads,lrv,stress,.false.,tp(i),tact,upw,alpha,tact1,tact2,checks)
  total(i)=sum(upw);heat(i)=sum(upw*4180d0*donor)/8640d0
  write(91)upw,tact,tact1,tact2,alpha,checks,heat(i),test_branch,test_selected_xp,test_last_fun_arg
  print *, 'ACTUAL_PAIR',i,tp(i),total(i),heat(i),test_branch,test_selected_xp,test_last_fun_arg,test_refreshes,checks
  if(trim(mode)=='ON')then
   if(test_selected_xp/=test_last_fun_arg)error stop 'selected endpoint state not current'
   if(.not.all(checks(1:2)))error stop 'native convergence check refused'
  else
   print *, 'CAPTURED_SINK_MAXDIFF',maxval(abs(upw-wanted(:,i)))
   if(any(upw/=wanted(:,i)))error stop 'OFF must reproduce captured native pair first'
  endif
 enddo
 ! Existing tiny-demand native branch must not take endpoint refreshes.
 test_refreshes=0
 call RWU_micro(2,1,nl,dz(1:nl),heads,lrv,stress,.false.,1d-12,tact,upw,alpha,tact1,tact2,checks)
 if(test_refreshes/=0)error stop 'nonendpoint branch refreshed'
 write(91)upw,tact,alpha,checks
 close(91)
 print *, 'PAIR_HEAT_DELTA_W',heat(2)-heat(1)
 print *, 'PASS native init-only captured root component; zero dynamic model tasks'
end program
