! Diagnostic reproduction of actual Helsinki Jan1 10h solver trial points.
! Meteorological inputs and geometry are copied verbatim from native v24 trace.
! The former u_star**2 source is retained as a negative control. These actual
! inputs now require a finite flux/length-consistent native root, not fitting.
program transfer_actual_probe
 use iso_fortran_env,only:real64
 use mod_b2_atmospheric_transfer
 implicit none
 type(b2_transfer_parameters_t)::p
 type(b2_transfer_result_t)::y,reference
 real(real64),parameter::air=-14.234825818511183d0,q=.00099711096845567226d0,donor=-13.082937104572292d0
 real(real64)::node,tvref,tvnode,flux,theta_star,length
 integer::j
 p%height_m=10;p%reference_height_m=27.834877252856842d0;p%source_height_m=7.8966666666666665d0
 p%wind_m_s=5.2033803621909209d0;p%lai=.22306577403549999d0;p%leaf_width_m=.05d0
 p%blh_m=390.485595703125d0
 do j=0,4
  node=air+real(j,real64)/4*(donor-air)
  call trial_b2_atmospheric_transfer(p,air,q,node,q,y)
  call trial_b2_atmospheric_transfer_reference(p,air,q,node,q,reference)
  print '(a,i2,es25.16,2i8)','ACTUAL_TRIAL ',j,node,y%status,reference%status
  print '(a,7es25.16,l3)','OPT ',y%ra,y%rf,y%beta,y%inv_obukhov_m,y%ustar,y%reference_zeta, &
   y%stability_residual,y%outside_hf_range
  print '(a,7es25.16,l3)','REF ',reference%ra,reference%rf,reference%beta,reference%inv_obukhov_m, &
   reference%ustar,reference%reference_zeta,reference%stability_residual,reference%outside_hf_range
  if(.not.y%produced.or..not.reference%produced)error stop 'actual finite transfer root refused'
  if(j>0)then
   tvref=(air+273.15d0)*(1+.609133d0*q);tvnode=(node+273.15d0)*(1+.609133d0*q)
   flux=(tvnode-tvref)/y%ra;theta_star=-flux/y%ustar
   length=y%ustar**2*tvref/(.4d0*9.80665d0*theta_star)
   if(abs(y%inv_obukhov_m*length-1)>1d-10)error stop 'A29 flux/length dimensions inconsistent'
  endif
  if(abs(y%ra-reference%ra)>1d-10*max(1d0,y%ra))error stop 'actual solver/reference disagreement'
 enddo
 print '(a)','ACTUAL_TRANSFER_FLUX_LENGTH=PASS'
end program
