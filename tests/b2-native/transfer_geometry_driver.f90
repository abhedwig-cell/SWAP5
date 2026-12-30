program transfer_geometry_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_atmospheric_transfer
 use mod_b2_atmospheric_transfer_old,only:old_p=>b2_transfer_parameters_t,old_y=>b2_transfer_result_t, &
  old_trial=>trial_b2_atmospheric_transfer,old_reference=>trial_b2_atmospheric_transfer_reference
 implicit none
 type(b2_transfer_parameters_t)::p,bad
 type(old_p)::op
 type(b2_transfer_result_t)::a,b,c,r
 type(old_y)::o
 type(b2_transfer_geometry_t)::g,empty,cheap
 real(real64)::air,qa,tn,qn,ignored(4),t0,t1,t2,t3,t4,total,prep0,prep1
 integer::n,i,u,v,status,j,k,repeats
 character(512)::path,arg
 character(8192)::line
 call get_command_argument(1,path);call get_command_argument(2,arg);read(arg,*)repeats
 open(newunit=u,file=trim(path),status='old')
 read(u,*)n
 do i=1,n
  read(u,'(a)')line
  read(line,*)p,air,qa,tn,qn;read(line,*)op,ignored
  call old_trial(op,air,qa,tn,qn,o)
  call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,a)
  if(any(words(a)/=old_words(o)))then
   write(*,*)'OLD_DEFAULT_MISMATCH',i;error stop 'changed original native words'
  endif
  call old_reference(op,air,qa,tn,qn,o)
  call trial_b2_atmospheric_transfer_reference(p,air,qa,tn,qn,r)
  if(any(words(r)/=old_words(o)))error stop 'changed original bisection words'
  call prepare_b2_transfer_geometry(p,g,status)
  if(status/=B2_TRANSFER_OK)error stop 'actual preparation refused'
  call prepare_b2_transfer_geometry(p,cheap,status,paired_quadrature=.false.)
  if(status/=B2_TRANSFER_OK)error stop 'cheap geometry refused'
  call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,b,cheap)
  if(any(words(a)/=words(b)))error stop 'cheap constants changed native words'
  call trial_b2_atmospheric_transfer_reference(p,air,qa,tn,qn,b,g)
  if(any(words(r)/=words(b)))error stop 'prepared bisection changed native words'
  call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,b,g)
  if(any(words(a)/=words(b)))then
   write(*,*)'PREPARED_MISMATCH',i;write(*,*)words(a);write(*,*)words(b)
   error stop 'paired quadrature changed native words'
  endif
  call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,c,empty)
  if(c%produced.or.c%status/=B2_TRANSFER_INPUT)error stop 'unprepared geometry accepted'
  do j=1,17
   bad=p
   select case(j)
   case(1);bad%height_m=nearest(bad%height_m,1d0)
   case(2);bad%reference_height_m=nearest(bad%reference_height_m,1d0)
   case(3);bad%source_height_m=nearest(bad%source_height_m,1d0)
   case(4);bad%wind_m_s=nearest(bad%wind_m_s,1d0)
   case(5);bad%lai=nearest(bad%lai,1d0)
   case(6);bad%stem_area_index=nearest(bad%stem_area_index,1d0)
   case(7);bad%leaf_width_m=nearest(bad%leaf_width_m,1d0)
   case(8);bad%leaf_drag=nearest(bad%leaf_drag,1d0)
   case(9);bad%beta_neutral_max=nearest(bad%beta_neutral_max,1d0)
   case(10);bad%ground_z0m_m=nearest(bad%ground_z0m_m,1d0)
   case(11);bad%ground_z0h_m=nearest(bad%ground_z0h_m,1d0)
   case(12);bad%blh_m=nearest(bad%blh_m,1d0)
   case(13);bad%ground_air_layer_reference_m=nearest(bad%ground_air_layer_reference_m,1d0)
   case(14);bad%beta_lower=nearest(bad%beta_lower,1d0)
   case(15);bad%beta_upper=nearest(bad%beta_upper,1d0)
   case(16);bad%canopy_active=.not.bad%canopy_active
   case(17);bad%bonan_ground_and_beta=.not.bad%bonan_ground_and_beta
   end select
   call trial_b2_atmospheric_transfer(bad,air,qa,tn,qn,c,g)
   if(c%produced.or.c%status/=B2_TRANSFER_INPUT)error stop 'stale geometry accepted'
  enddo
  bad=p;bad%wind_m_s=ieee_value(0d0,ieee_quiet_nan)
  call trial_b2_atmospheric_transfer(bad,air,qa,tn,qn,c,g)
  if(c%produced)error stop 'nonfinite stale input'
  ! A failed trial must not poison the immutable prepared geometry.
  call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,c,g)
  if(any(words(a)/=words(c)))error stop 'retry changed prepared context'
  if(.not.a%produced)error stop 'accepted atmospheric request failed replay'
  print *, 'ACTUAL_NATIVE',i,a%ra,a%rb,a%rf,a%inv_obukhov_m
  call cpu_time(prep0)
  do k=1,1000
   call prepare_b2_transfer_geometry(p,g,status)
   if(status/=B2_TRANSFER_OK)error stop 'repeat constructor'
  enddo
  call cpu_time(prep1)
  total=0;call cpu_time(t0)
  do k=1,repeats
   call old_trial(op,air,qa,tn,qn,o);total=total+o%ra
  enddo
  call cpu_time(t1)
  do k=1,repeats
   call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,a);total=total+a%ra
  enddo
  call cpu_time(t2)
  do k=1,repeats
   call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,b,g);total=total+b%ra
  enddo
  call cpu_time(t3)
  do k=1,repeats
   call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,b,cheap);total=total+b%ra
  enddo
  call cpu_time(t4)
  print *, 'GEOMETRY_TIMING',i,repeats,t1-t0,t2-t1,t3-t2,t4-t3,1000,prep1-prep0,total
 enddo
 close(u)
 write(*,'(a)')'TRANSFER_GEOMETRY=PASS'
