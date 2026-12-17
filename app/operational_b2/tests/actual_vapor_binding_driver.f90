program actual_vapor_binding_contract
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_ground_callback
 use mod_operational_b2_ground_pond
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_restricted_surface_evaporation
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_canopy_result_t)::canopy
 type(b2_phase_canopy_probe_t)::canopy_probe
 type(operational_ground_context_t)::ctx,old
 type(operational_ground_receipt_t)::r,plain
 type(operational_ground_probe_t)::probe
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::snapshot
 type(ground_pond_projection_t)::projection
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 real(real64),parameter::demand=8.6106887608582315d-5,actual=8.6106887608581583d-5
 real(real64)::pair(2),changed(2),nan,me,ee
 integer::status,j,u
 logical::ok
 p%phase%available=.true.;p%phase%owner='ACTUAL_CAT9C_NATIVE_COMPONENT_ONLY'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0;bp%cofred=.54d0
 bs%spev=5.9504727872100753d-2;bs%saev=bs%spev
 call initialize_empty_ground_pond(owner,p,repeat('c',64),1,0d0,0d0,0d0,status)
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,base,projection,status)
 if(status/=0)error stop 'native frozen origin'
 canopy%produced=.true.;incoming%exfiltration=actual
 pair=[actual,0d0]
 call setup(.false.,pair)
 call trial_operational_ground_callback(ctx,4.7041382367950577d0,canopy,demand,-3.9d0,plain)
 if(plain%available)error stop 'old exact Cat counterexample absent'
 call setup(.true.,pair)
 if(.not.valid_operational_ground_context(ctx,1785.8276367187436d0,0d0,0d0,0d0, &
  41063.364736545947d0,5.0429554576581621d0,bp,bs,0d0,.true.,0d0,snapshot,.true.,pair)) &
  error stop 'current exact pair refused'
 changed=pair;changed(2)=-0d0
 if(valid_operational_ground_context(ctx,1785.8276367187436d0,0d0,0d0,0d0, &
  41063.364736545947d0,5.0429554576581621d0,bp,bs,0d0,.true.,0d0,snapshot,.true.,changed)) &
  error stop 'signed-zero stale pair accepted'
 call trial_operational_ground_callback(ctx,4.7041382367950577d0,canopy,demand,-3.9d0,r)
 if(.not.r%available.or..not.r%actual_vapor_bound.or..not.r%phase%ledger%admissible)error stop 'Cat actual binding'
 if(r%soil_vapor_mm/=actual.or.r%surface_liquid_vapor_mm/=0.or.r%forcing%exfiltration/=actual) &
  error stop 'actual port/source authority'
 if(r%requested_soil_vapor_mm/=demand.or.r%potential_vapor_mm/=demand)error stop 'desired diagnostic lost'
 if(any(r%phase%caloric%m1/=0))error stop 'invented endpoint stock'
 canopy_probe%numerical_available=.true.
 call probe_operational_ground_callback(ctx,4.7041382367950577d0,canopy_probe,demand,-3.9d0,probe)
 if(.not.probe%numerical_available.or..not.probe%actual_vapor_bound)error stop 'actual probe unavailable'
 if(probe%heat_j_m2/=r%heat_j_m2.or.probe%soil_vapor_mm/=r%soil_vapor_mm.or. &
  probe%surface_liquid_vapor_mm/=r%surface_liquid_vapor_mm)error stop 'FULL probe gross heat mismatch'
 open(newunit=u,file='actual_words.dat',access='stream',form='unformatted',status='new')
 write(u)r%requested_soil_vapor_mm,r%soil_vapor_mm,r%surface_liquid_vapor_mm,r%heat_j_m2,r%phase%caloric%m1, &
  r%phase%caloric%source_in,r%phase%caloric%source_out,r%phase%caloric%heat,r%phase%caloric%t1
 close(u)
 ! Actual zero may never cap a substantial desired demand into a false result.
 do j=1,4
  pair=[actual,0d0]
  select case(j)
  case(1);pair(1)=0
  case(2);pair(1)=demand+1d-6
  case(3);pair(2)=1d-6
  case(4);pair=[actual+1d-6,-1d-6] ! aggregate cancels, individual gates must reject
  end select
  call setup(.true.,pair)
  call trial_operational_ground_callback(ctx,4.7041382367950577d0,canopy,demand,-3.9d0,r)
  if(r%available.or.r%actual_vapor_bound)error stop 'large port mismatch bound or accepted'
 enddo
 nan=ieee_value(0d0,ieee_quiet_nan);pair=[nan,0d0];call setup(.true.,pair,.true.)
 pair=[-1d-6,0d0];call setup(.true.,pair,.true.)
 print *,'ACTUAL_CAT_FULL_PROBE_AND_INDEPENDENT_PORT_NEGATIVES_PASS'
contains
 subroutine setup(observed,values,expect_bad)
  logical,intent(in)::observed
  real(real64),intent(in)::values(2)
  logical,optional,intent(in)::expect_bad
  if(observed)then
   call prepare_operational_ground_context(p,base,incoming,0d0,1785.8276367187436d0, &
    41063.364736545947d0,5.0429554576581621d0,bp,bs,ctx,status,pond_cm=0d0,combined_pond=.true., &
    origin=snapshot,actual_water_ports=.true.,observed_vapor_mm=values)
  else
   call prepare_operational_ground_context(p,base,incoming,0d0,1785.8276367187436d0, &
    41063.364736545947d0,5.0429554576581621d0,bp,bs,ctx,status,pond_cm=0d0,combined_pond=.true., &
    origin=snapshot,actual_water_ports=.true.)
  endif
  if(present(expect_bad))then
   if(expect_bad.and.status==0)error stop 'invalid observed pair admitted'
   return
  endif
  if(status/=0)error stop 'native context setup'
  call select_operational_ground_mode(ctx,1)
 end subroutine
end program
