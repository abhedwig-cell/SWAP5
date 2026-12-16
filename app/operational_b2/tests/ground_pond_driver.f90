program ground_pond_contract
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_ground_pond
 use mod_b2_surface_phase_pool
 use mod_phase_energy13
 implicit none
 type(ground_pond_owner_t)::owner,untouched,other,snow_owner,tiny_owner
 type(ground_pond_snapshot_t)::snapshot,stale
 type(ground_pond_projection_t)::projection,old,after
 type(ground_pond_native_ports_t)::ports,bad_ports
 type(ground_pond_trial_t)::trial,bad_trial
 type(b2_phase_pool_parameters_t)::p,bad_p
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::phase,copy
 real(real64)::source,source_error,view_error,identity,out_energy,in_energy
 real(real128)::water_error,exterior,energy_error
 logical::matched
 integer::status,u,count
 character(64),parameter::identity_a=repeat('a',64),identity_b=repeat('b',64)
 p%phase%available=.true.;p%phase%owner='CONTROLLED_GROUND_POND_NATIVE_CONTRACT_NOT_FIELD_ADMISSION'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 call initialize_empty_ground_pond(owner,p,identity_a,2,0d0,0d0,0d0,status)
 if(status==GP_OK)error stop 'wrong original initialization route admitted'
 call initialize_empty_ground_pond(owner,p,identity_a,1,.81464461086275763d0,0d0,0d0,status)
 if(status==GP_OK)error stop 'old8mm pond assigned invented temperature'
 call initialize_empty_ground_pond(owner,p,identity_a,1,0d0,0d0,0d0,status)
 if(status/=GP_OK)error stop 'authorized original empty origin'
 untouched=owner;other=owner
 call observe_ground_pond(owner,1d-8,0d0,0d0,snapshot,projection,status)
 if(status/=GP_STALE)error stop 'changed native alias accepted'
 call initialize_empty_ground_pond(owner,p,identity_a,1,0d0,0d0,0d0,status)
 if(status==GP_OK)error stop 'second initialization overwrote owner'
 open(newunit=u,file='words.dat',access='stream',form='unformatted',status='new')
 projection=ground_pond_projection_t();count=0
 ! CONTROLLED rain fill from authorized empty initialization, same8.146mm
 ! quantity as Helsinki refusal; this is NOT its unknown old thermal history.
 f%rain=8.1464461086275763d0;f%rain_c=15
 ports%observed=.true.;ports%seconds=900;ports%native_liquid_input_mm=f%rain
 call accept_control(owner,projection,f,ports,'controlled8mmfill')
 if(projection%free_liquid_mm<=2.or.projection%ssnow_cm/=0)error stop '2mm overflow or duplicated snow'
 call observe_ground_pond(untouched,0d0,0d0,0d0,snapshot,old,status)
 if(status/=GP_OK.or.old%free_liquid_mm/=0)error stop 'owner deepcopy changed'
 ! Genuine native PW31 freezing at0, no subcooled liquid or skin floor.
 f=b2_phase_pool_forcing_t();f%heat_j_m2=-2d6
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900
 call accept_control(owner,projection,f,ports,'freeze')
 if(projection%temperature_c/=0.or.projection%total_ice_mm<=0.or.projection%snow_origin_ice_mm/=0) &
  error stop 'frozen pond is not native nonsnow ice'
 ! Native original runoff and infiltration are actual independent ports.
 f=b2_phase_pool_forcing_t()
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900
 ports%qtop_mm=-1;ports%runoff_mm=.3d0
 call accept_control(owner,projection,f,ports,'nativeLiquidPorts')
 f=b2_phase_pool_forcing_t();f%heat_j_m2=2d6
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900
 call accept_control(owner,projection,f,ports,'thaw')
 if(projection%total_ice_mm/=0.or.projection%free_liquid_mm<=2)error stop 'thaw or hardcap'
 f=b2_phase_pool_forcing_t();f%heat_j_m2=250000
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900
 ports%qtop_mm=.2d0;ports%epd_mm=.08d0;ports%soil_donor_c=-.044051468541918506d0
 call accept_control(owner,projection,f,ports,'soilDonorPondEvap')
 f=b2_phase_pool_forcing_t();f%vapor_donor_c=3
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900;ports%epd_mm=-.01d0
 call accept_control(owner,projection,f,ports,'signedDeposition')
 ! A stale snapshot/failed trial never advances any canonical/native state.
 call observe_ground_pond(owner,projection%native_pond_cm,projection%ssnow_cm,projection%slw_cm,stale,old,status)
 if(status/=GP_OK)error stop 'snapshot'
 f=b2_phase_pool_forcing_t();ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900
 ports%pond_begin_cm=projection%native_pond_cm;ports%pond_end_cm=projection%native_pond_cm
 call trial_ground_pond(stale,p,f,ports,trial,status)
 if(status/=GP_OK)error stop 'phase proposal'
 call commit_ground_pond(owner,stale,trial,ports%pond_end_cm,projection%ssnow_cm,projection%slw_cm,after,status)
 if(status/=GP_NATIVE)error stop 'unadmitted native water committed'
 bad_ports=ports;bad_ports%runoff_mm=-1
 call trial_ground_pond(stale,p,f,bad_ports,bad_trial,status)
 if(status==GP_OK)error stop 'negative native runoff'
 bad_ports=ports;bad_ports%qtop_mm=ieee_value(0d0,ieee_quiet_nan)
 call trial_ground_pond(stale,p,f,bad_ports,bad_trial,status)
 if(status==GP_OK)error stop 'NaN native port'
 bad_p=p;bad_p%phase%ice_cp=2101
 call trial_ground_pond(stale,bad_p,f,ports,bad_trial,status)
 if(status/=GP_STALE)error stop 'stale material'
 bad_p=p;bad_p%phase%ice_cp=ieee_value(0d0,ieee_quiet_nan)
 call trial_ground_pond(stale,bad_p,f,ports,bad_trial,status)
 if(status/=GP_STALE)error stop 'NaN material'
 f%exfiltration=1
 call trial_ground_pond(stale,p,f,ports,bad_trial,status)
 if(status==GP_OK)error stop 'double native port'
 f=b2_phase_pool_forcing_t();bad_ports=ports;bad_ports%native_liquid_input_mm=1
 call trial_ground_pond(stale,p,f,bad_ports,bad_trial,status)
 if(status/=GP_PORTS)error stop 'unrelated liquid hidden by phase port'
 f=b2_phase_pool_forcing_t();ports%runoff_mm=1d4
 call trial_ground_pond(stale,p,f,ports,bad_trial,status)
 if(status==GP_OK)error stop 'native liquid oversupply hidden'
 call observe_ground_pond(owner,old%native_pond_cm,old%ssnow_cm,old%slw_cm,snapshot,after,status)
 if(status/=GP_OK.or.after%free_liquid_mm/=old%free_liquid_mm)error stop 'rejected trials changed origin'
 f=b2_phase_pool_forcing_t();ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900
 call accept_control(owner,projection,f,ports,'noop')
 call trial_ground_pond(stale,p,f,ports,bad_trial,status)
 call commit_ground_pond(owner,stale,trial,projection%native_pond_cm,projection%ssnow_cm,projection%slw_cm,after,status)
 if(status/=GP_STALE)error stop 'old revision committed'
 call initialize_empty_ground_pond(other,p,identity_b,1,0d0,0d0,0d0,status)
 if(status==GP_OK)error stop 'already initialized owner changed identity'
 ! Snow-retained liquid and Pond are disjoint projections of ONE inventory.
 call initialize_empty_ground_pond(snow_owner,p,identity_b,1,0d0,0d0,0d0,status)
 if(status/=GP_OK)error stop 'snow owner origin'
 after=ground_pond_projection_t();f=b2_phase_pool_forcing_t();f%snow=2;f%snow_c=-5
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900
 call accept_control(snow_owner,after,f,ports,'snow')
 f=b2_phase_pool_forcing_t();f%rain=.5d0;f%rain_c=15
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900;ports%native_liquid_input_mm=.5d0
 call accept_control(snow_owner,after,f,ports,'snowRetainedPlusPond')
 if(after%retained_liquid_mm<=0.or.after%free_liquid_mm<=0)error stop 'snow/pond partition not exercised'
 call initialize_empty_ground_pond(tiny_owner,p,identity_b,1,0d0,0d0,0d0,status)
 after=ground_pond_projection_t();f=b2_phase_pool_forcing_t();f%rain=1d-310;f%rain_c=17
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=900;ports%native_liquid_input_mm=f%rain
 call accept_control(tiny_owner,after,f,ports,'subnormal')
 if(after%free_liquid_mm<=0)error stop 'positive subnormal pond erased'
 close(u)
 print *, 'GROUND_POND_NATIVE_COMPONENT=PASS',count
