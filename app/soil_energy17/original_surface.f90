! Actual original water/weather adapter and optional owned pond native section.
module mod_original_surface17
 use iso_fortran_env,only:int8,real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t
 use mod_pond_surface_energy17,only:pond_surface17_forcing_t,pond_surface17_result_t
 use mod_pond_heat_state17
 implicit none
 private
 integer,parameter,public::E17_ORIGINAL_DOMAIN=201,E17_ORIGINAL_METEO=202,E17_ORIGINAL_WATER=203
 type(pond_heat17_state_t),save::committed
 real(real64),save::initial_temperature=0d0,film_resistance=0d0
 logical,save::configured=.false.
 public::configure_surface17,initialize_surface17,trial_original_surface17,commit_surface17,checkpoint_surface17
contains
 subroutine configure_surface17(temperature,resistance)
  real(real64),intent(in)::temperature,resistance
  if(.not.ieee_is_finite(temperature).or..not.ieee_is_finite(resistance))error stop 'Nonfinite Energy17 initial pond or film data'
  if(temperature<0d0.or.resistance<0d0)error stop 'Invalid Energy17 initial pond or film data'
  initial_temperature=temperature;film_resistance=resistance;configured=.true.
 end subroutine

 subroutine initialize_surface17(status)
  use variables,only:pond
  integer,intent(out)::status
  status=P17_STATE
  if(.not.configured)return
  if(committed%initialized)then
   status=P17_OK;return
  end if
  call initialize_pond_heat17(pond,initial_temperature,.true.,committed,status)
 end subroutine

 subroutine trial_original_surface17(r,bulk_inlet_temperature,soil_contact,f,result,atmosphere,status,candidate)
  use mod_swap_base,only:swetr,swmetdetail
  use mod_meteo,only:swdivide,lat,alt,altw,alth,angstroma,angstromb,fwind,tmn,tmx,hum,win,nraidt,grai
  use atmosphere_interface,only:tav,rad
  use plant_interface,only:fl_cropemergence,vcover,lai,cofab,albedo,rsc,rsw,fco2tra,swcf,ch
  use variables,only:daynr,rsoil,swcfbs,cfbs,dt,pond,pondm1,runon,runots,reva,epd
  use mod_irrigation,only:nird
  use mod_reference_et_demand_process,only:traditional_pm_weather_t,daily_atmospheric_demand_parameters_t, &
   traditional_pm_daily_result_t,reference_et_demand_diagnostics_t,evaluate_traditional_unvegetated_surface17_daily
  use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t, &
   pmdirect_swetr0_daily_result_t,pmdirect_swetr0_diagnostics_t,evaluate_pmdirect_unvegetated_surface17_daily
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::bulk_inlet_temperature,soil_contact
  type(pond_surface17_forcing_t),intent(out)::f
  type(pond_surface17_result_t),intent(out)::result
  real(real64),intent(out)::atmosphere(3)
  integer,intent(out)::status
  type(pond_heat17_state_t),intent(out)::candidate
  type(traditional_pm_weather_t)::w
  type(daily_atmospheric_demand_parameters_t)::p
  type(traditional_pm_daily_result_t)::et
  type(reference_et_demand_diagnostics_t)::d
  type(pmdirect_swetr0_weather_t)::wd
  type(pmdirect_swetr0_site_t)::sd
  type(pmdirect_swetr0_canopy_t)::cd
  type(pmdirect_swetr0_daily_result_t)::etd
  type(pmdirect_swetr0_diagnostics_t)::dd
  real(real64)::bare_energy(3),pond_energy(3)
  logical::available
  f=pond_surface17_forcing_t();result=pond_surface17_result_t();candidate=pond_heat17_state_t()
  atmosphere=0;status=E17_ORIGINAL_DOMAIN
  if(.not.configured)return
  if(swetr/=0.or.swmetdetail/=0.or.(swdivide/=0.and.swdivide/=1))return
  if(fl_cropemergence.or.vcover/=0d0.or.lai/=0d0)return
  if(.not.ieee_is_finite(tav).or.tav/=0.5d0*(tmn+tmx))return
  if(.not.ieee_is_finite(dt).or.dt<=0d0)return
  status=E17_ORIGINAL_WATER
  if(any(.not.ieee_is_finite([nraidt,nird,runon,runots,reva,epd,pond,pondm1,bulk_inlet_temperature,soil_contact])))return
  if(any([nraidt,nird,runon,runots,reva,epd,pond,pondm1]<0d0).or.soil_contact<=0d0)return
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
  status=E17_ORIGINAL_METEO
  if(swdivide==0)then
   call evaluate_traditional_unvegetated_surface17_daily(w,p,et,d,bare_energy,pond_energy,available)
  else
   wd=pmdirect_swetr0_weather_t(w%day_of_year,w%radiation_j_m2_d,w%minimum_air_temperature_c, &
    w%maximum_air_temperature_c,w%vapour_pressure_kpa,w%wind_speed_m_s,w%gross_rain_cm_d)
   sd=pmdirect_swetr0_site_t(lat,alt,altw,alth,angstroma,angstromb,fwind,rsoil)
   cd=pmdirect_swetr0_canopy_t(fl_cropemergence,lai,vcover,cofab,albedo,rsc,rsw,fco2tra,swcf==2,ch)
   call evaluate_pmdirect_unvegetated_surface17_daily(wd,sd,cd,etd,dd,bare_energy,pond_energy,available)
  end if
  if(.not.available)return
  atmosphere=bare_energy
  if(pondm1>1d-10)atmosphere=pond_energy
  f%radiation=atmosphere(1)*dt/1d4;f%air_contact=atmosphere(2)*dt*86400d0/1d4
  f%air_temperature=atmosphere(3);f%soil_contact=soil_contact
  if(pondm1>0d0.or.pond>0d0)f%soil_contact=dt/(dt/soil_contact+film_resistance)
  f%rain=(nraidt+nird+runon)*dt;f%rain_temperature=bulk_inlet_temperature
  f%evaporation=(reva+epd)*dt;f%runoff=runots
  f%pond0=pondm1;f%pond1=pond;f%pond_temperature0=committed%temperature_c
  f%forcing_available=.true.;f%rain_temperature_available=.true.;f%actual_water_fluxes=.true.
  f%pond_inventory_available=.true.;f%initial_temperature_available=committed%initialized
  f%well_mixed_liquid_domain_declared=.true.
  call trial_pond_heat17(r,f,committed,candidate,result,status)
 end subroutine

 subroutine commit_surface17(candidate)
  type(pond_heat17_state_t),intent(in)::candidate
  committed=candidate
 end subroutine

 subroutine checkpoint_surface17(unit,restoring)
  use variables,only:pond
  integer,intent(in)::unit
  logical,intent(in)::restoring
  integer(int8),allocatable::bytes(:)
  type(pond_heat17_state_t)::candidate
  integer::status,ios
  if(restoring)then
   allocate(bytes(P17_NATIVE_BYTES));read(unit,iostat=ios)bytes
   if(ios/=0)error stop 'Incomplete Energy17 native pond heat state'
   call restore_pond_heat17(bytes,pond,candidate,status)
   if(status/=P17_OK)error stop 'Foreign or invalid Energy17 native pond heat state'
   committed=candidate
  else
   if(committed%depth_cm/=pond)error stop 'Energy17 native pond hydrological state differs'
   call pack_pond_heat17(committed,bytes,status)
   if(status/=P17_OK)error stop 'Uninitialized Energy17 native pond heat state'
   write(unit)bytes
  end if
 end subroutine
end module
