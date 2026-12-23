program winter_subnormal_driver
 use iso_fortran_env,only:real64,real128
 use mod_b2_surface_phase_pool
 use mod_b2_phase_trial_bounds
 use mod_b2_phase_canopy
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::s
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_canopy_result_t)::o
 real(real64)::lo,hi,q
 integer::j,phase
 logical::ok
 p%phase%available=.true.;p%phase%owner='actual-May15-underflow-control'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 s%water%liquid=3.9300764423420019d-314;s%water%temperature=24.162731809304095d0
 call bound_b2_phase_trial_heat(p,s,f,lo,hi,ok,s%water%temperature,q)
 print *,'ACTUAL_MAY15_BOUND',ok,q,s%water%liquid,spacing(s%water%liquid)
 if(.not.ok)error stop 'native heat bound unavailable'
 call trial_b2_phase_canopy(p,s,.21d0,0d0,0d0,20d0,0d0,20d0,0d0,q,o,0d0,0d0,0d0,20d0)
 print *,'ACTUAL_MAY15_POOL',o%produced,o%status,o%phase%native_status
 if(.not.o%produced)error stop 'nonzero subnormal inventory erased'
 if(o%phase%candidate%water%liquid/=s%water%liquid)error stop 'inventory not exact'
 if(abs(o%phase%candidate%water%temperature-s%water%temperature)>1d-8)error stop 'native equilibrium temperature'
 if(.not.o%phase%ledger%admissible)error stop 'native E13 refused'
 if(q/=0)error stop 'unchanged native state must need zero heat'
 ! Every positive representable inventory down to the last IEEE quantum is
 ! real input, not an exhaust event. Test both actual native phase branches.
 do phase=1,2
  do j=950,1074,4
   s=b2_phase_pool_state_t()
   if(phase==1)then
    s%water%liquid=scale(1d0,-j);s%water%temperature=10
   else
    s%water%ice=scale(1d0,-j);s%snow_ice=s%water%ice;s%water%temperature=-5
   endif
   call bound_b2_phase_trial_heat(p,s,f,lo,hi,ok,s%water%temperature,q)
   if(.not.ok.or.q/=0)error stop 'small inventory heat bound'
   call trial_b2_phase_canopy(p,s,.21d0,0d0,0d0,20d0,0d0,20d0,0d0,q,o,0d0,0d0,0d0,20d0)
   if(.not.o%produced)error stop 'native small phase refused'
   if(o%phase%candidate%water%liquid/=s%water%liquid.or.o%phase%candidate%water%ice/=s%water%ice) &
    error stop 'small inventory changed'
  enddo
 enddo
 s%water%liquid=nearest(0d0,1d0)
 if(remaining_b2_pool_mass(real(s%water%liquid,real128),0d0)/=real(s%water%liquid,real128)) &
  error stop 'last IEEE inventory quantum erased'
 if(remaining_b2_pool_mass(2*real(s%water%liquid,real128),s%water%liquid)/=real(s%water%liquid,real128)) &
  error stop 'genuine subnormal retained mass erased'
 if(remaining_b2_pool_mass(real(s%water%liquid,real128),2*s%water%liquid)>=0) &
  error stop 'genuine subnormal oversupply masked'
 if(remaining_b2_pool_mass(1.0_real128,nearest(1d0,-1d0))/=0)error stop 'normal exhaust contract changed'
 print *,'B2_NATIVE_SUBNORMAL_PHASE_INVENTORY=PASS'
end program
