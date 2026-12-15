program surface_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::wet,dry,again,failed
 r%experimental_enabled=.true.;r%seconds=900;r%air_c=20;r%air_q=.009d0
 r%sw_down=400;r%lw_down=350;r%cover=.8d0;r%lai=3
 r%canopy_capacity_mm=1;r%storage_mm=.1d0;r%rain_mm=.2d0
 r%ra=40;r%rb=25;r%rf=150;r%stomatal=100
 r%heat_conductance=8;r%heat_intercept_c=17;r%hydraulic_capacity_mm=1
 r%boesten_parameters%cofred=.54d0
 r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
 r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
 call trial_b2_shared_surface(r,wet)
 call check(wet)
 r%hydraulic%pressure_head=-9000
 call trial_b2_shared_surface(r,dry)
 call check(dry)
 if(dry%transpiration_mm/=0.or.wet%transpiration_mm<=0)error stop 'root stress response'
 if(dry%temperature(2)<=wet%temperature(2))error stop 'dry leaf does not warm'
 if(dry%h<=wet%h)error stop 'sensible heat feedback absent'
 r%frost=.true.;call trial_b2_shared_surface(r,failed)
 if(failed%produced.or.failed%status/=B2_ENERGY_DOMAIN)error stop 'unsupported frost accepted'
 r%frost=.false.;r%hydraulic%pressure_head=-500
 call trial_b2_shared_surface(r,again);call check(again)
 if(any(again%temperature/=wet%temperature).or.again%transpiration_mm/=wet%transpiration_mm)error stop 'trial mutated'
 print '(a)','B2_SHARED_NATIVE_ENERGY_ROOT_FEEDBACK=PASS'
 print '(a,6es24.15)','WET ',wet%interception_mm,wet%soil_mm,wet%transpiration_mm,wet%rn,wet%h,wet%le
 print '(a,6es24.15)','DRY ',dry%interception_mm,dry%soil_mm,dry%transpiration_mm,dry%rn,dry%h,dry%le
 print '(a,4es24.15)','TEMPERATURE ',wet%temperature(2),dry%temperature(2),wet%energy_residual,dry%energy_residual
contains
 subroutine check(y)
  type(b2_surface_result_t),intent(in)::y
  if(.not.y%produced)then
   print *,y%status,y%iterations,y%residual
   error stop 'surface solve failed'
  endif
  if(maxval(abs(y%residual))>1d-5.or.abs(y%rn-y%h-y%le-y%g)>1d-4)error stop 'energy closure'
  if(abs(sum(y%root_sink_cm_day)*r%seconds/8640-y%transpiration_mm)>1d-12)error stop 'root latent disagreement'
  if(abs(y%canopy_water_residual_mm)>1d-9)error stop 'canopy water'
 end subroutine
end program
