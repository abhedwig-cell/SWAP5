program captured_native_rwu_precision
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use MOD_arrays,only:fillen
 use swap_exchange
 use MOD_swap_base,only:sw_animo
 use MOD_grid,only:dz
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
 real(real64)::ts,te,tp(2),heat(2),total(2),alpha,tact,tact1,tact2,control(4),parameters(12)
 real(real64),allocatable::heads(:),lrv(:),stress(:),donor(:),upw(:),wanted(:,:),mt(:,:),kt(:,:),captured_dz(:)
 logical::checks(3)
 integer::nl,micro,layers,i,u1,u2,insets,flags(6),trials
 integer,external::getun
 character(32)::mode,assert_capture
 call get_environment_variable('SWAP_OPERATIONAL_B2',mode)
 call get_environment_variable('RWU_ASSERT_CAPTURED',assert_capture)
 sw_animo=1;u1=getun(400,900);u2=getun(u1+1,900)
 call fopens(u1,'reruns.log','new','del');call rdsets(u2,u1,'reruns.dat',insets)
 if(insets/=0)error stop 'fixture disallows reruns'
 close(u1,status='delete');call rdfrom(0,.true.);ts=0;te=0
 call SWAP(0,1,ts,te);call croprotation(2)
 open(81,file='captured.in',status='old')
 read(81,*)nl,micro,layers
 allocate(heads(nl),lrv(nl),stress(nl),donor(nl),upw(nl),wanted(nl,2),mt(431,layers),kt(431,layers),captured_dz(nl))
 read(81,*)captured_dz;read(81,*)heads;read(81,*)lrv;read(81,*)stress;read(81,*)donor;read(81,*)tp
 read(81,*)wanted(:,1);read(81,*)wanted(:,2);read(81,*)control,trials
 read(81,*)flags;read(81,*)parameters;read(81,*)mt;read(81,*)kt;close(81)
 if(any(dz(1:nl)/=captured_dz))error stop 'captured native grid differs'
 if(any([Tol_2,myTolX,TolConv,factor]/=control).or.Ntrial/=trials)error stop 'native controls differ'
 if(any([swAlpTot,swTypeTred,swDoSatRel,swO2EcT,sw_mxdrought,swHydrLift]/=flags))error stop 'native flags differ'
 if(any([RootRadius,RootRadius2,RootXylem,RootCoefA,RootCoefA2,Kroot,Lstem,Lstem_A0,Lstem_A1,PLhalf,CampA,RootEff] &
  /=parameters))error stop 'native constitutive parameters differ'
 if(size(M_table,2)/=layers.or.size(K_table,2)/=layers)error stop 'native soil layer count differs'
 if(any(M_table(1:431,:)/=mt).or.any(K_table(1:431,:)/=kt))error stop 'native initialized MFP tables differ'
 open(91,file='physical.dat',access='stream',form='unformatted',status='replace')
 do i=1,2
  test_branch=0;test_selected_xp=0;test_last_fun_arg=0
  call RWU_micro(2,micro,nl,dz(1:nl),heads,lrv,stress,.false.,tp(i),tact,upw,alpha,tact1,tact2,checks)
  total(i)=sum(upw);heat(i)=sum(upw*4180d0*donor)/8640d0
  write(91)upw,tact,tact1,tact2,alpha,checks,heat(i),test_branch,test_selected_xp,test_last_fun_arg,test_final_fxp
  print *, 'ACTUAL_NATIVE_PAIR',i,tp(i),total(i),heat(i),test_branch,test_selected_xp,test_last_fun_arg,test_final_fxp,checks
  if(trim(assert_capture)=='1')then
   print *, 'CAPTURED_SINK_MAXDIFF',maxval(abs(upw-wanted(:,i)))
   if(any(upw/=wanted(:,i)))error stop 'old native must reproduce actual pair first'
  endif
  if(trim(mode)=='1')then
   if(test_selected_xp/=test_last_fun_arg.or..not.all(checks(1:2)))error stop 'native selected state/checks'
  endif
 enddo
 ! One ordinary demand exercises the native interior root, without a field.
 test_branch=0
 call RWU_micro(2,micro,nl,dz(1:nl),heads,lrv,stress,.false.,.1d0,tact,upw,alpha,tact1,tact2,checks)
 if(.not.all(ieee_is_finite(upw)).or..not.all(checks(1:2)))error stop 'ordinary native root refused'
 if(trim(mode)=='1'.and.test_selected_xp/=test_last_fun_arg)error stop 'ordinary selected state'
 write(91)upw,tact,tact1,tact2,alpha,checks,test_final_fxp
 print *, 'NORMAL_NATIVE_ROOT',sum(upw),sum(upw*4180d0*donor)/8640d0,test_branch,test_final_fxp,checks
 ! Existing tiny-demand proportional route stays literal, without an endpoint.
 test_branch=0
 call RWU_micro(2,micro,nl,dz(1:nl),heads,lrv,stress,.false.,1d-12,tact,upw,alpha,tact1,tact2,checks)
 if(test_branch/=0)error stop 'tiny original route changed'
 write(91)upw,tact,alpha,checks;close(91)
 print *, 'PAIR_TOTAL_DELTA_CMDAY',total(2)-total(1)
 print *, 'PAIR_HEAT_DELTA_W',heat(2)-heat(1)
 print *, 'PASS native initialization only; no dynamic SWAP task'
end program
