program transfer_cache_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_atmospheric_transfer
 use mod_operational_b2_transfer_cache
 implicit none
 type(b2_transfer_parameters_t)::p,p0,badp
 type(b2_transfer_geometry_t)::g,stale
 type(operational_transfer_cache_t)::cache
 type(operational_transfer_cache_counts_t)::counts
 type(b2_transfer_result_t)::a,b
 real(real64)::nodes(5)=[20d0,18d0,22d0,20d0,20d0],qs(5)=[.009d0,.009d0,.009d0,.012d0,.009d0],nan,air,qa,tn,qn
 integer::i,j,k,st,u,n
 character(512)::actual_path
 p%height_m=10;p%reference_height_m=31;p%source_height_m=(2d0/3+.123d0)*10
 p%wind_m_s=2.2d0;p%lai=3.88d0;p%leaf_width_m=.05d0;p%blh_m=12
 do k=1,4
  if(k==2)then
   p%bonan_ground_and_beta=.true.;p%ground_air_layer_reference_m=.25d0;p%blh_m=1000
  elseif(k==4)then
   p%canopy_active=.false.;p%height_m=0;p%source_height_m=0;p%lai=0;p%stem_area_index=0;p%leaf_width_m=0
  endif
  if(k==1)then
   call construct_operational_transfer_cache(p,20d0,.009d0,cache,st)
  else
   call prepare_b2_transfer_geometry(p,g,st,paired_quadrature=k/=3)
   if(st/=0)stop 1
   call construct_operational_transfer_cache(p,20d0,.009d0,cache,st,g)
  endif
  if(st/=0)stop 2
  do i=1,5
   do j=1,3
    call query_operational_transfer_cache(cache,nodes(i),qs(i),a)
    if(k==1)then
     call trial_b2_atmospheric_transfer(p,20d0,.009d0,nodes(i),qs(i),b)
    else
     call trial_b2_atmospheric_transfer(p,20d0,.009d0,nodes(i),qs(i),b,g)
    endif
    call same(a,b)
    if(.not.a%produced)stop 3
   enddo
   call words(a)
  enddo
  call observe_operational_transfer_cache(cache,counts)
  if(counts%requests/=15.or.counts%hits/=11.or.counts%native_calls/=4.or.counts%constructor_native_calls/=1)stop 4
 enddo
 ! Constructor snapshots own all values, including optional private geometry.
 p%canopy_active=.true.;p%height_m=10;p%lai=3.88d0;p%leaf_width_m=.05d0
 p%source_height_m=(2d0/3+.123d0)*10
 call prepare_b2_transfer_geometry(p,g,st)
 p0=p;call construct_operational_transfer_cache(p,20d0,.009d0,cache,st,g)
 p%wind_m_s=100;g=b2_transfer_geometry_t()
 call query_operational_transfer_cache(cache,18d0,.009d0,a)
 call prepare_b2_transfer_geometry(p0,g,st)
 call trial_b2_atmospheric_transfer(p0,20d0,.009d0,18d0,.009d0,b,g);call same(a,b)
 ! Stale geometry and invalid fixed parameters never yield a cached success.
 stale=g;badp=p0;badp%lai=p0%lai+.001d0
 call construct_operational_transfer_cache(badp,20d0,.009d0,cache,st,stale)
 if(st==0)stop 5
 do j=1,2
  call query_operational_transfer_cache(cache,18d0,.009d0,a)
  call trial_b2_atmospheric_transfer(badp,20d0,.009d0,18d0,.009d0,b,stale);call same(a,b)
 enddo
 call no_hits(2_int64)
 stale=b2_transfer_geometry_t()
 call construct_operational_transfer_cache(p0,20d0,.009d0,cache,st,stale)
 if(st==0)stop 15
 call query_operational_transfer_cache(cache,18d0,.009d0,a)
 call trial_b2_atmospheric_transfer(p0,20d0,.009d0,18d0,.009d0,b,stale);call same(a,b);call no_hits(1_int64)
 badp=p0;badp%wind_m_s=0
 call construct_operational_transfer_cache(badp,20d0,.009d0,cache,st)
 if(st==0)stop 6
 call query_operational_transfer_cache(cache,20d0,.009d0,a)
 call trial_b2_atmospheric_transfer(badp,20d0,.009d0,20d0,.009d0,b);call same(a,b);call no_hits(1_int64)
 ! Failed/nonfinite queries always execute the same native law, never hit.
 call construct_operational_transfer_cache(p0,20d0,.009d0,cache,st)
 nan=ieee_value(0d0,ieee_quiet_nan)
 do j=1,2
  call query_operational_transfer_cache(cache,nan,.009d0,a)
  call trial_b2_atmospheric_transfer(p0,20d0,.009d0,nan,.009d0,b);call same(a,b)
 enddo
 call no_hits(2_int64)
 ! IEEE -0 keys are distinct for BOTH query coordinates.
 call construct_operational_transfer_cache(p0,0d0,.009d0,cache,st)
 call query_operational_transfer_cache(cache,0d0,.009d0,a)
 call query_operational_transfer_cache(cache,-0d0,.009d0,b);call same(a,b)
 call query_operational_transfer_cache(cache,0d0,.009d0,b);call same(a,b);call zero_keys()
 call construct_operational_transfer_cache(p0,20d0,0d0,cache,st)
 call query_operational_transfer_cache(cache,20d0,0d0,a)
 call query_operational_transfer_cache(cache,20d0,-0d0,b);call same(a,b)
 call query_operational_transfer_cache(cache,20d0,0d0,b);call same(a,b);call zero_keys()
 call construct_operational_transfer_cache(p0,20d0,0d0,cache,st)
 call query_operational_transfer_cache(cache,20d0,nearest(0d0,1d0),a)
 call trial_b2_atmospheric_transfer(p0,20d0,0d0,20d0,nearest(0d0,1d0),b);call same(a,b)
 call query_operational_transfer_cache(cache,20d0,nearest(0d0,1d0),b);call same(a,b)
 call observe_operational_transfer_cache(cache,counts)
 if(counts%native_calls/=1.or.counts%hits/=1)stop 16
 ! Ring eviction is a numerical miss, not an interpolation or changed result.
 call construct_operational_transfer_cache(p0,20d0,.009d0,cache,st)
 do j=1,10
  i=merge(j,1,j<=9)
  call query_operational_transfer_cache(cache,20d0+.001d0*i,.009d0,a)
  call trial_b2_atmospheric_transfer(p0,20d0,.009d0,20d0+.001d0*i,.009d0,b);call same(a,b)
 enddo
 call no_hits(10_int64)
 print '(a)','PASS full21real/2integer/7logical result words; cache hits, ownership, stale/NaN/-0/eviction guards'
 print '(a)','REPEATED_COMPONENT: 60queries; 44hits; 16query-native-calls +4constructor-native-calls (not whole-model timing)'
 call get_command_argument(1,actual_path)
 if(len_trim(actual_path)>0)then
  open(newunit=u,file=trim(actual_path),status='old',action='read');read(u,*)n
  do i=1,n
   read(u,*)p,air,qa,tn,qn
   call prepare_b2_transfer_geometry(p,g,st)
   if(st/=0)stop 17
   call construct_operational_transfer_cache(p,air,qa,cache,st,g)
   if(st/=0)stop 18
   do j=1,4
    call query_operational_transfer_cache(cache,tn,qn,a)
    call trial_b2_atmospheric_transfer(p,air,qa,tn,qn,b,g);call same(a,b)
    if(.not.a%produced)stop 19
   enddo
   call observe_operational_transfer_cache(cache,counts)
   if(counts%requests/=4.or.counts%hits/=3.or.counts%native_calls/=1.or.counts%constructor_native_calls/=1)stop 20
   print '(a,i0)','RETAINED_NATIVE_REQUEST ',i;call words(a)
  enddo
  close(u);print '(a,i0)','PASS retained public native transfer requests ',n
 endif
