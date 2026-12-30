! Real PW31/E13, focused multi-stream rounding control; no new model forcing.
program ground_internal_drain
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_ground_callback
 use mod_restricted_surface_evaporation
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_canopy_result_t)::canopy
 type(operational_ground_context_t)::ctx
 type(operational_ground_receipt_t)::y
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 character(16)::mode
 integer::i,status,rounding_channels
 real(real64)::mass
 call get_command_argument(1,mode)
 p%phase%available=.true.;p%phase%owner='native-internal-drain-interface-control'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.07d0;p%pond_capacity=0;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.3d0;p%ice_k=2.2d0;p%water_k=.6d0;bp%cofred=.54d0
 rounding_channels=0
 do i=1,64
  incoming=b2_phase_pool_forcing_t()
  incoming%rain=.08d0+real(i,real64)*.00001d0;incoming%rain_c=6.5d0
  incoming%snow=2.37431d-7+real(i,real64)*7.654321d-18;incoming%snow_c=0
  incoming%material_liquid_in=.01300548d0+real(i,real64)*1.23456789d-10;incoming%material_liquid_c=5.8d0
  call prepare_operational_ground_context(p,base,incoming,0d0,1008d0,1d0,8d0,bp,bs,ctx,status)
  if(status/=0)error stop 'internal drain context refused'
  call select_operational_ground_mode(ctx,1)
  call trial_operational_ground_callback(ctx,8d0,canopy,0d0,6d0,y)
  if(.not.y%phase%produced)error stop 'native PW31/E13 phase refused'
  if(y%phase%candidate%water%liquid/=0.or.y%phase%candidate%water%ice/=0.or. &
   y%phase%candidate%snow_ice/=0.or.y%phase%pond_liquid/=0)error stop 'not an empty liquid endpoint'
  if(y%phase%runoff>0)then
   rounding_channels=rounding_channels+1
   if(mode=='old')then
    if(y%available)error stop 'old refusal was not reproduced'
   endif
  endif
  if(mode/='old')then
   if(.not.y%available)error stop 'valid internal native drain rejected'
   if(y%drain_mm/=y%phase%infiltration+y%phase%runoff)error stop 'internal drain channel omitted'
  endif
  mass=incoming%rain+incoming%snow+incoming%material_liquid_in
  if(abs(y%phase%infiltration+y%phase%runoff-mass)>1d-12)error stop 'native material mass lost'
  if(.not.y%phase%ledger%admissible)error stop 'native energy ledger bypassed'
  write(*,'(i0,1x,l1,1x,4(es25.17e3,1x))')i,y%available,y%phase%runoff, &
   y%phase%infiltration,y%phase%ledger%water_column,y%phase%ledger%energy_column
 enddo
 if(rounding_channels==0)error stop 'control did not exercise the native rounding drain'
 print *, 'PASS native internal rounding-channel cases',rounding_channels
end program
