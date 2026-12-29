program actual_partition
 use iso_fortran_env,only:int64,real64
 use mod_pmdirect_swetr0_process
 use original_penman19,only:penmon,original_raw19,original_net19,original_contact19, &
  lat,alt,altw,alth,fwind,angstroma,angstromb,tav,rad,tmn,tmx,hum,win,swmetdetail,n_metdetail,swdivide,es0,et0,ew0,ep0
 use plant_interface,only:fl_cropemergence,swcf,ch,albedo,rsc,rsw,lai
 implicit none
 type(pmdirect_swetr0_weather_t)::w
 type(pmdirect_swetr0_site_t)::s
 type(pmdirect_swetr0_canopy_t)::c
 type(pmdirect_swetr0_daily_result_t)::plain,queried,bare,pond
 type(pmdirect_swetr0_diagnostics_t)::pd,qd,bd,wd
 real(real64)::raw(3),net(3),contact(3),ta,bare_q(3),pond_q(3),unused(3),expected(4),rates(4)
 logical::available,bare_available,pond_available
 integer::k,u
 open(newunit=u,file='PUBLIC_RESULTS.bin',status='replace',access='stream',form='unformatted')
 do k=1,10
  call fixture(k)
  call evaluate_pmdirect_swetr0_daily(w,s,c,plain,pd)
  call evaluate_pmdirect_bare_surface16_daily(w,s,c,bare,bd,bare_q,bare_available)
  call evaluate_pmdirect_unvegetated_surface17_daily(w,s,c,pond,wd,unused,pond_q,pond_available)
  write(u)k,transfer(plain,[0_int64],9),pd%status,pd%daily_result_produced,pd%interval_result_produced
  write(u)transfer(bare,[0_int64],9),bd%status,bd%daily_result_produced,bd%interval_result_produced,bare_q,bare_available
  write(u)transfer(pond,[0_int64],9),wd%status,wd%daily_result_produced,wd%interval_result_produced,unused,pond_q,pond_available
  ! QUERY19_BEGIN
  call evaluate_pmdirect_canopy_partition19_daily(w,s,c,queried,qd,raw,net,contact,ta,available)
  if(any(transfer(plain,[0_int64],9)/=transfer(queried,[0_int64],9)))error stop 'QUERY_CHANGED_ET'
  if(qd%status/=pd%status.or.(qd%daily_result_produced.neqv.pd%daily_result_produced).or. &
    (qd%interval_result_produced.neqv.pd%interval_result_produced))error stop 'QUERY_CHANGED_STATUS'
  if(available.neqv.(k<=5))error stop 'UNEXPECTED_PARTITION_DOMAIN'
  expected=0
  if(k<=5)then
   lat=s%latitude_degrees;alt=s%altitude_m;altw=s%wind_measurement_height_m;alth=s%humidity_measurement_height_m
   fwind=s%wind_function_factor;angstroma=s%angstrom_a;angstromb=s%angstrom_b
   tav=.5d0*(w%minimum_air_temperature_c+w%maximum_air_temperature_c);rad=w%radiation_j_m2_d
   tmn=w%minimum_air_temperature_c;tmx=w%maximum_air_temperature_c;hum=w%vapour_pressure_kpa;win=w%wind_speed_m_s
   swmetdetail=0;n_metdetail=1;swdivide=1;fl_cropemergence=c%crop_emerged;swcf=1
   if(c%use_crop_height_for_aerodynamics)swcf=2
   ch=c%crop_height_cm;albedo=c%albedo;rsc=c%dry_canopy_resistance_s_m;rsw=c%wet_canopy_resistance_s_m;lai=c%lai
   call penmon(w%day_of_year,0,s%soil_surface_resistance_s_m,c%vegetation_cover_fraction)
   expected=[es0,et0,ew0,ep0];rates=[plain%es0_mm_per_day,plain%et0_mm_per_day,plain%ew0_mm_per_day,plain%ep0_mm_per_day]
   if(any(abs(raw-original_raw19)>128d0*epsilon(1d0)*max(1d0,abs(original_raw19))))error stop 'ORIGINAL_RAW_RADIATION_CHANGED'
   if(any(abs(net-original_net19)>128d0*epsilon(1d0)*max(1d0,abs(original_net19))))error stop 'ORIGINAL_PARTITION_CHANGED'
   if(any(abs(contact-original_contact19)>128d0*epsilon(1d0)*max(1d0,abs(original_contact19))))error stop 'ORIGINAL_CONTACT_CHANGED'
   if(any(abs(rates-expected)>128d0*epsilon(1d0)*max(1d0,abs(expected))))error stop 'ORIGINAL_PM_RATES_CHANGED'
  else
   if(any(raw/=0d0).or.any(net/=0d0).or.any(contact/=0d0).or.ta/=0d0)error stop 'UNAVAILABLE_PARTITION_PUBLISHED'
  endif
  write(*,*)'PARTITION',k,available,c%vegetation_cover_fraction
  write(*,'(*(es26.17e3,1x))')raw,net,contact,ta
  write(*,'(*(es26.17e3,1x))')original_raw19,original_net19,original_contact19
  ! QUERY19_END
 enddo
 close(u)
contains
 subroutine fixture(k)
  integer,intent(in)::k
  w=pmdirect_swetr0_weather_t(150,18d6,10d0,22d0,1.4d0,2d0,0d0)
  s=pmdirect_swetr0_site_t(52d0,7d0,2d0,2d0,.25d0,.5d0,1d0,100d0)
  c=pmdirect_swetr0_canopy_t(.true.,2d0,.4d0,0d0,.23d0,70d0,0d0,1d0,.false.,0d0)
  select case(k)
  case(2);c%vegetation_cover_fraction=.15d0;c%albedo=.3d0;c%crop_height_cm=80d0;c%use_crop_height_for_aerodynamics=.true.
  case(3);c%vegetation_cover_fraction=.85d0;c%lai=4d0;w%wind_speed_m_s=.2d0
  case(4);w%minimum_air_temperature_c=3d0;w%maximum_air_temperature_c=9d0;w%radiation_j_m2_d=8d6
  case(5);w%radiation_j_m2_d=0d0
  case(6);c%crop_emerged=.false.;c%lai=0;c%vegetation_cover_fraction=0
  case(7);c%vegetation_cover_fraction=1d0
  case(8);c%crop_emerged=.false.
  case(9);c%vegetation_cover_fraction=1d-6
  case(10);w%day_of_year=0
  end select
 end subroutine
end program
