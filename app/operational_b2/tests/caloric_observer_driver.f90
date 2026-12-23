program caloric_observer_contract
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_phase_energy13
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_wet_callback
 use mod_b2_air_condensate_export,only:observe_b2_condensate_enthalpy,decode_b2_condensate_coordinate
 use mod_b2_phase_trial_bounds
 use mod_b2_phase_coordinate
 use mod_pure_water_phase31
#ifdef PROBE_PHASE
 use mod_b2_air_condensate_export,only:b2_condensate_coordinate_probe_t,probe_b2_condensate_coordinate, &
  B2_COORDINATE_NUMERICAL_CANDIDATE
#endif
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::caught
 type(operational_wet_context_t)::context
 type(operational_wet_receipt_t)::out
 type(phase_energy13_request_t)::r,bad
 type(phase_energy13_result_t)::ledger
#ifdef PREPARED
 type(phase_energy13_material_observer_t)::observer,unprepared
#endif
#ifdef PROBE_PHASE
 type(b2_phase_pool_probe_t)::pool_probe
 type(b2_phase_canopy_probe_t)::canopy_probe
 type(b2_phase_canopy_result_t)::full_canopy
 type(operational_wet_probe_t)::wet_probe
 type(b2_condensate_coordinate_probe_t)::coordinate_probe
 type(b2_phase_pool_result_t)::full_pool
 type(pure_water31_probe_t)::water_probe
 type(pure_water31_result_t)::full_water
 type(pure_water31_state_t)::large_water
 type(b2_phase_pool_parameters_t)::pool_p
 type(b2_phase_pool_forcing_t)::pool_f
 integer::uf,up
#endif
#ifdef MATERIAL_CONTEXT
 type(b2_pool_material_context_t)::material,missing_material
 type(b2_phase_pool_parameters_t)::changed_p
 type(b2_phase_pool_result_t)::negative_pool
 type(b2_phase_coordinate_t)::phase_point
 real(real64)::lower,upper,heat
 logical::available
#endif
 real(real64)::coordinate,demand,t0,t1,temperatures(5),tc,chi,hc,hv
 real(real128)::h,original
 integer::i,j,status,reference_status,u
 p%phase%available=.true.;p%phase%owner='PREPARED_NATIVE_MATERIAL_OBSERVER_CONTROL'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.07d0;p%pond_capacity=0;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.3d0;p%ice_k=2.2d0;p%water_k=.6d0
 call initialize_b2_pool_caloric(r,p)
#ifdef MATERIAL_CONTEXT
 call prepare_b2_pool_material_context(p,material,status)
 if(status/=0.or..not.valid_b2_pool_material_context(p,material))error stop 'material context factory'
 call materialize_b2_phase_coordinate_prepared(p,base,caught,phase_point,heat,available,missing_material)
 if(available)error stop 'missing context on exact empty boundary'
 do i=1,5
  changed_p=p
  if(i==1)changed_p%phase%ice_cp=2101
  if(i==2)changed_p%phase%tmin=-49
  if(i==3)changed_p%phase%tmax=57
  if(i==4)changed_p%phase%owner='DIFFERENT_NATIVE_MATERIAL_OWNER'
  if(i==5)changed_p%phase%available=.false.
  if(valid_b2_pool_material_context(changed_p,material))error stop 'stale material key accepted'
  call bound_b2_phase_trial_heat_prepared(changed_p,base,caught,lower,upper,available,material_context=material)
  if(available)error stop 'stale bound context'
  call trial_b2_surface_phase_pool_prepared(changed_p,base,caught,negative_pool,material)
  if(negative_pool%produced)error stop 'stale pool context'
  call materialize_b2_phase_coordinate_prepared(changed_p,base,caught,phase_point,heat,available,material)
  if(available)error stop 'stale exact-empty context bypass'
 enddo
 caught%vapor_export=1
 call trial_b2_surface_phase_pool_prepared(p,base,caught,negative_pool,material)
 if(negative_pool%produced.or.negative_pool%status/=B2_POOL_SUPPLY)error stop 'native variable supply gate bypass'
 caught=b2_phase_pool_forcing_t()
 if(.not.valid_b2_pool_material_context(p,material))error stop 'failed queries mutated context'
#endif
 temperatures=[-50d0,-0d0,0d0,17d0,58d0]
 open(newunit=u,file='physical.dat',access='stream',form='unformatted',status='replace')
#ifdef PROBE_PHASE
 open(newunit=uf,file='full_candidate.dat',access='stream',form='unformatted',status='replace')
 open(newunit=up,file='probe_candidate.dat',access='stream',form='unformatted',status='replace')
 large_water=pure_water31_state_t(1d14,0d0,17d0)
 call trial_pure_water31(p%phase,large_water,1d0,.true.,full_water)
 call probe_pure_water31(p%phase,large_water,1d0,.true.,water_probe)
 if(full_water%candidate_available.or..not.water_probe%numerical_available)error stop 'probe/full variable E13 distinction'
 if(water_probe%status/=PW31_NUMERICAL_CANDIDATE)error stop 'numerical status is not distinct'