contains
 function words(y)result(v)
  type(b2_transfer_result_t),intent(in)::y
  integer(int64)::v(31)
  v(:23)=transfer([y%ra,y%rb,y%rf,y%ustar,y%inv_obukhov_m,y%beta,y%displacement_m,y%schmidt, &
   y%source_height_m,y%reference_height_m,y%stability_residual,y%above_scalar_resistance,y%inside_scalar_resistance, &
   y%canopy_top_wind_m_s,y%reference_zeta,y%blh_m,y%beta_unbounded,y%ground_layer_height_m,y%ground_layer_wind_m_s, &
   y%ground_log_resistance,y%ground_canopy_resistance,real(y%status,real64),real(y%iterations,real64)],[0_int64],23)
  v(24:)=[merge(1_int64,0_int64,y%produced),merge(1_int64,0_int64,y%extended_stable), &
   merge(1_int64,0_int64,y%outside_hf_range),merge(1_int64,0_int64,y%reference_within_blh), &
   merge(1_int64,0_int64,y%bonan_ground_layer_active),merge(1_int64,0_int64,y%beta_was_bounded), &
   merge(1_int64,0_int64,y%sparse_beta_extension),0_int64]
 end function
 function old_words(y)result(v)
  type(old_y),intent(in)::y
  integer(int64)::v(31)
  v(:23)=transfer([y%ra,y%rb,y%rf,y%ustar,y%inv_obukhov_m,y%beta,y%displacement_m,y%schmidt, &
   y%source_height_m,y%reference_height_m,y%stability_residual,y%above_scalar_resistance,y%inside_scalar_resistance, &
   y%canopy_top_wind_m_s,y%reference_zeta,y%blh_m,y%beta_unbounded,y%ground_layer_height_m,y%ground_layer_wind_m_s, &
   y%ground_log_resistance,y%ground_canopy_resistance,real(y%status,real64),real(y%iterations,real64)],[0_int64],23)
  v(24:)=[merge(1_int64,0_int64,y%produced),merge(1_int64,0_int64,y%extended_stable), &
   merge(1_int64,0_int64,y%outside_hf_range),merge(1_int64,0_int64,y%reference_within_blh), &
   merge(1_int64,0_int64,y%bonan_ground_layer_active),merge(1_int64,0_int64,y%beta_was_bounded), &
   merge(1_int64,0_int64,y%sparse_beta_extension),0_int64]
 end function
end program
