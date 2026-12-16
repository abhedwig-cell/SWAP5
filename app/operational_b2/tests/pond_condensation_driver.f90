program pond_condensation_supply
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
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_canopy_result_t)::canopy
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::origin
 type(ground_pond_projection_t)::projection
 type(operational_ground_context_t)::context
 type(operational_ground_receipt_t)::r
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 real(real64)::potential(6),withdrawal(6),skin(6),seconds(6),values(5)
 integer::i,status,u
 p%phase%available=.true.;p%phase%owner='CONTROLLED_PROVIDER_ACTUAL_PORT_MAGNITUDES_NOT_FIELD_GO'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0;bp%cofred=.54d0
 call initialize_empty_ground_pond(owner,p,repeat('a',64),1,0d0,0d0,0d0,status)
 call observe_ground_pond(owner,0d0,0d0,0d0,origin,projection,status)
 if(status/=GP_OK)error stop 'native authorized empty origin'
 potential=[-6.7951633756134283d-5,-3.9162094427317692d-5,.01d0,-1d-310,-1d-4,-5.7045930697172630d-5]
 withdrawal=[6.7951633756134269d-5,3.9162094427317699d-5,.02d0,.5d-310,2d-4,5.7045930697404886d-5]
 skin=[2.0770784491146612d0,4.3523939309947819d0,5d0,17d0,2d0,2.0286154842488440d0]
 seconds=[1014.9236352648586d0,863.99084609001557d0,900d0,900d0,900d0,555.22909420542419d0]
 open(newunit=u,file='words.dat',access='stream',form='unformatted',status='new')
 do i=1,6
  f=b2_phase_pool_forcing_t();f%infiltration=withdrawal(i)
  if(i==3)then
   f%rain=.1d0;f%rain_c=5
  endif
  call prepare_operational_ground_context(p,base,f,0d0,seconds(i),1d0,.22d0,bp,bs,context,status, &
   pond_cm=0d0,combined_pond=.true.,native_runoff_mm=0d0,origin=origin)
  if(status/=0)error stop 'current immutable context refused'
  call select_operational_ground_mode(context,1)
  ! Actual captured potential/withdrawal/Tskin tuples; node donor2.5C is an
  ! explicit controlled input, not a reconstruction of private field state.
  call trial_operational_ground_callback(context,skin(i),canopy,potential(i),2.5d0,r)
  print *, 'CURRENT_PROVIDER_CASE',i,r%available,r%status,r%vapor_mm,r%phase%produced
  if(r%available)then
   if(.not.r%phase%produced.or..not.r%phase%ledger%admissible)error stop 'missing original FULL native phase'
   if(r%vapor_mm/=potential(i))error stop 'signed current vapor changed'
  endif
  if(i==5.and.r%available)error stop 'insufficient actual incoming vapor invented water'
  values=[merge(1d0,0d0,r%available),r%vapor_mm,r%heat_j_m2,r%phase%candidate%water%liquid, &
   r%phase%candidate%water%temperature]
  write(u)values
 enddo
 call trial_operational_ground_callback(context,2d0,canopy,ieee_value(0d0,ieee_quiet_nan),2.5d0,r)
 if(r%available)error stop 'nonfinite vapor admitted'
 close(u)
end program