#endif
#ifdef PREPARED
 call prepare_phase_energy13_material_observer(r,observer,status)
 if(status/=PE_OK)error stop 'valid native factory'
 call observe_prepared_specific_enthalpy_phase_energy13(unprepared,1,0d0,.true.,h,status)
 if(status==PE_OK)error stop 'unprepared handle'
 bad=r;bad%properties_available=.false.
 call prepare_phase_energy13_material_observer(bad,unprepared,status)
 if(status==PE_OK)error stop 'invalid material factory'
 bad=r;bad%m1(1,1)=.1d0
 call evaluate_phase_energy13(bad,ledger)
 if(ledger%admissible)error stop 'variable ledger native gate disappeared'
 call prepare_phase_energy13_material_observer(bad,unprepared,status)
 if(status==PE_OK)error stop 'invalid variable ledger factory'
#endif
 do i=1,3
  do j=1,5
   call observe_specific_enthalpy_phase_energy13(r,i,temperatures(j),.true.,original,reference_status)
   if(reference_status/=PE_OK)error stop 'native material observation'
#ifdef PREPARED
   call observe_prepared_specific_enthalpy_phase_energy13(observer,i,temperatures(j),.true.,h,status)
   if(status/=reference_status.or.h/=original)error stop 'prepared enthalpy changed'
   write(u)h
#else
   write(u)original
#endif
  enddo
 enddo
#ifdef PREPARED
 call observe_prepared_specific_enthalpy_phase_energy13(observer,0,0d0,.true.,h,status)
 if(status==PE_OK)error stop 'bad index'
 call observe_prepared_specific_enthalpy_phase_energy13(observer,1,58.1d0,.true.,h,status)
 if(status==PE_OK)error stop 'bad domain'
 call observe_prepared_specific_enthalpy_phase_energy13(observer,1,ieee_value(0d0,ieee_quiet_nan),.true.,h,status)
 if(status==PE_OK)error stop 'nonfinite temperature'
 call observe_prepared_specific_enthalpy_phase_energy13(observer,1,0d0,.false.,h,status)
 if(status==PE_OK)error stop 'unknown temperature'
#endif
 ! All native material branches, endpoints and tiny represented mixed fraction.
 do i=1,7
  tc=0;chi=0
  if(i==1)then
   tc=-50;chi=1
  elseif(i==2)then
   tc=-2;chi=1
  elseif(i==3)then
   chi=.5d0
  elseif(i==4)then
   chi=1d-310
  elseif(i==5)then
   chi=1
  elseif(i==6)then
   tc=17
  else
   tc=58
  endif
  call observe_b2_condensate_enthalpy(p,tc,chi,hc,hv,status)
  if(status/=0)error stop 'native condensate observation'
  if(i==4.and.hc>=0)error stop 'tiny mixed fraction erased'
  write(u)tc,chi,hc,hv,status
 enddo
 do i=1,6
  tc=0;chi=0
  if(i==1)tc=58.1d0
  if(i==2)tc=ieee_value(0d0,ieee_quiet_nan)
  if(i==3)chi=ieee_value(0d0,ieee_quiet_nan)
  if(i==4)chi=1.1d0
  if(i==5)tc=-1
  if(i==6)then
   tc=1;chi=1
  endif
  call observe_b2_condensate_enthalpy(p,tc,chi,hc,hv,status)
  if(status==0)error stop 'invalid condensate observation'
  write(u)hc,hv,status
 enddo
 do i=1,2
  coordinate=merge(-1d-310,1d-310,i==1)
  call decode_b2_condensate_coordinate(p,coordinate,tc,chi,hc,status)
  if(status/=0)error stop 'native subnormal coordinate'
  write(u)tc,chi,hc,status
#ifdef PROBE_PHASE
  call probe_b2_condensate_coordinate(p,material,coordinate,coordinate_probe)
  if(.not.coordinate_probe%numerical_available.or.coordinate_probe%status/=B2_COORDINATE_NUMERICAL_CANDIDATE) &
   error stop 'native coordinate numerical candidate'
  write(uf)tc,chi,hc
  write(up)coordinate_probe%temperature_c,coordinate_probe%ice_fraction,coordinate_probe%specific_j_kg
