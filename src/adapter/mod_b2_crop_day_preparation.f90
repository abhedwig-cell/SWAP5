! Trial-free views of accepted native crop state and native phase-A assimilation.
! Preparing a day does not evolve biomass or consume an accepted-window event.
module mod_b2_crop_day_preparation
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_wofost_crop_transaction,only:fmr_wofost_crop_transaction_state_t
 use mod_wofost_crop_owner_state
 use mod_wofost_rate_parameters
 use mod_wofost_one_day_structural_evolution,only:wofost_one_day_forcing_t
 use mod_wofost_one_day_rate_state_view
 use mod_wofost_two_phase_crop_window
 use mod_wofost_prepare_assimilation,only:wofost_prepare_assimilation_result_t
 use mod_wofost_oxygen_respiration
 use mod_wofost_grass_development,only:grass_management_continuation_t
 use mod_crop_solar_geometry
 implicit none
 private
 public::prepare_b2_crop_day_respiration,prepare_b2_crop_day_weather,b2_source_atmospheric_oxygen
contains
 subroutine prepare_b2_crop_day_weather(day_of_year,latitude,tmin,taverage,tdaytime,radiation_j_m2, &
  soil_temperature_c,co2_efficiency_factor,co2_amax_factor,weather,status)
  integer,intent(in)::day_of_year
  real(real64),intent(in)::latitude,tmin,taverage,tdaytime,radiation_j_m2,soil_temperature_c
  real(real64),intent(in)::co2_efficiency_factor,co2_amax_factor
  type(wofost_one_day_forcing_t),intent(out)::weather
  integer,intent(out)::status
  type(crop_solar_geometry_t)::solar
  weather=wofost_one_day_forcing_t();status=1
  if(.not.all(ieee_is_finite([tmin,taverage,tdaytime,soil_temperature_c,co2_efficiency_factor,co2_amax_factor])))return
  if(min(co2_efficiency_factor,co2_amax_factor)<0)return
  call evaluate_crop_solar_geometry(day_of_year,latitude,radiation_j_m2,solar,status)
  if(status/=CROP_SOLAR_OK)return
  weather%calendar_day_of_year=day_of_year
  weather%minimum_temperature=tmin;weather%average_temperature=taverage;weather%daytime_average_temperature=tdaytime
  weather%global_radiation=radiation_j_m2
  weather%grass_soil_temperature_available=.true.;weather%grass_soil_temperature_c=soil_temperature_c
  weather%co2_efficiency_factor=co2_efficiency_factor;weather%co2_amax_factor=co2_amax_factor
  weather%daylength_hours=solar%daylength_hours;weather%photoperiodic_daylength_hours=solar%photoperiod_hours
  weather%sinld=solar%sine_offset;weather%cosld=solar%sine_amplitude
  weather%diffuse_perpendicular_radiation=solar%diffuse_perpendicular
  weather%daily_sine_solar_elevation_integral=solar%effective_solar_height
  status=0
 end subroutine
 subroutine prepare_b2_crop_day_respiration(crop,rates,weather,start_day,ssa,spa,respiration,actual_pgass,status)
  type(fmr_wofost_crop_transaction_state_t),intent(in)::crop
  type(wofost_rate_parameter_bundle_t),intent(in)::rates
  type(wofost_one_day_forcing_t),intent(in)::weather
  real(real64),intent(in)::start_day,ssa,spa
  type(wofost_oxygen_respiration_t),intent(out)::respiration
  real(real64),intent(out)::actual_pgass
  integer,intent(out)::status
  type(wofost_crop_owner_state_t)::owner,prepared
  type(wofost_two_phase_crop_window_t)::window
  type(wofost_crop_window_begin_diagnostics_t)::diagnostic
  type(wofost_one_day_rate_state_view_t)::view
  type(wofost_prepare_assimilation_result_t)::assimilation
  type(grass_management_continuation_t)::management
  type(wofost_rate_scalar_parameters_t)::scalars
  integer::code,delay
  logical::available
  respiration=wofost_oxygen_respiration_t();actual_pgass=0;status=1
  if(.not.crop%ready().or..not.rates%ready())return
  call crop%snapshot_owner(owner,available);if(.not.available)return
  if(.not.owner%crop_is_emerged())return
  call begin_wofost_one_day_crop_window(owner,weather,start_day,start_day+1,ssa,spa,rates,window,diagnostic,code)
  if(code/=WOFOST_CROP_WINDOW_OK)return
  call window%read_prepared_actual_pgass(actual_pgass,available);if(.not.available)return
  call window%copy_prepared_candidate(prepared,available);if(.not.available)return
  call assemble_wofost_one_day_rate_state_view(prepared,ssa,spa,view,available,code)
  if(.not.available.or.code/=WOFOST_RATE_STATE_VIEW_OK)return
  delay=0;scalars=rates%scalar_view()
  if(scalars%grass_development)then
   call crop%snapshot_grass_management(management,available);if(.not.available)return
   delay=management%regrowth_delay_days
  endif
  assimilation%actual_pgass=actual_pgass
  call prepare_wofost_oxygen_respiration(view,rates,assimilation,weather%average_temperature,delay,respiration,code)
  if(code/=WOFOST_OXYGEN_RESPIRATION_OK)return
  status=0
 end subroutine
 real(real64) function b2_source_atmospheric_oxygen(air_temperature_c)result(value)
  real(real64),intent(in)::air_temperature_c
  value=-1d0
  if(.not.ieee_is_finite(air_temperature_c))return
  if(air_temperature_c<=-273d0)return
  ! Pinned original oxygenstress.f90 + existing FMR backend line5721.
  value=672d0/(8.314472d0*(air_temperature_c+273d0))
 end function
end module
