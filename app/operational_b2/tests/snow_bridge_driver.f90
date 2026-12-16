program snow_bridge_contract
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use MOD_snow,only:ssnow,slw,gsnow,snrai,melt,subl
 use mod_b2_surface_phase_pool
 use mod_operational_b2_snow
 implicit none
 type(operational_snow_snapshot_t)::base,next
 type(operational_snow_flux_t)::flux
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::trial,bad
 real(real64)::stocks(6)
 integer::status
 ssnow=1;slw=0
 call initialize_operational_snow(-2d0,'EMPTY_INITIAL_STOCK',status)
 if(status==0)error stop 'nonempty undeclared initialization accepted'
 call initialize_operational_snow(-2d0,'EXPLICIT_LEGACY_ALL_ICE_SNOW_ORIGIN',status)
 if(status/=0)error stop 'explicit initial snow rejected'
 call observe_operational_snow(base,status)
 if(status/=0.or.base%pool%water%ice/=10.or.base%pool%snow_ice/=10)error stop 'native snapshot mapping'
 p%phase%available=.true.;p%phase%owner='operational-snow-contract-not-field-qualification'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.07d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.3d0;p%ice_k=2.2d0;p%water_k=.6d0
 ! Real PW31/E13 trial: snowfall plus heat, with native stock still untouched.
 f%snow=2;f%snow_c=-2
 call trial_b2_surface_phase_pool(p,base%pool,f,trial)
 if(.not.trial%produced)error stop 'actual native phase trial refused'
 flux%snow_in=2
 stocks=[ssnow,slw,gsnow,snrai,melt,subl]
 bad=trial;bad%candidate%water%ice=bad%candidate%water%ice+1
 call commit_operational_snow(base,bad,flux,3600d0,status,3d0)
 if(status==0)error stop 'wrong candidate mass accepted'
 if(any(stocks/=[ssnow,slw,gsnow,snrai,melt,subl]))error stop 'rejected mass changed native state'
 flux%snow_in=3
 call commit_operational_snow(base,trial,flux,3600d0,status,3d0)
 if(status/=OP_SNOW_BALANCE)error stop 'wrong boundary mass accepted'
 if(any(stocks/=[ssnow,slw,gsnow,snrai,melt,subl]))error stop 'rejected boundary changed native state'
 flux%snow_in=2
 bad=trial;bad%candidate%water%temperature=ieee_value(0d0,ieee_quiet_nan)
 call commit_operational_snow(base,bad,flux,3600d0,status,3d0)
 if(status==0.or.any(stocks/=[ssnow,slw,gsnow,snrai,melt,subl]))error stop 'NaN commit mutation'
 call commit_operational_snow(base,trial,flux,3600d0,status,3d0)
 if(status/=0.or.ssnow/=1.2d0.or.slw/=0.or.abs(gsnow-7.2d0)>1d-14)error stop 'actual snow commit'
 call observe_operational_snow(next,status)
 if(status/=0.or.next%pool%snow_ice/=12)error stop 'snow origin lost'
 stocks=[ssnow,slw,gsnow,snrai,melt,subl]
 call commit_operational_snow(base,trial,flux,3600d0,status,3d0)
 if(status/=OP_SNOW_STALE.or.any(stocks/=[ssnow,slw,gsnow,snrai,melt,subl]))error stop 'double commit'
 ! Actual PW31 complete fusion + accepted liquid transfer to soil; this is
 ! synthetic interface verification, not a meteorological/field energy claim.
 base=next;f=b2_phase_pool_forcing_t();flux=operational_snow_flux_t()
 f%heat_j_m2=12d0*(333580d0+2100d0*2d0);f%infiltration=12
 call trial_b2_surface_phase_pool(p,base%pool,f,trial)
 if(.not.trial%produced)error stop 'native complete melt refused'
 flux%drain_to_soil=12
 call commit_operational_snow(base,trial,flux,86400d0,status,0d0)
 if(status/=0.or.ssnow/=0.or.slw/=0.or.melt/=0)error stop 'complete melt bridge projection'
 if(trial%infiltration/=12)error stop 'actual drain receipt lost'
 call observe_operational_snow(base,status)
 if(status/=0.or.base%pool%snow_ice/=0)error stop 'snow origin after complete melt'
 ! Refrozen rain is surface ice, not newly invented snow-origin ice.
 f=b2_phase_pool_forcing_t();flux=operational_snow_flux_t()
 f%rain=1;f%heat_j_m2=-333580d0
 call trial_b2_surface_phase_pool(p,base%pool,f,trial)
 if(.not.trial%produced)error stop 'native refreeze refused'
 flux%rain_in=1
 call commit_operational_snow(base,trial,flux,3600d0,status,0d0)
 if(status/=0)error stop 'native refreeze handoff refused'
 call observe_operational_snow(base,status)
 if(status/=0.or.base%pool%snow_ice/=0.or.base%pool%water%ice/=1)error stop 'refreeze snow tracer'
 ! Zero-time structural release: incoming cold canopy material retains its
 ! origin; no exterior snowfall or previous interval rate is manufactured.
 f=b2_phase_pool_forcing_t();flux=operational_snow_flux_t()
 f%material_ice_in=.25d0;f%material_ice_c=-1d0
 f%snow=.5d0;f%snow_c=-1d0
 call trial_b2_surface_phase_pool(p,base%pool,f,trial)
 if(.not.trial%produced)error stop 'material phase trial refused'
 flux%material_in=.75d0
 stocks=[ssnow,slw,gsnow,snrai,melt,subl]
 bad=trial;bad%caloric%heat=1d0
 call commit_operational_snow_material(base,bad,flux,status)
 if(status==0.or.any(stocks/=[ssnow,slw,gsnow,snrai,melt,subl]))error stop 'event heat mutation'
 flux%snow_in=.5d0;flux%material_in=.25d0
 call commit_operational_snow_material(base,trial,flux,status)
 if(status==0.or.any(stocks/=[ssnow,slw,gsnow,snrai,melt,subl]))error stop 'event exterior source'
 flux%snow_in=0;flux%material_in=.75d0
 call commit_operational_snow_material(base,trial,flux,status)
 if(status/=0)error stop 'zero time material commit refused'
 if(any(stocks(3:6)/=[gsnow,snrai,melt,subl]))error stop 'event changed interval rates'
 call observe_operational_snow(next,status)
 if(status/=0.or.next%pool%snow_ice/=.5d0)error stop 'event snow tracer'
 if(abs(ssnow-.175d0)>1d-15)error stop 'event stock projection'
 stocks=[ssnow,slw,gsnow,snrai,melt,subl]
 call commit_operational_snow_material(base,trial,flux,status)
 if(status/=OP_SNOW_STALE.or.any(stocks/=[ssnow,slw,gsnow,snrai,melt,subl]))error stop 'event repeated'
 ! Native model interference is detected instead of silently resynchronizing.
 ssnow=1
 call observe_operational_snow(next,status)
 if(status/=OP_SNOW_STALE)error stop 'external native stock mutation invisible'
 print '(a)','PASS actual PW31/E13 + original snow globals: initialize, trial, reject, commit, stale, fusion'
end program