#endif
 enddo
 do i=1,8
  base=b2_phase_pool_state_t();caught=b2_phase_pool_forcing_t();demand=.01d0
  if(i==1)then
   base%water%liquid=.1d0;base%water%temperature=17
  elseif(i==2)then
   base%water%ice=.2d0;base%water%temperature=-4;base%snow_ice=.15d0
  elseif(i==3)then
   base%water%liquid=.1d0;base%water%ice=.1d0
  elseif(i==4)then
   base%water%liquid=1d-310;base%water%temperature=17;demand=1d-312
  elseif(i==5)then
   base%water%ice=1d-310;base%water%temperature=-2;demand=1d-312
  elseif(i==6)then
   base%water%liquid=.9d0;base%water%temperature=17;caught%rain=3;caught%rain_c=15
  elseif(i==7)then
   base%water%temperature=17
  else
   base%water%ice=nearest(0d0,1d0);base%water%temperature=-2;demand=1d-312
  endif
  call prepare_operational_wet_context(p,base,1d0,caught,context,status)
  if(status/=0)error stop 'wet context'
  call select_operational_wet_mode(context,merge(2,1,i==3))
  call seed_operational_wet_coordinate(context,coordinate,status)
  if(status/=0)error stop 'native wet coordinate'
  call trial_operational_wet_callback(context,coordinate,demand,0d0,0d0,0d0,0d0,5d0,out)
  if(.not.out%available)error stop 'native wet trial'
#ifdef PROBE_PHASE
  call probe_operational_wet_callback(context,coordinate,demand,0d0,0d0,0d0,0d0,5d0,wet_probe)
  if(.not.wet_probe%numerical_available.or.wet_probe%status/=OPERATIONAL_WET_NUMERICAL_CANDIDATE) &
   error stop 'operational wet numerical candidate'
  write(uf)out%target_c,out%target_ice_fraction,out%condensed_specific_j_kg,out%heat_j_m2,out%empty_gauge
  write(up)wet_probe%target_c,wet_probe%target_ice_fraction,wet_probe%condensed_specific_j_kg,wet_probe%heat_j_m2,wet_probe%empty_gauge
  write(uf)out%canopy%allocation,out%canopy%phase%candidate,out%canopy%liquid_throughfall, &
   out%canopy%ice_throughfall,out%canopy%snow_ice_throughfall
  write(up)wet_probe%canopy%allocation,wet_probe%canopy%phase%candidate,wet_probe%canopy%liquid_throughfall, &
   wet_probe%canopy%ice_throughfall,wet_probe%canopy%snow_ice_throughfall
  pool_p=p;pool_p%retention=0;pool_p%pond_capacity=huge(1d0)/100
  pool_f=caught;pool_f%vapor_donor_c=5
  pool_f%vapor_export=out%canopy%allocation%wet_vapor_mm;pool_f%heat_j_m2=out%heat_j_m2
  call trial_b2_surface_phase_pool_prepared(pool_p,base,pool_f,full_pool,material)
  call probe_b2_surface_phase_pool(pool_p,base,pool_f,material,pool_probe)
  if(.not.full_pool%produced.or..not.pool_probe%numerical_available)error stop 'probe/native candidate'
  if(pool_probe%status/=B2_POOL_NUMERICAL_CANDIDATE)error stop 'pool numerical status is not distinct'
  write(uf)full_pool%candidate,full_pool%empty_endpoint,full_pool%runoff,full_pool%infiltration, &
   full_pool%pond_liquid,full_pool%swe,full_pool%resistance_m2_k_w, &
   full_pool%liquid_specific_j_kg,full_pool%vapor_specific_j_kg,full_pool%ice_vapor_export
  write(up)pool_probe%candidate,pool_probe%empty_endpoint,pool_probe%runoff,pool_probe%infiltration, &
   pool_probe%pond_liquid,pool_probe%swe,pool_probe%resistance_m2_k_w, &
   pool_probe%liquid_specific_j_kg,pool_probe%vapor_specific_j_kg,pool_probe%ice_vapor_export
  call trial_b2_phase_canopy_prepared(p,base,1d0,caught%rain,caught%snow,caught%rain_c,caught%snow_c, &
   5d0,demand,out%heat_j_m2,full_canopy,0d0,0d0,0d0,0d0,material)
  call probe_b2_phase_canopy(p,base,1d0,caught%rain,caught%snow,caught%rain_c,caught%snow_c, &
   5d0,demand,out%heat_j_m2,material,canopy_probe,0d0,0d0,0d0,0d0)
  if(.not.full_canopy%produced.or..not.canopy_probe%numerical_available)error stop 'native canopy numerical candidate'
  if(canopy_probe%status/=B2_CANOPY_NUMERICAL_CANDIDATE)error stop 'canopy numerical status not distinct'
  write(uf)full_canopy%allocation,full_canopy%phase%candidate,full_canopy%liquid_throughfall, &
   full_canopy%ice_throughfall,full_canopy%snow_ice_throughfall
  write(up)canopy_probe%allocation,canopy_probe%phase%candidate,canopy_probe%liquid_throughfall, &
   canopy_probe%ice_throughfall,canopy_probe%snow_ice_throughfall
