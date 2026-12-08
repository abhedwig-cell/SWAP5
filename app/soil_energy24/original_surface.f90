! Read-only original simple-crop water/weather binding to the admitted E20 core.
module mod_original_surface24
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t
 use mod_original_surface16,only:trial_original_surface16
 use mod_soil_canopy_energy20,only:soil_canopy20_request_t,soil_canopy20_result_t,soil_canopy24_request_t,soil_canopy24_result_t,trial_soil_canopy24
 use mod_canopy_state24,only:inventory24,commit_inventory24
 implicit none
 private
 integer,parameter,public::E24_DOMAIN=2401,E24_WATER=2402,E24_CONFIGURATION=2403
 real(real64),save::caloric_range(2)=0d0
 logical,save::configured=.false.
 integer,save::input_trace=0,input_trial_sequence=0
 real(real64),save::wet_trace(12)=0d0
 public::configure_surface24,trial_original_surface24,write_surface24,accept_surface24
contains
 subroutine configure_surface24(temperature_range)
  real(real64),intent(in)::temperature_range(2)
  if(any(.not.ieee_is_finite(temperature_range)))error stop 'Nonfinite Energy22 caloric range'
  if(temperature_range(1)<0d0.or.temperature_range(2)<=temperature_range(1))error stop 'Invalid Energy22 caloric range'
  caloric_range=temperature_range;configured=.true.
 end subroutine

 subroutine trial_original_surface24(r,bulk_inlet_temperature,soil_contact,f,result,atmosphere,status)
  use mod_swap_base,only:swetr,swmetdetail,swrain
  use mod_meteo,only:swdivide,lat,alt,altw,alth,angstroma,angstromb,fwind,tmn,tmx,hum,win,nraidt,grai,aintcdt,aintc,wfrac,graidt
  use atmosphere_interface,only:tav,rad
  use plant_interface,only:fl_cropemergence,vcover,lai,cofab,albedo,rsc,rsw,fco2tra,swcf,ch,sw_inter,icrop,croptype,sicact,crsflx_in,crsflx_out,siccaploss
  use variables,only:daynr,rsoil,dt,pond,pondm1,runon,runots,reva,epd,qrot,t1900
  use mod_re_global,only:qrosum
  use mod_irrigation,only:nird,gird
  use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::bulk_inlet_temperature,soil_contact
  type(bare_surface15_forcing_t),intent(out)::f
  type(soil_canopy20_result_t),intent(out)::result
  real(real64),intent(out)::atmosphere(3)
  integer,intent(out)::status
  type(soil_canopy20_request_t)::request
  type(soil_canopy24_request_t)::wet_request
  type(soil_canopy24_result_t)::wet_result
  real(real64)::water_error,water_scale,stock0,stock1,initial_t,intercepted,vapor
  integer::witness
  type(bare_surface15_result_t)::bare
  integer::n
  f=bare_surface15_forcing_t();result=soil_canopy20_result_t();atmosphere=0d0;wet_trace=0d0;status=E24_CONFIGURATION
  if(.not.configured)return
  ! Read-only original inputs: independent observers can bind both original
  ! scalar/vector water owners and distinguish actual dormant/wet refusals.
  if(input_trace==0)open(newunit=input_trace,file='energy24-original-input.txt',status='new',action='write')
  input_trial_sequence=input_trial_sequence+1
  n=0;if(allocated(r%material))n=size(r%material)
  write(input_trace,'(a,2(1x,es26.17e3),4(1x,i0),1x,l1)')'ORIGINAL24_INPUT', &
   t1900,dt,n,icrop,sw_inter,merge(1,0,fl_cropemergence),fl_cropemergence
  if(icrop>=1.and.icrop<=size(croptype))then
   write(input_trace,'(i0)')croptype(icrop)
  else
   write(input_trace,'(i0)')-1
  end if
  write(input_trace,'(*(es26.17e3,1x))')qrosum,aintcdt,aintc,wfrac,pond,pondm1,epd,lai,vcover,tav,tmn,tmx,graidt,gird,nraidt,nird,bulk_inlet_temperature,runon,runots,reva
  if(n>0.and.n<=size(qrot))write(input_trace,'(*(es26.17e3,1x))')qrot(1:n)
  flush(input_trace)
  status=E24_DOMAIN
  if(swetr/=0.or.swmetdetail/=0.or.swdivide/=1.or.swrain/=0)return
  if(icrop<1.or.icrop>size(croptype))return
  if(croptype(icrop)/=1)return
  ! This separately named route owns finite original Rutter storage.
  if(sw_inter<0.or.sw_inter>3.or.(fl_cropemergence.and.sw_inter/=3))return
  if(siccaploss/=0d0)return
  call inventory24(t1900,dt,sicact,stock0,stock1,initial_t,intercepted,vapor,witness,status)
  if(status/=0)return
  status=E24_DOMAIN
  if(intercepted/=crsflx_in*dt.or.vapor/=crsflx_out*dt.or.intercepted/=aintcdt*dt)return
  wet_trace=[intercepted,vapor,bulk_inlet_temperature,0d0,0d0,0d0,stock0,stock1,initial_t,0d0,0d0,0d0]
  if(sw_inter==0.and.fl_cropemergence)return
  if(any(.not.ieee_is_finite([aintcdt,aintc,wfrac,graidt,gird,nraidt,nird])))return
  if(any([aintcdt,aintc,wfrac,graidt,gird,nraidt,nird]<0d0).or.wfrac>1d0)return
  ! Rutter owns crsflx_in/out; aintc belongs to the instantaneous laws.
  if(graidt/=grai)return
  ! Fresh gross/net/interception volume check, never a balancing remainder.
  water_error=(graidt+gird-nraidt-nird-aintcdt)*dt
  water_scale=(graidt+gird+nraidt+nird+aintcdt)*dt
  if(abs(water_error)>min(1d-10,128d0*epsilon(1d0)*water_scale))return
  if(any(.not.ieee_is_finite([pond,pondm1,epd])))return
  if(any([pond,pondm1,epd]/=0d0))return
  if(.not.ieee_is_finite(tav).or.tav/=0.5d0*(tmn+tmx))return
  status=E24_WATER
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
   if(lai/=0d0.or.vcover/=0d0.or.qrosum/=0d0.or.any(qrot(1:n)/=0d0).or.aintcdt/=0d0.or.stock0/=0d0.or.stock1/=0d0.or.vapor/=0d0)return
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
  request%dry_massless_domain_declared=.false.
  wet_request%coupled=request
  wet_request%interception_in=intercepted;wet_request%interception_vapor=vapor
  wet_request%water0=stock0;wet_request%water1=stock1;wet_request%temperature0=initial_t
  wet_request%actual_inventory_owned=.true.;wet_request%initial_temperature_available=.true.
  wet_request%rain_temperature=bulk_inlet_temperature
  wet_request%actual_interception_owned=.true.;wet_request%rain_donor_available=.true.
  wet_request%finite_water_warm_leaf_declared=.true.
  call trial_soil_canopy24(wet_request,wet_result);status=wet_result%status
  if(.not.wet_result%produced)return
  result=wet_result%coupled
  wet_trace=[wet_request%interception_in,wet_request%interception_vapor,bulk_inlet_temperature, &
   wet_result%canopy%interception_mass_residual,wet_result%canopy%intercepted_rain_energy,wet_result%canopy%intercepted_vapor_energy, &
   stock0,stock1,initial_t,wet_result%canopy%storage_initial,wet_result%canopy%storage_final,wet_result%canopy%storage_change]
  if(.not.result%produced)return
  atmosphere=[result%net(1),result%contact(1),result%air_temperature]
  f%radiation=result%net(1)*dt/1d4;f%air_contact=result%contact(1)*dt*86400d0/1d4
  f%air_temperature=result%air_temperature
 end subroutine

 subroutine accept_surface24(time,step,result,status)
  use plant_interface,only:sicact
  real(real64),intent(in)::time,step
  type(soil_canopy20_result_t),intent(in)::result
  integer,intent(out)::status
  real(real64)::s0,s1,t0,inflow,vapor,temperature
  integer::witness
  call inventory24(time,step,sicact,s0,s1,t0,inflow,vapor,witness,status)
  if(status/=0)return
  temperature=t0
  if(result%leaf%produced)temperature=result%leaf%leaf_temperature
  call commit_inventory24(time,step,temperature,status)
 end subroutine

 subroutine write_surface24(unit,time,step,f,result)
  use variables,only:qrot
  use mod_re_global,only:qrosum
  integer,intent(in)::unit
  real(real64),intent(in)::time,step
  type(bare_surface15_forcing_t),intent(in)::f
  type(soil_canopy20_result_t),intent(in)::result
  integer::n
  if(.not.result%produced)error stop 'Refused Energy22 result cannot be published'
  n=size(result%soil%temperature)
  write(unit,'(a,2(1x,es26.17e3),2(1x,i0))')'ENERGY24_SURFACE',time,step,n,input_trial_sequence
  write(unit,'(*(es26.17e3,1x))')f%radiation,f%air_contact,f%air_temperature,f%soil_contact, &
   f%rain,f%rain_temperature,f%evaporation,f%runoff,result%skin_temperature, &
   result%net(2)*step/1d4,result%contact(2)*step*86400d0/1d4,result%leaf%leaf_temperature, &
   qrosum*step,result%combined_residual,caloric_range
  write(unit,'(*(es26.17e3,1x))')qrot(1:n)*step
  write(unit,'(*(es26.17e3,1x))')wet_trace
  flush(unit)
 end subroutine
end module
