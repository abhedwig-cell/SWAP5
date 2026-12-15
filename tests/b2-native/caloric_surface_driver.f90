program caloric_surface_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 real(real64)::rootheat,rainheat,canstock,topwater,airv,airh,external,err,maxerr,net,newrain
 real(real64)::coldleaf,coldrootheat,donor,oldnet,rain_error
 integer::k,it,checks
 maxerr=0;checks=0;coldleaf=0;coldrootheat=0
 do k=1,7
  call setup(r);donor=17d0
  select case(k)
  case(2)
   r%storage_mm=.9d0;r%rain_mm=3
  case(3)
   r%root_donor_c=5
  case(4)
   r%root_donor_c=30
  case(5)
   r%sw_down=0;r%lw_down=320;r%air_q=.014d0;r%canopy_water_temperature0_c=20
  case(6)
   r%rain_mm=.08d0;r%storage_mm=0
  case(7)
   r%rain_mm=0;r%storage_mm=0
  end select
  oldnet=0
  ! Fixed point for external soil reservoir: the liquid coefficient MUST equal
  ! actual rain-minus-evaporation, rather than an arbitrary heat source.
  do it=1,120
   call trial_b2_shared_surface(r,y)
   if(.not.y%produced)then
    print *, 'FAILED_CASE',k,it,y%status,y%iterations
    stop 11
   endif
   net=(y%net_rain_mm-y%soil_mm)/r%seconds
   rain_error=0
   if(k==6)then
    ! A nonzero gross throughfall/soil evaporation case with zero NET transfer.
    newrain=y%soil_mm/(1-r%cover)
    rain_error=abs(newrain-r%rain_mm)
   endif
   if(net>=0)then
    topwater=net*4180d0*y%temperature(3)
   else
    topwater=net*4180d0*donor
   endif
   if(abs(topwater-y%top_liquid_w_m2)<1d-9.and.abs(net-oldnet)<1d-12.and.rain_error<1d-11)exit
   oldnet=net
   if(k==6)r%rain_mm=(r%rain_mm+newrain)/2
   if(net>=0)then
    r%top_liquid_slope_w_m2_k=net*4180d0;r%top_liquid_intercept_w_m2=0
   else
    r%top_liquid_slope_w_m2_k=0;r%top_liquid_intercept_w_m2=net*4180d0*donor
   endif
  enddo
  if(it>120)stop 12
  ! Independent exterior surface ledger; do not sum model closing residuals.
  rootheat=sum(y%root_sink_cm_day*r%root_donor_c)*r%seconds/8640d0*4180d0
  rainheat=r%rain_mm*4180d0*r%rain_temperature_c
  canstock=4180d0*(y%storage_end_mm*y%temperature(1)-r%storage_mm*r%canopy_water_temperature0_c)
  airh=r%air_density*1005d0*(y%temperature(4)-r%air_c)/r%ra
  airv=r%air_density*(y%node_q-r%air_q)/r%ra
  if(airv>=0)then
   airv=airv*(2501000d0+1819d0*y%temperature(4))
  else
   airv=airv*(2501000d0+1819d0*r%air_c)
  endif
  external=(y%rn-airh-airv-r%heat_conductance*(y%temperature(3)-r%heat_intercept_c)-topwater)*r%seconds &
   +rootheat+rainheat
  err=abs(canstock-external);maxerr=max(maxerr,err)
  if(err>2d-2)then
   print *, 'BAD_ENERGY',k,err
   stop 13
  endif
  if(abs(y%canopy_water_residual_mm)>1d-10)stop 14
  if(k==2.and.y%overflow_liquid_w_m2<=0)stop 15
  if(k==3)then
   coldleaf=y%temperature(2);coldrootheat=y%root_liquid_w_m2
  endif
  if(k==4)then
   if(y%root_liquid_w_m2<=coldrootheat.or.abs(y%temperature(2)-coldleaf)<1d-5)stop 16
  endif
  if(k==5)then
   if(y%dew_mm<=0)stop 17
   expected_dew: block
    real(real64)::expected
    expected=-y%dew_mm/r%seconds*(2501000d0+1819d0*y%temperature(4))
    if(abs(y%vapor_surface_w_m2(1)-expected)>1d-10)stop 18
    if(y%soil_mm>=0)stop 21
    expected=y%soil_mm/r%seconds*(2501000d0+1819d0*y%temperature(4))
    if(abs(y%vapor_surface_w_m2(3)-expected)>1d-10)stop 22
   end block expected_dew
  endif
  if(abs(y%atmospheric_vapor_mm-(y%interception_mm-y%dew_mm+y%soil_mm+y%transpiration_mm))>1d-8)stop 23
  if(k==6.and.(abs(net*r%seconds)>1d-8.or.y%soil_mm<=0))stop 19
  call trial_b2_shared_surface(r,again)
  if(.not.again%produced.or.any(again%temperature/=y%temperature))stop 20
  print '(a,i0,8es24.15)','CASE ',k,y%interception_mm,y%dew_mm,y%soil_mm,y%transpiration_mm, &
   y%net_rain_mm,y%temperature(2),y%canopy_water_storage_change_j_m2,err
  checks=checks+1
 enddo
 print '(a,i0,es24.15)','B2_CALORIC_SURFACE=PASS ',checks,maxerr
contains
 subroutine setup(r)
  type(b2_surface_request_t),intent(out)::r
  r=b2_surface_request_t()
  r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
  r%seconds=900;r%air_c=20;r%air_q=.009d0;r%sw_down=400;r%lw_down=350;r%cover=.8d0;r%lai=3
  r%canopy_capacity_mm=1;r%storage_mm=.1d0;r%rain_mm=.2d0
  r%canopy_water_temperature0_c=17;r%rain_temperature_c=15
  r%ra=40;r%rb=25;r%rf=150;r%stomatal=100
  r%heat_conductance=8;r%heat_intercept_c=17;r%hydraulic_capacity_mm=1
  r%boesten_parameters%cofred=.54d0
  r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
  r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
  r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
  r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
  r%root_donor_c=[17d0,17d0]
 end subroutine
end program