#endif
  if(((i>=4.and.i<=5).or.i==8).and.sum(out%canopy%phase%caloric%m0(:,1))<=0)error stop 'tiny positive stock erased'
  write(u)out%status,out%coordinate_mode,out%empty_gauge,out%target_c,out%target_ice_fraction
  write(u)out%condensed_specific_j_kg,out%heat_j_m2,out%canopy%produced,out%canopy%status,out%canopy%allocation
  write(u)out%canopy%liquid_throughfall,out%canopy%ice_throughfall,out%canopy%snow_ice_throughfall
  call dump(u,out%canopy%phase)
 enddo
 close(u)
#ifdef PROBE_PHASE
 close(uf);close(up)
 pool_f%vapor_export=1d0
 base=b2_phase_pool_state_t()
 call probe_b2_surface_phase_pool(pool_p,base,pool_f,material,pool_probe)
 if(pool_probe%numerical_available.or.pool_probe%status/=B2_POOL_SUPPLY)error stop 'native probe supply guard'
 pool_f=b2_phase_pool_forcing_t();pool_f%vapor_donor_c=5
 base%water%ice=1d-310;base%water%temperature=-2
 call cpu_time(t0)
 do i=1,20000
  call probe_b2_surface_phase_pool(pool_p,base,pool_f,material,pool_probe)
  if(.not.pool_probe%numerical_available)error stop 'benchmark numerical probe'
 enddo
 call cpu_time(t1)
 print *,'NUMERICAL_POOL_PROBE_20000_CPU_SECONDS',t1-t0
 call cpu_time(t0)
 do i=1,20000
  call trial_b2_surface_phase_pool_prepared(pool_p,base,pool_f,full_pool,material)
  if(.not.full_pool%produced)error stop 'benchmark full native'
 enddo
 call cpu_time(t1)
 print *,'FULL_NATIVE_POOL_20000_CPU_SECONDS',t1-t0
#endif
 base=b2_phase_pool_state_t();base%water%ice=1d-310;base%water%temperature=-2
 caught=b2_phase_pool_forcing_t();demand=1d-312
 call prepare_operational_wet_context(p,base,1d0,caught,context,status)
 call select_operational_wet_mode(context,1)
 call seed_operational_wet_coordinate(context,coordinate,status)
 call cpu_time(t0)
 do i=1,2000
  call trial_operational_wet_callback(context,coordinate,demand,0d0,0d0,0d0,0d0,5d0,out)
  if(.not.out%available)error stop 'benchmark native phase'
 enddo
 call cpu_time(t1)
 print *,'EIGHT_FULL_NATIVE_WET_RECEIPTS_WITH_SUBNORMAL; CALLBACK_2000_CPU_SECONDS',t1-t0
contains
 subroutine dump(u,o)
  integer,intent(in)::u
  type(b2_phase_pool_result_t),intent(in)::o
  write(u)o%status,o%native_status,o%produced,o%empty_endpoint,o%candidate
  write(u)o%runoff,o%infiltration,o%pond_liquid,o%swe,o%resistance_m2_k_w
  write(u)o%liquid_specific_j_kg,o%vapor_specific_j_kg,o%ice_vapor_export
  write(u)o%caloric%phase,o%caloric%cp,o%caloric%href,o%caloric%tref,o%caloric%tmin,o%caloric%tmax
  write(u)o%caloric%properties_available,o%caloric%conduction_role,o%caloric%solid_role
  write(u)o%caloric%phase_owner,o%caloric%conduction_owner
  write(u)o%caloric%t0,o%caloric%t1,o%caloric%solid,o%caloric%m0,o%caloric%m1
  write(u)o%caloric%face,o%caloric%source_in,o%caloric%source_out,o%caloric%source_t
  write(u)o%caloric%boundary_t,o%caloric%transfer,o%caloric%conduction,o%caloric%heat
  write(u)o%caloric%inventory_known,o%caloric%source_t_known,o%caloric%boundary_t_known
  write(u)o%caloric%solid_known,o%caloric%conduction_known,o%caloric%heat_known,o%caloric%transfer_known
  write(u)o%ledger%status,o%ledger%evaluated,o%ledger%admissible
  write(u)o%ledger%phase_equilibrium_qualified,o%ledger%whole_swap_energy_qualified
  write(u)o%ledger%mass_residual,o%ledger%phase_column,o%ledger%energy_residual
  write(u)o%ledger%u0,o%ledger%u1,o%ledger%phase_energy_face,o%ledger%net_energy
  write(u)o%ledger%water_column,o%ledger%dry_gas_column,o%ledger%energy_column
 end subroutine
end program
