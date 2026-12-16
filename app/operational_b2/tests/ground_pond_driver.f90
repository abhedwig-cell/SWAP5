program ground_pond_contract
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_ground_pond
 use mod_b2_surface_phase_pool
 use mod_b2_canopy_capacity_release
 use mod_phase_energy13
 implicit none
 type(ground_pond_owner_t)::owner,untouched,other,snow_owner,tiny_owner,bare_owner
 type(ground_pond_snapshot_t)::snapshot,stale
 type(ground_pond_projection_t)::projection,old,after
 type(ground_pond_native_ports_t)::ports,bad_ports
 type(ground_pond_trial_t)::trial,bad_trial
 type(b2_phase_pool_parameters_t)::p,bad_p
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::phase,copy
 type(b2_phase_pool_state_t)::canopy_event,canonical_copy
 type(b2_canopy_capacity_release_t)::release
 real(real64)::source,source_error,view_error,identity,out_energy,in_energy
 real(real128)::water_error,exterior,energy_error,hl,hv,bare_q
 type(phase_energy13_request_t)::caloric
 logical::matched
 logical::structural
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
 ! Actual zero-volume soil interface: its hydraulic input equals vapor loss,
 ! not a finite surface inventory or a retained evaporation-demand cache.
 call initialize_empty_ground_pond(bare_owner,p,identity_b,1,0d0,0d0,0d0,status)
 call observe_ground_pond(bare_owner,0d0,0d0,0d0,snapshot,old,status)
 if(status/=GP_OK)error stop 'bare authorized origin'
 call initialize_b2_pool_caloric(caloric,p)
 call observe_specific_enthalpy_phase_energy13(caloric,2,-.01d0,.true.,hv,status)
 if(status/=PE_OK)error stop 'bare native vapor h'
 call observe_specific_enthalpy_phase_energy13(caloric,1,2d0,.true.,hl,status)
 if(status/=PE_OK)error stop 'bare native soil donor h'
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%native_water_admitted=.true.
 ports%seconds=900;ports%qtop_mm=.001d0;ports%reva_mm=.001d0;ports%soil_donor_c=2
 bare_q=real(ports%reva_mm,real128)*hv-real(ports%qtop_mm,real128)*hl
 call trial_ground_pond_bare_interface(snapshot,p,ports,-.01d0,real(bare_q,real64),trial,status)
 if(status/=GP_OK)error stop 'native exact-empty interface'
 call observe_ground_pond_trial(trial,phase,after,source,matched,status)
 if(status/=GP_OK.or..not.matched.or.any(phase%caloric%m1/=0))error stop 'bare no ghost inventory'
 call observe_exterior_phase_energy13(phase%caloric,exterior,status)
 if(status/=PE_OK.or.abs(exterior)>real(PE_ENERGY_LIMIT,real128))error stop 'bare independent exterior'
 write(u)phase%caloric%source_in,phase%caloric%source_out,phase%caloric%source_t,phase%caloric%transfer, &
  phase%caloric%heat,phase%ledger%energy_column,phase%ledger%water_column
 bad_ports=ports;bad_ports%pond_end_cm=nearest(0d0,1d0)
 call trial_ground_pond_bare_interface(snapshot,p,bad_ports,-.01d0,real(bare_q,real64),bad_trial,status)
 if(status==GP_OK)error stop 'positive Pond hidden as empty interface'
 call trial_ground_pond_bare_interface(snapshot,p,ports,-.01d0,real(bare_q,real64)+1d0,bad_trial,status)
 if(status==GP_OK)error stop 'bare true physical energy mismatch admitted'
 bad_ports=ports;bad_ports%epd_mm=bad_ports%reva_mm;bad_ports%reva_mm=0
 call trial_ground_pond_bare_interface(snapshot,p,bad_ports,-.01d0,real(bare_q,real64),bad_trial,status)
 if(status==GP_OK)error stop 'surface EPD substituted for empty-interface soil REVA'
 bad_ports=ports;bad_ports%native_water_admitted=.false.
 call trial_ground_pond_bare_interface(snapshot,p,bad_ports,-.01d0,real(bare_q,real64),bad_trial,status)
 if(status==GP_OK)error stop 'unadmitted native water accepted'
 print *, 'EXACT_EMPTY_INTERFACE=PASS',real(bare_q,real64)
 call check_alias_gauge(1d0)
 call check_alias_gauge(-1d0)
 call check_alias_gauge(1d0,1d-310)
 call check_alias_gauge(-1d0,1d-310)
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
 ! Native zero-time capacity transfer. No artificial interval/native water
 ! admission: the opaque event can only be made by the native release owner.
 call observe_ground_pond(owner,projection%native_pond_cm,projection%ssnow_cm,projection%slw_cm,snapshot,old,status)
 call ground_pond_snapshot_state(snapshot,canonical_copy,old,status)
 if(status/=GP_OK)error stop 'capacity canonical snapshot'
 canopy_event%water%liquid=.1d0;canopy_event%water%temperature=20
 call trial_ground_pond_capacity(snapshot,p,canopy_event,.05d0,release,f,trial,status)
 if(status/=GP_OK.or..not.release%released)error stop 'native capacity transaction'
 call observe_ground_pond_trial(trial,phase,after,source,matched,status,structural_event=structural)
 if(status/=GP_OK.or..not.matched.or..not.structural)error stop 'zero time event ownership'
 energy_error=sum(real(phase%ledger%u1,real128))-sum(real(phase%ledger%u0,real128))+ &
  sum(real(release%ledger%u1,real128))-sum(real(release%ledger%u0,real128))
 if(abs(energy_error)>real(PE_ENERGY_LIMIT,real128))error stop 'capacity whole native energy'
 call commit_ground_pond(owner,snapshot,trial,after%native_pond_cm,old%ssnow_cm,old%slw_cm,projection,status)
 if(status/=GP_OK)error stop 'capacity atomic phase commit'
 if(projection%native_alias_error_mm/=real(real(projection%native_pond_cm,real128)*10- &
  real(projection%free_liquid_mm,real128),real64))error stop 'capacity converted view debt omitted'
 write(u)projection%free_liquid_mm,projection%total_ice_mm,projection%temperature_c,release%liquid_mm,release%enthalpy_out_j_m2
 print *, 'CAPACITY_ZERO_TIME',projection%free_liquid_mm,real(energy_error,real64)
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
  native%view_source_applied_mm=-prior%native_alias_error_mm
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
 subroutine check_alias_gauge(sign,amount)
  real(real64),intent(in)::sign
  real(real64),optional,intent(in)::amount
  type(ground_pond_owner_t)::o
  type(ground_pond_snapshot_t)::origin
  type(ground_pond_projection_t)::prior,next
  type(ground_pond_native_ports_t)::n,bad
  type(ground_pond_trial_t)::t,wrong
  type(b2_phase_pool_forcing_t)::rain,zero
  type(b2_phase_pool_result_t)::v
  real(real64)::phi,err,g,step
  logical::match
  integer::st
  call initialize_empty_ground_pond(o,p,identity_b,1,0d0,0d0,0d0,st)
  call observe_ground_pond(o,0d0,0d0,0d0,origin,prior,st)
  rain%rain=2;rain%rain_c=5
  if(present(amount))rain%rain=amount
  n%observed=.true.;n%seconds=900;n%native_liquid_input_mm=rain%rain
  call trial_ground_pond(origin,p,rain,n,t,st)
  if(st/=GP_OK)error stop 'alias controlled physical fill'
  call observe_ground_pond_trial(t,v,next,phi,match,st)
  n%native_water_admitted=.true.;n%phase_source_applied_mm=phi
  n%pond_end_cm=next%native_pond_cm+sign*5d-14
  if(present(amount))n%pond_end_cm=next%native_pond_cm+sign*nearest(0d0,1d0)
  call trial_ground_pond(origin,p,rain,n,t,st)
  if(st/=GP_OK)error stop 'alias controlled admitted fill'
  call commit_ground_pond(o,origin,t,n%pond_end_cm,0d0,0d0,next,st)
  if(st/=GP_OK)error stop 'within-PE native view custody'
  call observe_ground_pond(o,n%pond_end_cm,next%ssnow_cm,next%slw_cm,origin,prior,st)
  if(st/=GP_OK.or.sign*prior%native_alias_error_mm<=0)error stop 'signed debt not retained'
  g=-prior%native_alias_error_mm
  n=ground_pond_native_ports_t();n%observed=.true.;n%native_water_admitted=.true.;n%seconds=900
  n%pond_begin_cm=prior%native_pond_cm;n%pond_end_cm=prior%free_liquid_mm/10
  ! Controlled model of the actual cm/day -> integrated-mm arithmetic only.
  n%view_source_applied_mm=(g/(10*(n%seconds/86400d0)))*10*(n%seconds/86400d0)
  call trial_ground_pond(origin,p,zero,n,t,st)
  if(st/=GP_OK)error stop 'signed view-only reconciliation refused'
  call observe_ground_pond_trial(t,v,next,phi,match,st,view_source_error_mm=err)
  if(st/=GP_OK.or..not.match.or.phi/=0.or.any(v%caloric%source_in/=0).or. &
   any(v%caloric%source_out/=0).or.any(v%caloric%heat/=0))error stop 'view gauge became physical material/heat'
  bad=n;bad%view_source_applied_mm=0
  call trial_ground_pond(origin,p,zero,bad,wrong,st)
  if(st==GP_OK)error stop 'missing alias debt accepted'
  step=max(abs(nearest(g,1d0)-g),abs(g-nearest(g,-1d0)))
  bad=n;bad%view_source_applied_mm=g+32*step
  call trial_ground_pond(origin,p,zero,bad,wrong,st)
  if(st==GP_OK)error stop 'arbitrary gauge beyond roundtrip accepted'
  bad=n;bad%view_source_applied_mm=ieee_value(0d0,ieee_quiet_nan)
  call trial_ground_pond(origin,p,zero,bad,wrong,st)
  if(st==GP_OK)error stop 'NaN view source accepted'
  write(u)prior%native_alias_error_mm,n%view_source_applied_mm,err,v%caloric%heat,v%caloric%source_in,v%caloric%source_out
  print *, 'SIGNED_NUMERICAL_VIEW_ONLY=PASS',prior%native_alias_error_mm,err
 end subroutine
end program