contains
 subroutine accept_control(o,view,forcing,native,label)
  type(ground_pond_owner_t),intent(inout)::o
  type(ground_pond_projection_t),intent(inout)::view
  type(b2_phase_pool_forcing_t),intent(in)::forcing
  type(ground_pond_native_ports_t),intent(inout)::native
  character(*),intent(in)::label
  type(ground_pond_projection_t)::prior,next
  type(ground_pond_snapshot_t)::origin
  type(ground_pond_trial_t)::first,repeat
  type(b2_phase_pool_result_t)::v,again
  real(real64)::phi,phi2,err0,err1,errid,outj,inj
  real(real128)::dm,energy,external
  logical::match
  integer::st
  call observe_ground_pond(o,view%native_pond_cm,view%ssnow_cm,view%slw_cm,origin,prior,st)
  if(st/=GP_OK)error stop 'controlled observed origin'
  native%pond_begin_cm=prior%native_pond_cm;native%pond_end_cm=prior%native_pond_cm
  call trial_ground_pond(origin,p,forcing,native,first,st)
  if(st/=GP_OK)then
   print *, 'FAILED_CONTROL',label,st
   error stop 'controlled phase proposal'
  endif
  call observe_ground_pond_trial(first,v,next,phi,match,st)
  if(st/=GP_OK.or..not.v%ledger%admissible)error stop 'controlled phase receipt'
  ! Fixture only: emulate the next actual HeadCalc receipt. Production MUST
  ! supply original native solver amounts/certificate, not this assignment.
  native%pond_end_cm=next%native_pond_cm;native%phase_source_applied_mm=phi;native%native_water_admitted=.true.
  call trial_ground_pond(origin,p,forcing,native,repeat,st)
  if(st/=GP_OK)error stop 'controlled repeat phase'
  call observe_ground_pond_trial(repeat,again,next,phi2,match,st,err0,err1,errid,outj,inj)
  if(st/=GP_OK.or..not.match.or.phi/=phi2)error stop 'controlled native ports matching'
  if(any(v%caloric%m1/=again%caloric%m1).or.any(v%caloric%source_out/=again%caloric%source_out))error stop 'retry changed phase'
  ! Accessors return deep copies; corrupting one cannot grant/alter commit.
  v%caloric%m1=huge(0d0);v%candidate%water%liquid=huge(0d0)
  call observe_ground_pond_trial(repeat,v,next,phi2,match,st)
  if(.not.v%produced.or.any(v%caloric%m1/=again%caloric%m1))error stop 'trial copy leaked'
  dm=real(next%free_liquid_mm,real128)+next%retained_liquid_mm+next%total_ice_mm- &
   real(prior%free_liquid_mm,real128)-prior%retained_liquid_mm-prior%total_ice_mm- &
   real(forcing%rain,real128)-forcing%snow-forcing%material_liquid_in-forcing%material_ice_in- &
   real(native%qtop_mm,real128)+native%runoff_mm+native%reva_mm+native%epd_mm+native%pack_vapor_mm
  if(abs(dm)>real(PE_MASS_LIMIT,real128))error stop 'independent unique water stock'
  call observe_exterior_phase_energy13(v%caloric,external,st)
  energy=sum(real(v%ledger%u1,real128))-sum(real(v%ledger%u0,real128))-external
  if(st/=PE_OK.or.abs(energy)>real(PE_ENERGY_LIMIT,real128))error stop 'independent native exterior energy'
  call commit_ground_pond(o,origin,repeat,native%pond_end_cm,prior%ssnow_cm,prior%slw_cm,view,st)
  if(st/=GP_OK)error stop 'controlled atomic commit'
  write(u)view%native_pond_cm,view%ssnow_cm,view%slw_cm,view%free_liquid_mm,view%retained_liquid_mm, &
   view%total_ice_mm,view%snow_origin_ice_mm,view%temperature_c,view%energy_j_m2,phi2,err0,err1,errid,outj,inj, &
   v%caloric%m0,v%caloric%m1,v%caloric%source_in,v%caloric%source_out,v%caloric%source_t,v%caloric%transfer,v%caloric%heat
  count=count+1
  print *, 'CASE',label,view%free_liquid_mm,view%total_ice_mm,view%ssnow_cm,view%slw_cm, &
   view%temperature_c,phi2,real(dm,real64),real(energy,real64)
 end subroutine
end program
