program warm_unponded_contract
 use iso_fortran_env,only:real64,real128
 use mod_operational_b2_ground_callback
 use mod_operational_b2_ground_pond
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_restricted_surface_evaporation
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::incoming,actual
 type(b2_phase_canopy_result_t)::canopy
 type(b2_phase_canopy_probe_t)::canopy_probe
 type(operational_ground_context_t)::ctx,actual_ctx
 type(operational_ground_receipt_t)::r,again,bad,zero
 type(operational_ground_probe_t)::probe
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::snapshot
 type(ground_pond_projection_t)::projection
 type(ground_pond_trial_t)::origin_trial
 type(ground_pond_native_ports_t)::ports
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 real(real64),parameter::throughfall(6)=[0d0,5.7409667396412553d-10,1d-16,1d-310,.005d0,.02d0]
 real(real64)::mass_error,energy_error,source,es0
 real(real64),parameter::actual_tiny=3.4694469519536142d-18
 real(real64)::temperatures(3),cold_es,cold_q
 logical::ok
 integer::i,j,status,u
 p%phase%available=.true.;p%phase%owner='CONTROLLED_NATIVE_WARM_INTERFACE_NOT_FIELD_ADMISSION'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0;bp%cofred=.54d0
 call initialize_empty_ground_pond(owner,p,repeat('w',64),1,0d0,0d0,0d0,status)
 if(status/=GP_OK)error stop 'native origin'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,base,projection,status)
 if(status/=GP_OK)error stop 'native frozen snapshot'
 open(newunit=u,file='words.dat',access='stream',form='unformatted',status='new')
 do i=1,size(throughfall)
  incoming=b2_phase_pool_forcing_t();canopy=b2_phase_canopy_result_t()
  canopy%produced=.true.;canopy%liquid_throughfall=throughfall(i);canopy%phase%candidate%water%temperature=1d0
  call prepare_operational_ground_context(p,base,incoming,0d0,900d0,1d0,4d0,bp,bs,ctx,status, &
   pond_cm=0d0,combined_pond=.true.,origin=snapshot)
  if(status/=0)error stop 'predictor context'
  call select_operational_ground_mode(ctx,1)
  call trial_operational_ground_callback(ctx,3d0,canopy,.01d0,5d0,r)
  if(.not.r%available.or..not.r%phase%ledger%admissible)error stop 'warm native predictor'
  if(.not.r%canonical_vapor_heat)error stop 'canonical heat flag'
  if(i==1)then
   zero=r;es0=r%soil_vapor_mm
   if(es0<=0.or.r%surface_liquid_vapor_mm/=0)error stop 'exact zero soil path'
  endif
  if(i<=4.and.abs(r%soil_vapor_mm-es0)>1d-8)error stop 'tiny film suppressed soil path'
  if(r%pool_vapor_mm/=0.or.r%soil_vapor_mm<0.or.r%surface_liquid_vapor_mm<0)error stop 'warm vapor origins'
  if(r%vapor_mm>.01d0)error stop 'invented atmospheric demand'
  if(throughfall(i)>0.and.r%forcing%material_liquid_in/=throughfall(i))error stop 'tiny material erased'
  if(i==4.and.r%surface_liquid_vapor_mm/=throughfall(i))error stop 'subnormal allocated Ep erased'
  if(i==6.and.r%soil_vapor_mm/=0)error stop 'surface funded demand recapped as soil'
  actual=incoming;actual%infiltration=r%forcing%infiltration;actual%exfiltration=r%forcing%exfiltration
  call prepare_operational_ground_context(p,base,actual,0d0,900d0,1d0,4d0,bp,bs,actual_ctx,status, &
   pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.true.)
  if(status/=0)error stop 'actual context'
  call select_operational_ground_mode(actual_ctx,1)
  call trial_operational_ground_callback(actual_ctx,3d0,canopy,.01d0,5d0,again)
  if(.not.again%available)error stop 'actual replacement refused'
  call compare_operational_ground_receipts(r,again,mass_error,energy_error,ok)
  if(.not.ok.or.mass_error/=0.or.energy_error/=0)error stop 'actual numerical port replacement changed receipt'
  canopy_probe=b2_phase_canopy_probe_t();canopy_probe%numerical_available=.true.
  canopy_probe%liquid_throughfall=canopy%liquid_throughfall
  canopy_probe%phase%candidate%water%temperature=1
  call probe_operational_ground_callback(actual_ctx,3d0,canopy_probe,.01d0,5d0,probe)
  if(.not.probe%numerical_available.or..not.probe%canonical_vapor_heat)error stop 'native probe'
  if(probe%heat_j_m2/=again%heat_j_m2.or.probe%surface_liquid_vapor_mm/=again%surface_liquid_vapor_mm.or. &
   probe%soil_vapor_mm/=again%soil_vapor_mm.or.probe%vapor_mm/=again%vapor_mm)error stop 'probe FULL channels'
  write(u)throughfall(i),r%soil_vapor_mm,r%surface_liquid_vapor_mm,r%pool_vapor_mm,r%vapor_mm, &
   r%forcing%material_liquid_in,r%forcing%infiltration,r%forcing%exfiltration,r%heat_j_m2
  if(i==1)then
   actual%exfiltration=0
   call prepare_operational_ground_context(p,base,actual,0d0,900d0,1d0,4d0,bp,bs,actual_ctx,status, &
    pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.true.)
   call select_operational_ground_mode(actual_ctx,1)
   call trial_operational_ground_callback(actual_ctx,3d0,canopy,.01d0,5d0,bad)
   if(bad%available)error stop 'actual source manufactured from Es'
  endif
 enddo
 ! The soil envelope limits Es only; it cannot erase a surface-funded Ep.
 incoming=b2_phase_pool_forcing_t();canopy=b2_phase_canopy_result_t();canopy%produced=.true.
 canopy%liquid_throughfall=.005d0;canopy%phase%candidate%water%temperature=1
 call prepare_operational_ground_context(p,base,incoming,0d0,900d0,.0001d0,4d0,bp,bs,ctx,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot)
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,3d0,canopy,.01d0,5d0,r)
 if(.not.r%available.or.r%soil_vapor_mm/=.0001d0.or.r%surface_liquid_vapor_mm/=.005d0) &
  error stop 'soil envelope incorrectly capped surface liquid'
 ! A cold native phase keeps liquid-surface versus ice channels distinct.
 incoming=b2_phase_pool_forcing_t();incoming%snow=.01d0;incoming%snow_c=-2
 canopy=b2_phase_canopy_result_t();canopy%produced=.true.
 call prepare_operational_ground_context(p,base,incoming,0d0,900d0,1d0,4d0,bp,bs,ctx,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot)
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,-2d0,canopy,-.001d0,-3d0,r)
 if(.not.r%available.or.r%soil_vapor_mm/=0.or.r%surface_liquid_vapor_mm/=0.or.r%pool_vapor_mm/=-.001d0) &
  error stop 'signed native ice deposition'
 if(r%canonical_vapor_heat)error stop 'legacy cold heat changed'
 call trial_operational_ground_callback(ctx,0d0,canopy,-.001d0,-3d0,r)
 if(.not.r%available)error stop 'zeroC native deposition unavailable'
 if(r%pool_vapor_mm/=r%phase%caloric%transfer(3,2,1)-r%phase%caloric%transfer(2,3,1).or. &
  r%surface_liquid_vapor_mm/=r%phase%caloric%transfer(1,2,1)-r%phase%caloric%transfer(2,1,1)) &
  error stop 'zeroC native deposition inferred from target chi'
 ! Native cold liquid-to-vapor is a surface EPD port, not soil REVA.
 incoming=b2_phase_pool_forcing_t();incoming%rain=.01d0;incoming%rain_c=3
 call prepare_operational_ground_context(p,base,incoming,0d0,900d0,.0001d0,4d0,bp,bs,ctx,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot)
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,-2d0,canopy,.005d0,-3d0,r)
 if(.not.r%available.or.r%soil_vapor_mm/=0.or.r%surface_liquid_vapor_mm/=.005d0) &
  error stop 'cold surface liquid incorrectly soil capped'
 ! Authentic observed Bratmaize stock amount, constructed through the public
 ! native owner. This is a COMPONENT, not the complete historical field request.
 incoming=b2_phase_pool_forcing_t();incoming%rain=actual_tiny;incoming%rain_c=.78690720936863978d0
 ports=ground_pond_native_ports_t();ports%observed=.true.;ports%native_water_admitted=.true.
 ports%seconds=900;ports%native_liquid_input_mm=actual_tiny
 call trial_ground_pond(snapshot,p,incoming,ports,origin_trial,status)
 if(status/=GP_OK)error stop 'native tiny-stock creation'
 call commit_ground_pond(owner,snapshot,origin_trial,0d0,0d0,0d0,projection,status)
 if(status/=GP_OK)error stop 'native tiny-stock commit'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,base,projection,status)
 if(status/=GP_OK.or.base%water%liquid/=actual_tiny.or.base%water%ice/=0)error stop 'authentic tiny amount changed'
 bs%spev=.25062796410966942d0;bs%saev=bs%spev
 incoming=b2_phase_pool_forcing_t();canopy=b2_phase_canopy_result_t();canopy%produced=.true.
 temperatures=[-1d-7,0d0,1d-7]
 do i=1,3
  call prepare_operational_ground_context(p,base,incoming,0d0,3168.0045769549906d0,1d0, &
   -.75435715943483306d0,bp,bs,ctx,status,pond_cm=0d0,combined_pond=.true.,origin=snapshot)
  call select_operational_ground_mode(ctx,1)
  call trial_operational_ground_callback(ctx,temperatures(i),canopy,.01d0,.45328296769061255d0,r)
  if(.not.r%available.or..not.r%phase%ledger%admissible.or..not.r%canonical_vapor_heat) &
   error stop 'cold zero-end interface failed'
  if(r%surface_liquid_vapor_mm/=actual_tiny.or.r%soil_vapor_mm<=0.or. &
   any(r%phase%caloric%m1/=0))error stop 'cold endpoint clipped or soil path suppressed'
  if(i==1)then
   cold_es=r%soil_vapor_mm;cold_q=r%heat_j_m2
  else
   if(r%soil_vapor_mm/=cold_es)error stop 'soil flux jumps at zero Celsius'
   if(abs(r%heat_j_m2-cold_q)>.001d0)error stop 'native heat jumps at zero Celsius'
  endif
  write(u)temperatures(i),r%surface_liquid_vapor_mm,r%soil_vapor_mm,r%heat_j_m2,r%phase%caloric%m1
  ! Actual uptake is independently solved: do not normalize it to Es.
  do j=-1,1
   actual=incoming;actual%infiltration=r%forcing%infiltration
   actual%exfiltration=r%forcing%exfiltration
   if(j/=0)actual%exfiltration=nearest(actual%exfiltration,real(j,real64))
   call prepare_operational_ground_context(p,base,actual,0d0,3168.0045769549906d0,1d0, &
    -.75435715943483306d0,bp,bs,actual_ctx,status,pond_cm=0d0,combined_pond=.true.,origin=snapshot, &
    actual_water_ports=.true.)
   call select_operational_ground_mode(actual_ctx,1)
   call trial_operational_ground_callback(actual_ctx,temperatures(i),canopy,.01d0,.45328296769061255d0,again)
   print *, 'ACTUAL_ULP',temperatures(i),j,actual%exfiltration-r%forcing%exfiltration,again%available, &
    again%status,again%phase%candidate%water%liquid,again%phase%candidate%water%ice
   if(j==0.and..not.again%available)error stop 'exact actual cold throughflow'
  enddo
 enddo
 ! A remaining finite surface reservoir must freeze with its native owner.
 incoming%rain=.02d0;incoming%rain_c=3
 call prepare_operational_ground_context(p,base,incoming,0d0,900d0,1d0,4d0,bp,bs,ctx,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot)
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,-1d-7,canopy,.01d0,1d0,r)
 if(.not.r%available.or.r%canonical_vapor_heat.or.r%soil_vapor_mm/=0.or.r%phase%candidate%water%ice<=0) &
  error stop 'finite reservoir freezing bypassed'
 close(u)
 print *, 'PASS six warm native film budgets, actual/probe FULL, genuine missing-source refusal, signed cold deposition'
end program
