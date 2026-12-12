! Read-only original weather/water ownership, outside both physical kernels.
module mod_original_surface16
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t,trial_bare_surface15
 implicit none
 private
 integer,parameter,public::E16_DOMAIN=201,E16_METEO=202,E16_WATER=203
 public::trial_original_surface16
contains
 subroutine trial_original_surface16(r,bulk_inlet_temperature,soil_contact,f,result,atmosphere,status)
  use mod_swap_base,only:swetr,swmetdetail
  use mod_meteo,only:swdivide,lat,alt,altw,alth,angstroma,angstromb,fwind,tmn,tmx,hum,win,nraidt,grai
  use atmosphere_interface,only:tav,rad
  use plant_interface,only:fl_cropemergence,vcover,lai,cofab,albedo,rsc,rsw,fco2tra,swcf,ch
  use variables,only:daynr,rsoil,swcfbs,cfbs,dt,pond,pondm1,runon,runots,reva,epd
  use mod_irrigation,only:nird
  use mod_reference_et_demand_process,only:traditional_pm_weather_t,daily_atmospheric_demand_parameters_t, &
   traditional_pm_daily_result_t,reference_et_demand_diagnostics_t,evaluate_traditional_bare_surface16_daily
  use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t, &
   pmdirect_swetr0_daily_result_t,pmdirect_swetr0_diagnostics_t,evaluate_pmdirect_bare_surface16_daily
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::bulk_inlet_temperature,soil_contact
  type(bare_surface15_forcing_t),intent(out)::f
  type(bare_surface15_result_t),intent(out)::result
  real(real64),intent(out)::atmosphere(3)
  integer,intent(out)::status
  type(traditional_pm_weather_t)::w
  type(daily_atmospheric_demand_parameters_t)::p
  type(traditional_pm_daily_result_t)::et
  type(reference_et_demand_diagnostics_t)::d
  type(pmdirect_swetr0_weather_t)::wd
  type(pmdirect_swetr0_site_t)::sd
  type(pmdirect_swetr0_canopy_t)::cd
  type(pmdirect_swetr0_daily_result_t)::etd
  type(pmdirect_swetr0_diagnostics_t)::dd
  logical::available
  f=bare_surface15_forcing_t();result=bare_surface15_result_t();atmosphere=0;status=E16_DOMAIN
  if(swetr/=0.or.swmetdetail/=0.or.(swdivide/=0.and.swdivide/=1))return
  if(fl_cropemergence.or.vcover/=0d0.or.lai/=0d0.or.pond/=0d0.or.pondm1/=0d0.or.epd/=0d0)return
  if(.not.ieee_is_finite(tav).or.tav/=0.5d0*(tmn+tmx))return
  if(.not.ieee_is_finite(dt).or.dt<=0d0)return
  status=E16_WATER
  if(any(.not.ieee_is_finite([nraidt,nird,runon,runots,reva,bulk_inlet_temperature,soil_contact])))return
  if(any([nraidt,nird,runon,runots,reva,soil_contact]<0d0))return
  w%day_of_year=daynr;w%radiation_j_m2_d=rad;w%minimum_air_temperature_c=tmn;w%maximum_air_temperature_c=tmx
  w%vapour_pressure_kpa=hum;w%wind_speed_m_s=win;w%gross_rain_cm_d=grai
  p%mode=0;p%soil_factor_enabled=swcfbs==1;p%soil_factor=cfbs
  p%site%latitude_degrees=lat;p%site%altitude_m=alt
  p%site%wind_measurement_height_m=altw;p%site%humidity_measurement_height_m=alth
  p%site%angstrom_a=angstroma;p%site%angstrom_b=angstromb;p%site%wind_function_factor=fwind
  p%site%soil_surface_resistance_s_m=rsoil
  p%canopy%crop_emerged=fl_cropemergence;p%canopy%vegetation_cover_fraction=vcover;p%canopy%lai=lai
  p%canopy%cofab_cm=cofab;p%canopy%albedo=albedo;p%canopy%dry_canopy_resistance_s_m=rsc
  p%canopy%wet_canopy_resistance_s_m=rsw;p%canopy%co2_transpiration_factor=fco2tra
  p%canopy%use_crop_height_for_aerodynamics=swcf==2;p%canopy%crop_height_cm=ch
  status=E16_METEO
  if(swdivide==0)then
   call evaluate_traditional_bare_surface16_daily(w,p,et,d,atmosphere,available)
  else
   wd=pmdirect_swetr0_weather_t(w%day_of_year,w%radiation_j_m2_d,w%minimum_air_temperature_c, &
    w%maximum_air_temperature_c,w%vapour_pressure_kpa,w%wind_speed_m_s,w%gross_rain_cm_d)
   sd=pmdirect_swetr0_site_t(lat,alt,altw,alth,angstroma,angstromb,fwind,rsoil)
   cd=pmdirect_swetr0_canopy_t(fl_cropemergence,lai,vcover,cofab,albedo,rsc,rsw,fco2tra,swcf==2,ch)
   call evaluate_pmdirect_bare_surface16_daily(wd,sd,cd,etd,dd,atmosphere,available)
  end if
  if(.not.available)return
  f%radiation=atmosphere(1)*dt/1d4
  f%air_contact=atmosphere(2)*dt*86400d0/1d4
  f%air_temperature=atmosphere(3);f%soil_contact=soil_contact
  f%rain=(nraidt+nird+runon)*dt;f%rain_temperature=bulk_inlet_temperature
  f%evaporation=reva*dt;f%runoff=runots
  f%forcing_available=.true.;f%rain_temperature_available=.true.
  f%actual_water_fluxes=.true.;f%bare_massless_domain_declared=.true.
  call trial_bare_surface15(r,f,result);status=result%status
 end subroutine
end module
