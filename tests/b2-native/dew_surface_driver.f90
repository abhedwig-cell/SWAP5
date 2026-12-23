program dew_surface_driver
 use iso_fortran_env,only:real64,int64
 use mod_b2_shared_surface_energy
 use mod_b2_saturation_vapor
 use mod_b2_surface_phase_pool
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 type(b2_phase_pool_parameters_t)::p
 real(real64)::dry_material,exterior,land,lo,hi,mid
 real(real64)::near_temperature(4),near_fraction
 integer::i,st
 p%phase%available=.true.;p%phase%owner='focused native dry dew'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%air_phase_parameters=p;r%dew_model=1;r%saturation_model=2
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_vapor_capacity_mm=10
 r%ground_temperature_c=-1;r%canopy_phase_active=.true.;r%canopy_ice=.true.;r%canopy_temperature_c=0
 r%seconds=60;r%air_c=4;r%air_q=.0043d0;r%sw_down=0;r%lw_down=300
 r%lai=3;r%cover=.8d0;r%canopy_capacity_mm=1;r%storage_mm=.08d0;r%stomatal=100
 r%ra=100;r%rb=60;r%rf=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-9000d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[-2d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 do i=1,4
  select case(i)
  case(1);r%lw_down=280
  case(2);r%lw_down=294
  case(3);r%lw_down=300
  case(4);r%lw_down=320
  end select
  call trial_b2_shared_surface(r,y)
  print *, 'DEW_RESULT',i,y%produced,y%status,y%solver_reason,y%temperature,y%dry_condensation_mm,y%residual
  if(.not.y%produced)error stop 'native continuous dew graph'
  if(maxval(abs(y%residual))>=1d-5)error stop 'raw gates'
  if(i<=3.and.y%dry_condensation_mm<=0)error stop 'fixture needs actual drycond'
  if(i==1.and.y%dry_condensate_ice_mm/=y%dry_condensation_mm)error stop 'cold native ice'
  if(i==2)then
   if(y%temperature(2)/=0.or.min(y%dry_condensate_liquid_mm,y%dry_condensate_ice_mm)<=0) &
    error stop 'native mixed dryleaf plateau'
  endif
  if(i==3.and.y%dry_condensate_liquid_mm/=y%dry_condensation_mm)error stop 'warm native liquid'
  if(i==4.and.y%dry_condensation_mm/=0)error stop 'dry-no-cond branch'
  call trial_b2_shared_surface(r,again)
  if(any(y%temperature/=again%temperature).or.y%node_q/=again%node_q)error stop 'dew repeated trial' 
  land=y%interception_mm+y%soil_mm+y%transpiration_mm-y%dew_mm
  if(abs(land-y%atmospheric_vapor_mm)>1d-9)error stop 'independent land/air water'
  if(abs(sum(y%vapor_surface_w_m2)+y%surface_sensible_w_m2-y%h-y%vapor_air_w_m2)>1d-5) &
   error stop 'independent node enthalpy'
  dry_material=-y%dry_condensation_mm/r%seconds*y%dry_condensate_specific_j_kg
  if(abs(y%component_rn_w_m2(2)-y%component_h_w_m2(2)+y%root_liquid_w_m2- &
   y%vapor_surface_w_m2(2)+dry_material)>1d-5)error stop 'independent dry phase material'
  call dump_le_control(y,i,r%seconds)
 enddo
 ! Locate a dry-condensation onset in this SAME focused native fixture;
 ! compare both sides without a dew threshold, clipping or material floor.
 r%lw_down=300;lo=.004d0;hi=.0043d0
 do i=1,28
  mid=(lo+hi)/2;r%air_q=mid
  call trial_b2_shared_surface(r,y)
  if(.not.y%produced)error stop 'onset native root'
  if(y%dry_potential_vapor_mm<0)then
   hi=mid
  else
   lo=mid
  endif
 enddo
 r%air_q=mid-1d-8
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced.or.y%dry_condensation_mm/=0)error stop 'onset clear branch'
 near_temperature=y%temperature;near_fraction=y%mean_wet_fraction
 r%air_q=mid+1d-8
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced.or.y%dry_condensation_mm<=0)error stop 'onset condensing branch'
 if(maxval(abs(y%temperature-near_temperature))>1d-3)error stop 'onset temperature jump'
 if(abs(y%mean_wet_fraction-near_fraction)>1d-5)error stop 'onset area jump'
 ! Both native phase-active coordinates in one graph: dry condensation and
 ! airborne export remain distinct mass/material boundaries.
 r%air_condensate_export=.true.;r%lw_down=280
 call b2_saturation_specific_humidity(2,r%air_c,r%pressure_pa,.false.,r%air_q,st)
 if(st/=0)error stop 'native saturated reference'
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced)then
  print *, 'COMBINED_FAIL',y%status,y%solver_reason,y%solver_last_temperature,y%solver_last_residual
  error stop 'combined native condensate graph'
 endif
 if(min(y%dry_condensation_mm,y%condensate_air_mm)<=0)error stop 'combined physical active branches'
 land=y%interception_mm+y%soil_mm+y%transpiration_mm-y%dew_mm
 if(abs(land-y%reference_vapor_mm-y%condensate_air_mm)>1d-9)error stop 'combined exterior water'
 if(abs(sum(y%vapor_surface_w_m2)+y%surface_sensible_w_m2-y%h-y%vapor_air_w_m2- &
  y%condensate_air_w_m2)>1d-5)error stop 'combined node material enthalpy'
 call dump_le_control(y,5,r%seconds)
 ! Exactly zero dry area requires no dry-condensate material coordinate,
 ! regardless of a hypothetical negative dry-surface vapor gradient.
 r%storage_mm=1;r%rain_mm=.1d0;r%air_q=.0043d0
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced.or.y%mean_wet_fraction/=1.or.y%dry_condensation_mm/=0.or. &
  y%dry_condensation_branch/=1)error stop 'exact fullwet inactive dry branch'
 if(y%dry_potential_vapor_mm>=0)error stop 'fullwet fixture rawdrygradient must be negative'
 call dump_le_control(y,6,r%seconds)
 deallocate(r%air_phase_parameters)
 call trial_b2_shared_surface(r,y)
 if(y%produced.or.y%status/=B2_ENERGY_INPUT)error stop 'missing native caloric properties'
 print '(a)','B2_NATIVE_CONTINUOUS_DRY_DEW=PASS'  
