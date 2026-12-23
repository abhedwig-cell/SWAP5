program condensate_driver
 use iso_fortran_env,only:real64
 use mod_b2_air_condensate_export
 use mod_b2_surface_phase_pool
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_air_condensate_result_t)::o,repeated
 real(real64)::m,t,chi,hc,hv,q,expected,donor
 integer::i,j,st
 p%phase%available=.true.;p%phase%owner='focused native stationary phase export'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 donor=2
 do i=1,3
  select case(i)
  case(1);t=5;chi=0
  case(2);t=-10;chi=1
  case(3);t=0;chi=.35d0
  end select
  call observe_b2_condensate_enthalpy(p,t,chi,hc,hv,st)
  if(st/=0)error stop 'native phase observer'
  expected=(1-chi)*4180*t+chi*(-333580d0+2100*t)
  if(abs(hc-expected)>1d-9)error stop 'independent material enthalpy'
  do j=1,2
   m=1;if(j==2)m=1d-8
   q=m*(expected-(2501000d0+1819*donor))
   call trial_b2_air_condensate_export(p,m,donor,q,o)
   if(.not.o%produced)then
    print *,i,j,o%status,o%phase%native_status;error stop 'actual native phase export'
   endif
   if(abs(o%temperature_c-t)>1d-7)error stop 'native equilibrium temperature'
   if(abs(o%ice_mm/m-chi)>1d-12)error stop 'native mixed phase'
   if(abs(o%liquid_mm+o%ice_mm-m)>1d-14)error stop 'exterior mass'
   if(any(o%phase%caloric%m1/=0))error stop 'stationary hidden stock'
   if(o%phase%candidate%water%ice/=0.or.o%phase%candidate%water%liquid/=0)error stop 'export retained'
   if(abs(o%export_j_m2-o%vapor_in_j_m2-q)>1d-7)error stop 'independent exterior energy'
   if(abs(o%export_j_m2-m*expected)>1d-7)error stop 'actual exported phase enthalpy'
   call trial_b2_air_condensate_export(p,m,donor,q,repeated)
   if(repeated%export_j_m2/=o%export_j_m2.or.repeated%ice_mm/=o%ice_mm)error stop 'retry mutation'
  enddo
 enddo
 call trial_b2_air_condensate_export(p,-1d0,donor,0d0,o)
 if(o%produced)error stop 'negative condensate'
 call trial_b2_air_condensate_export(p,0d0,donor,1d0,o)
 if(o%produced)error stop 'empty heat sink'
 call trial_b2_air_condensate_export(p,0d0,donor,0d0,o)
 if(.not.o%produced.or.o%liquid_mm/=0.or.o%ice_mm/=0)error stop 'zero branch'
 call observe_b2_condensate_enthalpy(p,-1d0,0d0,hc,hv,st)
 if(st==0)error stop 'supercooled fog assumption'
 print '(a)','B2_NATIVE_STATIONARY_CONDENSATE_EXPORT=PASS'
end program
