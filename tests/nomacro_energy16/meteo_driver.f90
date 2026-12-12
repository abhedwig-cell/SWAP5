! Actual original penmon diagnostic reference and exact admitted ET preservation.
program meteo_reference
 use iso_fortran_env,only:int64,real64
 use mod_pmdirect_swetr0_process
 use mod_reference_et_demand_process
 use parent_mod_pmdirect_swetr0_process,only:oldw_t=>pmdirect_swetr0_weather_t,olds_t=>pmdirect_swetr0_site_t, &
  oldc_t=>pmdirect_swetr0_canopy_t,oldr_t=>pmdirect_swetr0_daily_result_t,oldd_t=>pmdirect_swetr0_diagnostics_t, &
  old_direct=>evaluate_pmdirect_swetr0_daily
 use parent_mod_reference_et_demand_process,only:oldtw_t=>traditional_pm_weather_t,oldp_t=>daily_atmospheric_demand_parameters_t, &
  oldtr_t=>traditional_pm_daily_result_t,oldtd_t=>reference_et_demand_diagnostics_t,old_traditional=>evaluate_traditional_pm_daily
 use mod_energy16_original_meteo_query,only:original_penmon=>penmon,original_surface_probe, &
  oldlat=>lat,oldalt=>alt,oldaltw=>altw,oldalth=>alth,olda=>angstroma,oldb=>angstromb,oldwind=>fwind, &
  oldmin=>tmn,oldmax=>tmx,oldhum=>hum,oldwin=>win,olddivide=>swdivide,n_metdetail
 use atmosphere_interface,only:tav,rad
 use plant_interface,only:fl_cropemergence,vcover,lai,cofab,albedo,rsc,rsw,fco2tra,swcf,ch
 use mod_swap_base,only:swmetdetail
 implicit none
 type(traditional_pm_weather_t)::w
 type(daily_atmospheric_demand_parameters_t)::p
 type(traditional_pm_daily_result_t)::result,plain
 type(reference_et_demand_diagnostics_t)::diag,plain_diag
 type(oldtw_t)::oldw
 type(oldp_t)::oldp
 type(oldtr_t)::oldresult
 type(oldtd_t)::olddiag
 type(pmdirect_swetr0_weather_t)::wd
 type(pmdirect_swetr0_site_t)::sd
 type(pmdirect_swetr0_canopy_t)::cd
 type(pmdirect_swetr0_daily_result_t)::rd,pd
 type(pmdirect_swetr0_diagnostics_t)::dd,pdd
 type(oldw_t)::owd
 type(olds_t)::osd
 type(oldc_t)::ocd
 type(oldr_t)::ord
 type(oldd_t)::odd
 real(real64)::energy(3),expected(3),values(9)
 integer::i,branch,cfbs_switch
 logical::available
 w=traditional_pm_weather_t(150,18d6,10d0,22d0,1.4d0,2d0,.52d0)
 p%mode=0;p%site=traditional_pm_site_t(52d0,7d0,2d0,2d0,.25d0,.5d0,1d0,100d0)
 p%canopy=traditional_pm_canopy_t(.false.,0d0,0d0,0d0,.23d0,70d0,0d0,1d0,.false.,0d0)
 swmetdetail=0;n_metdetail=1
 do branch=0,1
  do i=1,4
   p%canopy%crop_emerged=i==3;p%canopy%lai=0d0;p%canopy%vegetation_cover_fraction=0d0
   if(i==3)then
    p%canopy%lai=2d0;p%canopy%vegetation_cover_fraction=.4d0
   end if
   w%day_of_year=150;if(i==4)w%day_of_year=0
   p%soil_factor_enabled=i==2;p%soil_factor=.8d0;cfbs_switch=0;if(i==2)cfbs_switch=1
   oldw=transfer(w,oldw);oldp=transfer(p,oldp)
   wd=transfer(w,wd);sd=transfer(p%site,sd);cd=transfer(p%canopy,cd)
   owd=transfer(wd,owd);osd=transfer(sd,osd);ocd=transfer(cd,ocd)
   if(branch==0)then
    call old_traditional(oldw,oldp,oldresult,olddiag)
    call evaluate_traditional_pm_daily(w,p,plain,plain_diag)
    call evaluate_traditional_bare_surface16_daily(w,p,result,diag,energy,available)
    if(any(transfer(result,[0_int64],9)/=transfer(oldresult,[0_int64],9)))error stop 'traditional admitted ET changed'
    if(any(transfer(result,[0_int64],9)/=transfer(plain,[0_int64],9)))error stop 'traditional query changed default ET'
    if(diag%status/=olddiag%status.or.(diag%result_produced.neqv.olddiag%result_produced))error stop 'traditional status changed'
    values=transfer(result,values)
   else
    call old_direct(owd,osd,ocd,ord,odd)
    call evaluate_pmdirect_swetr0_daily(wd,sd,cd,pd,pdd)
    call evaluate_pmdirect_bare_surface16_daily(wd,sd,cd,rd,dd,energy,available)
    if(any(transfer(rd,[0_int64],9)/=transfer(ord,[0_int64],9)))error stop 'PMdirect admitted ET changed'
    if(any(transfer(rd,[0_int64],9)/=transfer(pd,[0_int64],9)))error stop 'PMdirect query changed default ET'
    if(dd%status/=odd%status.or.(dd%daily_result_produced.neqv.odd%daily_result_produced))error stop 'PMdirect status changed'
    values=transfer(rd,values)
   end if
   expected=0
   if(i<=2)then
    tav=.5d0*(w%minimum_air_temperature_c+w%maximum_air_temperature_c);rad=w%radiation_j_m2_d
    oldlat=p%site%latitude_degrees;oldalt=p%site%altitude_m;oldaltw=2d0;oldalth=2d0;olda=.25d0;oldb=.5d0;oldwind=1d0
    oldmin=w%minimum_air_temperature_c;oldmax=w%maximum_air_temperature_c;oldhum=w%vapour_pressure_kpa;oldwin=w%wind_speed_m_s
    olddivide=branch;fl_cropemergence=.false.;vcover=0d0;lai=0d0;cofab=0d0;albedo=.23d0
    rsc=70d0;rsw=0d0;fco2tra=1d0;swcf=1;ch=0d0
    call original_penmon(w%day_of_year,cfbs_switch,p%site%soil_surface_resistance_s_m,vcover)
    expected=original_surface_probe
    if(.not.available)error stop 'actual bare atmosphere missing'
    if(any(abs(energy-expected)>128d0*epsilon(1d0)*max(1d0,abs(expected))))error stop 'actual original Penman intermediates differ'
   else
    if(available.or.any(energy/=0d0))error stop 'unavailable bare atmosphere falsely produced'
   end if
   write(*,*)'PM',branch,i,available
   write(*,'(*(es26.17e3,1x))')energy,expected,values
  end do
 end do
end program
