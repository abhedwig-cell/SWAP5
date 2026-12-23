program canopy_closure_driver
 use iso_fortran_env,only:real64
 use mod_operational_b2_canopy_closure
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_b2_canopy_interval
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 type(b2_phase_canopy_result_t)::canopy,repeated
 type(b2_canopy_interval_result_t)::native_allocation
 type(operational_canopy_closure_info_t)::info
 real(real64)::mass_residual
 integer::k
 logical::available
 logical,parameter::single_newton=.false.
 p%phase%available=.true.;p%phase%owner='OPERATIONAL_CANOPY_COMPONENT_TEST'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 do k=1,8
  call setup()
  select case(k)
  case(2)
   base%water%liquid=.9d0;r%storage_mm=.9d0;r%rain_mm=3
  case(3)
   r%sw_down=0;r%lw_down=320;r%air_q=.014d0
  case(4)
   base%water%liquid=0;base%water%ice=.2d0;base%water%temperature=-4;base%snow_ice=.15d0
   r%storage_mm=.2d0;r%rain_mm=0;r%air_c=-5;r%air_q=.002d0;r%sw_down=0;r%lw_down=260
   r%ground_phase_active=.true.;r%ground_bare_soil=.true.;r%ground_temperature_c=-1;r%ground_ice=.true.
   r%ground_vapor_capacity_mm=1;r%root_donor_c=-1
  case(5)
   base%water%liquid=.1d0;base%water%ice=.1d0;base%water%temperature=0;base%snow_ice=.05d0
   r%storage_mm=.2d0;r%rain_mm=0;r%air_c=0;r%air_q=.0038d0;r%sw_down=0;r%lw_down=315
   r%ground_phase_active=.true.;r%ground_bare_soil=.true.;r%ground_temperature_c=0
   r%ground_vapor_capacity_mm=1;r%root_donor_c=0
  case(6)
   base%water%liquid=0;r%storage_mm=0;r%rain_mm=0
  case(7)
   base%water%liquid=9.5105627908539419d-14;r%storage_mm=base%water%liquid;r%rain_mm=0
   r%canopy_capacity_mm=.0035205771213248113d0
  case(8)
   base%water%liquid=nearest(0d0,1d0);r%storage_mm=base%water%liquid;r%rain_mm=0
   r%canopy_capacity_mm=.0035205771213248113d0
  end select
  r%canopy_phase_precip_mm=r%cover*r%rain_mm
  call trial_operational_canopy_closure(p,base,r,y,canopy,available,information=info)
  if(.not.available)then
   print *,'FAIL_CASE',k,info%evaluations,info%iterations,info%energy_residual_j_m2,info%coordinate,info%stage,info%surface_status,info%phase_status
   stop 1
  endif
  if(.not.y%produced.or..not.canopy%produced.or..not.canopy%phase%ledger%admissible)stop 2
  if(maxval(abs(y%residual))>=1d-5)stop 17
  if(abs(info%energy_residual_j_m2)>1d-5*r%seconds)stop 3
  mass_residual=base%water%liquid+base%water%ice+r%canopy_phase_precip_mm &
   -canopy%allocation%wet_vapor_mm+canopy%allocation%dry_condensation_mm &
   -canopy%allocation%overflow_mm-canopy%phase%candidate%water%liquid-canopy%phase%candidate%water%ice
  if(abs(mass_residual)>1d-12)stop 4
  call trial_operational_canopy_closure(p,base,r,again,repeated,available)
  if(.not.available.or.any(again%temperature/=y%temperature))stop 5
  if(repeated%phase%candidate%water%liquid/=canopy%phase%candidate%water%liquid.or. &
     repeated%phase%candidate%water%ice/=canopy%phase%candidate%water%ice)stop 6
  print '(a,i0,2i5,7es24.15)','CANOPY_CLOSURE ',k,info%evaluations,info%iterations, &
   canopy%phase%candidate%water%temperature,canopy%phase%candidate%water%liquid, &
   canopy%phase%candidate%water%ice,canopy%allocation%overflow_mm,mass_residual, &
   info%energy_residual_j_m2,maxval(abs(canopy%phase%ledger%energy_residual))
  if(k==2.and.canopy%allocation%overflow_mm<=0)stop 7
  if(k==4.and.canopy%phase%candidate%water%ice<=0)stop 8
  if(k==5.and.(canopy%phase%candidate%water%liquid<=0.or.canopy%phase%candidate%water%ice<=0))stop 9
  if(k==6.and.canopy%phase%candidate%water%liquid+canopy%phase%candidate%water%ice/=0)stop 12
  if(k==7.and.canopy%phase%candidate%water%liquid+canopy%phase%candidate%water%ice<=0)stop 13
  if(k==8)then
   ! Native owner itself rounds the exponentially depleted end below the
   ! smallest representable amount; compare its actual channels, not a
   ! manufactured positive endpoint or an invented vapor correction.
   call trial_b2_canopy_signed_interval(r%storage_mm,r%canopy_phase_precip_mm,y%canopy_potential_vapor_mm, &
    min(0d0,y%dry_potential_vapor_mm),r%canopy_capacity_mm,native_allocation)
   if(canopy%phase%caloric%m0(1,1)/=base%water%liquid)stop 14
   if(canopy%allocation%wet_vapor_mm/=native_allocation%wet_vapor_mm.or. &
      canopy%allocation%storage_end_mm/=native_allocation%storage_end_mm)stop 15
   if(single_newton.and.canopy%phase%caloric%heat(1)==0)stop 16
  endif
 enddo
 call setup()
 r%canopy_phase_precip_mm=r%cover*r%rain_mm+.1d0
 call trial_operational_canopy_closure(p,base,r,y,canopy,available)
 if(available.or.y%produced.or.canopy%produced)stop 10
 if(base%water%liquid/=.1d0.or.base%water%temperature/=17)stop 11
 print *,'OPERATIONAL_CANOPY_CLOSURE=PASS'
contains
 subroutine setup()
  r=b2_surface_request_t();base=b2_phase_pool_state_t()
  base%water%liquid=.1d0;base%water%temperature=17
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
