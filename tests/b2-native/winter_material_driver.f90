program winter_material_driver
 use iso_fortran_env,only:real64
 use mod_restricted_soil_temperature
 implicit none
 type(soil_temperature_parameters_t)::p
 real(real64)::heat(4),k(4),oldh(4),oldk(4),iceh(4),icek(4),ice(4),theta(4)
 integer::status,i
 call initialize_soil_temperature_parameters([1d0,2d0,3d0,4d0],[.5d0,1.5d0,2.5d0,3.5d0], &
  [.4d0,.4d0,.4d0,.4d0],[.3d0,.2d0,.1d0,.15d0],[.2d0,.3d0,.2d0,.15d0], &
  [.1d0,.1d0,.3d0,.3d0],p,status)
 if(status/=0)stop 10
 theta=[.01d0,.03d0,.2d0,.4d0];ice=0
 call evaluate_soil_temperature_material(p,theta,oldh,oldk,status)
 if(status/=0)stop 11
 call evaluate_soil_phase_material(p,theta,ice,2.2d0,1d0/3,2100d0,heat,k,status)
 if(status/=0.or.any(heat/=oldh).or.any(k/=oldk))stop 12
 ice=theta*.75d0
 call evaluate_soil_phase_material(p,theta,ice,2.2d0,.14d0,2100d0,iceh,icek,status)
 if(status/=0.or.any(iceh<=0).or.any(icek<=0))stop 13
 if(maxval(abs(iceh-(oldh-ice*2.08d0)))>1d-14)stop 14
 if(any(icek<=oldk))then
  print *,'PHASE_CONDUCTIVITY',oldk,icek
  stop 15
 endif
 call evaluate_soil_phase_material(p,theta,ice,3d0,.14d0,2100d0,heat,k,status)
 if(status/=0.or.any(k<=icek).or.any(heat/=iceh))stop 16
 call evaluate_soil_phase_material(p,theta,ice,2.2d0,.2d0,2100d0,heat,k,status)
 if(status/=0.or.all(k==icek))stop 17
 ice(1)=theta(1)+.01d0
 call evaluate_soil_phase_material(p,theta,ice,2.2d0,1d0/3,2100d0,heat,k,status)
 if(status==0)stop 18
 print *,'B2_NATIVE_ICE_MATERIAL=PASS',icek,iceh
end program
