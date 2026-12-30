program transfer_actual_compare
 use iso_fortran_env,only:real64
 use mod_b2_atmospheric_transfer
 implicit none
 type(b2_transfer_parameters_t)::p
 type(b2_transfer_result_t)::a,b
 integer::n,i,j,u
 real(real64)::air,q,tn,qn,relative,t0,t1,t2,maxrelative
 character(512)::path
 call get_command_argument(1,path);open(newunit=u,file=trim(path),status='old')
 read(u,*)n;maxrelative=0
 do i=1,n
  read(u,*)p%height_m,p%reference_height_m,p%source_height_m,p%wind_m_s,p%lai, &
   p%leaf_width_m,p%blh_m,air,q,tn,qn
  call cpu_time(t0)
  call trial_b2_atmospheric_transfer_reference(p,air,q,tn,qn,a)
  call cpu_time(t1)
  do j=1,10
   call trial_b2_atmospheric_transfer(p,air,q,tn,qn,b)
  enddo
  call cpu_time(t2)
  if(.not.a%produced.or..not.b%produced)then
   print *,'TRANSFER_STATUS_DIFFERENCE',i,a%status,b%status;stop 1
  endif
  relative=maxval(abs([a%ra-b%ra,a%rb-b%rb,a%rf-b%rf,a%ustar-b%ustar])/ &
      max(1d-20,abs([a%ra,a%rb,a%rf,a%ustar])))
  maxrelative=max(maxrelative,relative)
  if(relative>1d-8)then
   print *,'TRANSFER_VALUE_DIFFERENCE',i,relative;stop 2
  endif
  if(abs(a%inv_obukhov_m-b%inv_obukhov_m)>1d-10*max(1d0,abs(a%inv_obukhov_m)))stop 3
  write(*,'(i0,11(1x,es24.16))')i,a%ra,b%ra,a%rb,b%rb,a%rf,b%rf,a%inv_obukhov_m,b%inv_obukhov_m,relative,t1-t0,(t2-t1)/10
 enddo
 close(u)
 print *,'ACTUAL_TRANSFER_REFERENCE_COMPARISON_PASS',n,maxrelative
end program