contains
 subroutine dump_le_control(y,id,seconds)
  type(b2_surface_result_t),intent(in)::y
  integer,intent(in)::id
  real(real64),intent(in)::seconds
  real(real64),allocatable::v(:)
  v=[y%temperature,y%node_q,y%residual,y%rn,y%h,y%g,y%energy_residual, &
   y%component_h_w_m2,y%component_rn_w_m2,y%interception_mm,y%dew_mm,y%soil_mm,y%transpiration_mm, &
   y%potential_transpiration_mm,y%net_rain_mm,y%storage_end_mm,y%mean_wet_fraction,y%canopy_water_residual_mm, &
   y%canopy_water_storage_change_j_m2,y%canopy_water_temperature1_c,y%vapor_surface_w_m2,y%vapor_air_w_m2, &
   y%root_liquid_w_m2,y%rain_canopy_w_m2,y%rain_soil_w_m2,y%overflow_liquid_w_m2,y%top_liquid_w_m2, &
   y%surface_sensible_w_m2,y%atmospheric_vapor_mm,y%reference_vapor_mm,y%condensate_air_mm,y%condensate_air_w_m2, &
   y%condensate_air_liquid_mm,y%condensate_air_ice_mm,y%condensate_air_specific_j_kg,y%root_sink_cm_day, &
   y%boesten_candidate%spev,y%boesten_candidate%saev,y%ground_nonadvective_w_m2,y%ground_unclosed_w_m2, &
   y%ground_potential_vapor_mm,y%canopy_nonadvective_w_m2,y%canopy_unclosed_w_m2, &
   y%canopy_potential_vapor_mm,y%canopy_overflow_mm,y%dry_potential_vapor_mm,y%dry_condensation_mm, &
   y%dry_condensate_liquid_mm,y%dry_condensate_ice_mm,y%dry_condensate_specific_j_kg, &
   real(y%iterations,real64),real(y%dry_condensation_branch,real64),real(y%air_condensation_branch,real64), &
   y%transfer%ra,y%transfer%rb,y%transfer%rf,y%transfer%ustar,y%transfer%inv_obukhov_m,y%transfer%beta, &
   y%transfer%schmidt,y%transfer%displacement_m,y%transfer%stability_residual]
  if(y%air_condensate%produced)v=[v,y%air_condensate%liquid_mm,y%air_condensate%ice_mm, &
   y%air_condensate%temperature_c,y%air_condensate%export_j_m2,y%air_condensate%vapor_in_j_m2, &
   reshape(y%air_condensate%phase%caloric%m0,[3]),reshape(y%air_condensate%phase%caloric%m1,[3]), &
   reshape(y%air_condensate%phase%caloric%source_in,[3]),reshape(y%air_condensate%phase%caloric%source_out,[3]), &
   y%air_condensate%phase%caloric%heat]
  write(*,'(a,i0,*(1x,z16.16))')'LE_CONTROL_PHYSICAL ',id,transfer(v,[0_int64])
  write(*,'(a,i0,*(1x,es26.17))')'LE_CONTROL_DIAGNOSTIC ',id,seconds,y%dry_condensation_mm, &
   y%temperature(2),y%temperature(4),y%le,y%component_le_w_m2
 end subroutine
end program
