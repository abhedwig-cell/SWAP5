! Read-only original simple-crop water/weather binding to the admitted E20 core.
module mod_original_surface21
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t
 use mod_original_surface16,only:trial_original_surface16
 use mod_soil_canopy_energy20,only:soil_canopy20_request_t,soil_canopy20_result_t,trial_soil_canopy20
 implicit none
 private
 integer,parameter,public::E21_DOMAIN=2101,E21_WATER=2102,E21_CONFIGURATION=2103
 real(real64),save::caloric_range(2)=0d0
 logical,save::configured=.false.
 integer,save::input_trace=0,input_trial_sequence=0
 public::configure_surface21,trial_original_surface21,write_surface21
contains
 subroutine configure_surface21(temperature_range)
  real(real64),intent(in)::temperature_range(2)
  if(any(.not.ieee_is_finite(temperature_range)))error stop 'Nonfinite Energy21 caloric range'
  if(temperature_range(1)<0d0.or.temperature_range(2)<=temperature_range(1))error stop 'Invalid Energy21 caloric range'
  caloric_range=temperature_range;configured=.true.
 end subroutine

 subroutine trial_original_surface21(r,bulk_inlet_temperature,soil_contact,f,result,atmosphere,status)
  use mod_swap_base,only:swetr,swmetdetail
  use mod_meteo,only:swdivide,lat,alt,altw,alth,angstroma,angstromb,fwind,tmn,tmx,hum,win,nraidt,grai,aintcdt,aintc,wfrac
  use atmosphere_interface,only:tav,rad
  use plant_interface,only:fl_cropemergence,vcover,lai,cofab,albedo,rsc,rsw,fco2tra,swcf,ch,sw_inter,icrop,croptype
  use variables,only:daynr,rsoil,dt,pond,pondm1,runon,runots,reva,epd,qrot,t1900
  use mod_re_global,only:qrosum
  use mod_irrigation,only:nird
  use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::bulk_inlet_temperature,soil_contact
  type(bare_surface15_forcing_t),intent(out)::f
  type(soil_canopy20_result_t),intent(out)::result
  real(real64),intent(out)::atmosphere(3)
  integer,intent(out)::status
  type(soil_canopy20_request_t)::request
  type(bare_surface15_result_t)::bare
  integer::n
  f=bare_surface15_forcing_t();result=soil_canopy20_result_t();atmosphere=0d0;status=E21_CONFIGURATION
  if(.not.configured)return
  ! Read-only original inputs: independent observers can bind both original
  ! scalar/vector water owners and distinguish actual dormant/wet refusals.
  if(input_trace==0)open(newunit=input_trace,file='energy21-original-input.txt',status='new',action='write')
  input_trial_sequence=input_trial_sequence+1
  n=0;if(allocated(r%material))n=size(r%material)
  write(input_trace,'(a,2(1x,es26.17e3),4(1x,i0),1x,l1)')'ORIGINAL21_INPUT', &
   t1900,dt,n,icrop,sw_inter,merge(1,0,fl_cropemergence),fl_cropemergence
  if(icrop>=1.and.icrop<=size(croptype))then
   write(input_trace,'(i0)')croptype(icrop)
  else
   write(input_trace,'(i0)')-1
  end if
  write(input_trace,'(*(es26.17e3,1x))')qrosum,aintcdt,aintc,wfrac,pond,pondm1,epd,lai,vcover,tav,tmn,tmx
  if(n>0.and.n<=size(qrot))write(input_trace,'(*(es26.17e3,1x))')qrot(1:n)
  flush(input_trace)
  status=E21_DOMAIN
  if(swetr/=0.or.swmetdetail/=0.or.swdivide/=1)return
  if(icrop<1.or.icrop>size(croptype))return
  if(croptype(icrop)/=1)return
  ! Instantaneous interception laws may be selected, but no wet energy is owned.
  ! Rutter has persistent storage and is excluded even at zero current flux.
  if(sw_inter<0.or.sw_inter>2)return
  if(any(.not.ieee_is_finite([aintcdt,aintc,wfrac])))return
  if(any([aintcdt,aintc,wfrac]/=0d0))return
  if(any(.not.ieee_is_finite([pond,pondm1,epd])))return
  if(any([pond,pondm1,epd]/=0d0))return
  if(.not.ieee_is_finite(tav).or.tav/=0.5d0*(tmn+tmx))return
  status=E21_WATER
  if(.not.allocated(r%material))return
  n=size(r%material)
  if(n<1.or.n>size(qrot))return
  if(any(.not.ieee_is_finite([dt,nraidt,nird,runon,runots,reva,bulk_inlet_temperature,soil_contact,qrosum])))return
  if(dt<=0d0.or.soil_contact<=0d0)return
  if(any([nraidt,nird,runon,runots,reva,qrosum]<0d0))return
  ! Never turn hydraulic redistribution into a manufactured external donor.
  if(any(.not.ieee_is_finite(qrot(1:n))).or.any(qrot(1:n)<0d0))return
  if(.not.fl_cropemergence)then
   ! An original rotation can begin before emergence. Only actual zero canopy
   ! and zero roots belong to the unchanged, explicitly declared bare owner.
   if(lai/=0d0.or.vcover/=0d0.or.qrosum/=0d0.or.any(qrot(1:n)/=0d0))return
   call trial_original_surface16(r,bulk_inlet_temperature,soil_contact,f,bare,atmosphere,status)
   result%status=status
   if(.not.bare%produced)return
   result%produced=.true.;result%soil_trial_produced=.true.;result%soil=bare%soil
   result%skin_temperature=bare%surface_temperature
   result%net(1)=atmosphere(1);result%contact(1)=atmosphere(2);result%air_temperature=atmosphere(3)
   result%combined_residual=bare%combined_energy_residual
   return
  end if
  request%soil=r
  request%weather=pmdirect_swetr0_weather_t(daynr,rad,tmn,tmx,hum,win,grai)
  request%site=pmdirect_swetr0_site_t(lat,alt,altw,alth,angstroma,angstromb,fwind,rsoil)
  request%canopy=pmdirect_swetr0_canopy_t(fl_cropemergence,lai,vcover,cofab,albedo,rsc,rsw,fco2tra,swcf==2,ch)
  f%soil_contact=soil_contact
  f%rain=(nraidt+nird+runon)*dt;f%rain_temperature=bulk_inlet_temperature
  f%evaporation=reva*dt;f%runoff=runots
  f%forcing_available=.true.;f%rain_temperature_available=.true.;f%actual_water_fluxes=.true.
  ! This is an under-canopy skin, not the old bare-soil declaration.
  request%skin=f
  request%root_withdrawal=qrot(1:n)*dt
  ! Actual original integral.f90 uses this scalar, independently of our vector.
  request%transpiration=qrosum*dt
  request%duration_days=dt;request%temperature_range=caloric_range
  request%actual_root_water_owned=.true.;request%caloric_range_available=.true.
  request%dry_massless_domain_declared=.true.
  call trial_soil_canopy20(request,result);status=result%status
  if(.not.result%produced)return
  atmosphere=[result%net(1),result%contact(1),result%air_temperature]
  f%radiation=result%net(1)*dt/1d4;f%air_contact=result%contact(1)*dt*86400d0/1d4
  f%air_temperature=result%air_temperature
 end subroutine

 subroutine write_surface21(unit,time,step,f,result)
  use variables,only:qrot
  use mod_re_global,only:qrosum
  integer,intent(in)::unit
  real(real64),intent(in)::time,step
  type(bare_surface15_forcing_t),intent(in)::f
  type(soil_canopy20_result_t),intent(in)::result
  integer::n
  if(.not.result%produced)error stop 'Refused Energy21 result cannot be published'
  n=size(result%soil%temperature)
  write(unit,'(a,2(1x,es26.17e3),2(1x,i0))')'ENERGY21_SURFACE',time,step,n,input_trial_sequence
  write(unit,'(*(es26.17e3,1x))')f%radiation,f%air_contact,f%air_temperature,f%soil_contact, &
   f%rain,f%rain_temperature,f%evaporation,f%runoff,result%skin_temperature, &
   result%net(2)*step/1d4,result%contact(2)*step*86400d0/1d4,result%leaf%leaf_temperature, &
   qrosum*step,result%combined_residual,caloric_range
  write(unit,'(*(es26.17e3,1x))')qrot(1:n)*step
  flush(unit)
 end subroutine
end module