contains
 function pack(y)result(v)
  type(b2_transfer_result_t),intent(in)::y
  real(real64)::v(21)
  v=[y%ra,y%rb,y%rf,y%ustar,y%inv_obukhov_m,y%beta,y%displacement_m,y%schmidt, &
   y%source_height_m,y%reference_height_m,y%stability_residual,y%above_scalar_resistance,y%inside_scalar_resistance, &
   y%canopy_top_wind_m_s,y%reference_zeta,y%blh_m,y%beta_unbounded,y%ground_layer_height_m,y%ground_layer_wind_m_s, &
   y%ground_log_resistance,y%ground_canopy_resistance]
 end function
 function flags(y)result(v)
  type(b2_transfer_result_t),intent(in)::y
  logical::v(7)
  v=[y%produced,y%extended_stable,y%outside_hf_range,y%reference_within_blh, &
      y%bonan_ground_layer_active,y%beta_was_bounded,y%sparse_beta_extension]
 end function
 subroutine same(x,y)
  type(b2_transfer_result_t),intent(in)::x,y
  if(x%status/=y%status.or.x%iterations/=y%iterations)stop 10
  if(any(flags(x).neqv.flags(y)))stop 11
  if(any(transfer(pack(x),[0_int64],21)/=transfer(pack(y),[0_int64],21)))stop 12
 end subroutine
 subroutine words(y)
  type(b2_transfer_result_t),intent(in)::y
  print '(2(i0,1x),7(i0,1x),21(z16.16,1x))',y%status,y%iterations,merge(1,0,flags(y)),transfer(pack(y),[0_int64],21)
 end subroutine
 subroutine no_hits(n)
  integer(int64),intent(in)::n
  call observe_operational_transfer_cache(cache,counts)
  if(counts%native_calls/=n.or.counts%requests/=n.or.counts%hits/=0)stop 13
 end subroutine
 subroutine zero_keys()
  call observe_operational_transfer_cache(cache,counts)
  if(counts%native_calls/=2.or.counts%hits/=1.or.counts%requests/=3)stop 14
 end subroutine
end program
