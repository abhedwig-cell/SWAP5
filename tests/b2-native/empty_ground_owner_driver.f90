program empty_ground_owner_driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_surface_phase_pool
 use mod_b2_ground_surface_ownership
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base,positive
 type(b2_phase_pool_forcing_t)::f,changed
 type(b2_phase_pool_result_t)::empty,with_ice,repeated
 real(real64)::small
 p%phase%available=.true.;p%phase%owner='native-empty-owner-contract'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%temperature=8.1757158451509753d0
 f%soil_donor_c=8.3247315482340731d0;f%vapor_donor_c=.13460964239756315d0
 call trial_b2_surface_phase_pool(p,base,f,empty)
 if(.not.empty%produced)error stop 'native empty trial'
 if(.not.b2_ground_owner_is_absent(base,f,empty,0d0,0d0,.false.))error stop 'native exact absence unrecognized'
 if(b2_ground_owner_is_absent(base,f,empty,0d0,0d0,.true.))error stop 'capacity event ignored'
 small=nearest(0d0,1d0)
 if(b2_ground_owner_is_absent(base,f,empty,small,0d0,.false.))error stop 'accepted pond erased'
 if(b2_ground_owner_is_absent(base,f,empty,0d0,small,.false.))error stop 'trial pond erased'
 positive=base;positive%water%liquid=small
 if(b2_ground_owner_is_absent(positive,f,empty,0d0,0d0,.false.))error stop 'subnormal prior liquid erased'
 positive=base;positive%water%ice=small
 if(b2_ground_owner_is_absent(positive,f,empty,0d0,0d0,.false.))error stop 'subnormal prior ice erased'
 changed=f;changed%material_ice_in=small
 if(b2_ground_owner_is_absent(base,changed,empty,0d0,0d0,.false.))error stop 'subnormal incoming ice erased'
 changed=f;changed%material_liquid_in=small
 if(b2_ground_owner_is_absent(base,changed,empty,0d0,0d0,.false.))error stop 'subnormal incoming liquid erased'
 changed=f;changed%vapor_export=small
 if(b2_ground_owner_is_absent(base,changed,empty,0d0,0d0,.false.))error stop 'vapor transfer ignored'
 changed=f;changed%heat_j_m2=small
 if(b2_ground_owner_is_absent(base,changed,empty,0d0,0d0,.false.))error stop 'caloric input ignored'
 changed=f;changed%rain=ieee_value(0d0,ieee_quiet_nan)
 if(b2_ground_owner_is_absent(base,changed,empty,0d0,0d0,.false.))error stop 'NaN source admitted'
 changed=f;changed%material_ice_in=1.1311200463519061d-4;changed%material_ice_c=0
 call trial_b2_surface_phase_pool(p,base,changed,with_ice)
 if(.not.with_ice%produced.or.with_ice%candidate%water%ice/=changed%material_ice_in)error stop 'native genuine ice'
 if(b2_ground_owner_is_absent(base,changed,with_ice,0d0,0d0,.false.))error stop 'actual native ice erased'
 call trial_b2_surface_phase_pool(p,base,f,repeated)
 if(.not.b2_ground_owner_is_absent(base,f,repeated,0d0,0d0,.false.))error stop 'discarded retry'
 if(any(empty%caloric%m1/=repeated%caloric%m1))error stop 'native repeated empty inventory'
 if(base%water%liquid/=0.or.base%water%ice/=0.or.f%material_ice_in/=0)error stop 'original inputs mutated'
 print *,'B2_EXACT_EMPTY_GROUND_OWNER=PASS',small,with_ice%candidate%water%ice
end program
