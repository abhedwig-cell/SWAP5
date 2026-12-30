program bonan_ground_driver
 use iso_fortran_env,only:real64
 use mod_b2_atmospheric_transfer
 implicit none
 type(b2_transfer_parameters_t)::p,base
 type(b2_transfer_result_t)::control,y,z,stable,unstable,reference,bare
 real(real64)::lc,lm,length,expected,integral,delta,x,weight
 integer::j
 integer,parameter::intervals=10000
 p%height_m=10;p%reference_height_m=31;p%source_height_m=7.896666666666667d0
 p%wind_m_s=2.2d0;p%lai=3.88d0;p%leaf_width_m=.05d0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,control);call good(control)
 p%bonan_ground_and_beta=.true.;p%ground_air_layer_reference_m=.25d0;base=p
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,y);call good(y)
 if(y%ra/=control%ra.or.y%rb/=control%rb)error stop 'ground route changed above/leaf neutral transfer'
 if(.not.y%bonan_ground_layer_active.or.y%ground_layer_height_m/=.25d0)error stop 'explicit ground layer missing'
 expected=log(.25d0/.01d0)*log(.25d0/.001d0)/(.4d0**2*y%ground_layer_wind_m_s)
 if(abs(expected-y%ground_log_resistance)>1d-12*expected)error stop 'Eq27 log layer'
 lc=p%height_m/(p%leaf_drag*p%lai);lm=2*y%beta**3*lc;length=lm/y%beta
 expected=y%canopy_top_wind_m_s*exp((y%ground_layer_height_m-p%height_m)/length)
 if(abs(expected-y%ground_layer_wind_m_s)>1d-13*expected)error stop 'native Eq21 ground wind'
 ! Independent composite Simpson integral of Eq25, using native Eq22 Kc.
 ! It checks the z1 -> source limits without copying the closed Eq26 result.
 delta=(p%source_height_m-y%ground_layer_height_m)/intervals;integral=0
 do j=0,intervals
  x=y%ground_layer_height_m+j*delta;weight=2
  if(mod(j,2)==1)weight=4
  if(j==0.or.j==intervals)weight=1
  integral=integral+weight*y%schmidt/(lm*y%ustar)*exp((p%height_m-x)/length)
 enddo
 integral=integral*delta/3
 if(abs(integral-y%ground_canopy_resistance)>1d-9*max(1d0,integral))error stop 'Eq25 interval/double count'
 if(y%rf/=y%ground_log_resistance+y%ground_canopy_resistance)error stop 'ground series sum'
 if(y%rf<=500.or.y%ground_layer_wind_m_s>=.1d0)error stop 'hidden published wind/resistance limiter'
 p%ground_air_layer_reference_m=p%source_height_m+1
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,z);call good(z)
 if(z%ground_layer_height_m/=p%source_height_m.or.z%ground_canopy_resistance/=0)error stop 'source below layer'
 p=base;p%ground_air_layer_reference_m=p%ground_z0m_m
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,z)
 if(z%produced)error stop 'unresolved ground log geometry admitted'
 p=base;p%height_m=.01d0;p%source_height_m=.007d0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,z)
 if(z%produced)error stop 'short canopy silently lifted above soil roughness'
 p=base;p%wind_m_s=.5d0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,15d0,.009d0,stable);call good(stable)
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,25d0,.009d0,unstable);call good(unstable)
 if(stable%beta<.2d0.or.unstable%beta>.5d0)error stop 'published beta range'
 if(.not.stable%beta_was_bounded.or..not.unstable%beta_was_bounded)error stop 'beta bound control not exercised'
 call trial_b2_atmospheric_transfer_reference(p,20d0,.009d0,25d0,.009d0,reference);call good(reference)
 if(abs(reference%rf-unstable%rf)>1d-9*unstable%rf)error stop 'bounded reference solver parity'
 p=base;p%lai=.01d0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,z);call good(z)
 if(.not.z%sparse_beta_extension.or.z%beta>=.2d0)error stop 'sparse neutral continuity'
 p%bonan_ground_and_beta=.false.
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,reference);call good(reference)
 if(abs(z%beta-reference%beta)>1d-15)error stop 'sparse neutral beta changed'
 p=base;p%canopy_active=.false.;p%height_m=0;p%lai=0;p%source_height_m=0;p%ground_air_layer_reference_m=0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,bare);call good(bare)
 p%bonan_ground_and_beta=.false.
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,reference);call good(reference)
 if(bare%ra/=reference%ra.or.bare%rf/=reference%rf.or.bare%bonan_ground_layer_active)error stop 'bare MOS changed'
 print '(a)','B2_NATIVE_BONAN_GROUND_BETA=PASS'
 print '(a,6es24.15)','GROUND ',y%ground_layer_height_m,y%ground_layer_wind_m_s,y%ground_log_resistance, &
  y%ground_canopy_resistance,y%rf,control%rf
 print '(a,4es24.15)','BETA ',stable%beta_unbounded,stable%beta,unstable%beta_unbounded,unstable%beta
contains
 subroutine good(value)
  type(b2_transfer_result_t),intent(in)::value
  if(.not.value%produced.or.value%status/=B2_TRANSFER_OK)then
   print *,value%status;error stop 'native Bonan transfer refused'
  endif
 end subroutine
end program
