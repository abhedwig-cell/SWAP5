program previous_surface_driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 implicit none
 type(b2_surface_request_t)::r,changed
 type(b2_surface_result_t)::reference,seeded,previous,warm_cond,none,invalid
 type(b2_phase_pool_parameters_t)::p
 real(real64)::maximum_difference
 integer::i
 p%phase%available=.true.;p%phase%owner='focused native dry dew'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%air_phase_parameters=p;r%dew_model=1;r%saturation_model=2
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_vapor_capacity_mm=10
 r%ground_temperature_c=-1;r%canopy_phase_active=.true.;r%canopy_ice=.true.;r%canopy_temperature_c=0
 r%seconds=60;r%air_c=4;r%air_q=.0043d0;r%sw_down=0;r%lw_down=300
 r%lai=3;r%cover=.8d0;r%canopy_capacity_mm=1;r%storage_mm=.08d0;r%stomatal=100
 r%ra=100;r%rb=60;r%rf=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-9000d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[-2d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]

 maximum_difference=0
 do i=1,4
  select case(i)
  case(1);r%lw_down=280
  case(2);r%lw_down=294
  case(3);r%lw_down=300
  case(4);r%lw_down=320
  end select
  call trial_b2_shared_surface(r,reference);call valid(reference)
  previous=reference
  call trial_b2_shared_surface_from_previous(r,previous,seeded);call valid(seeded)
  if(.not.seeded%previous_seed_attempted.or..not.seeded%previous_seed_accepted)error stop 'native seed unused'
  if(i==2.and.(seeded%temperature(2)/=0.or.min(seeded%dry_condensate_liquid_mm,seeded%dry_condensate_ice_mm)<=0)) &
   error stop 'mixed dry material coordinate lost'
  maximum_difference=max(maximum_difference,maxval(abs(reference%temperature-seeded%temperature)))
  if(maxval(abs(reference%temperature-seeded%temperature))>1d-5)error stop 'same physical root lost'
  if(any(previous%temperature/=reference%temperature).or.previous%node_q/=reference%node_q) &
   error stop 'previous result mutated'
  changed=r;changed%ground_temperature_c=r%ground_temperature_c+.001d0
  call trial_b2_shared_surface(changed,reference);call valid(reference)
  call trial_b2_shared_surface_from_previous(changed,previous,seeded);call valid(seeded)
  if(seeded%temperature(3)/=changed%ground_temperature_c)error stop 'current prescribed phase temperature ignored'
  if(maxval(abs(reference%temperature-seeded%temperature))>1d-5)error stop 'changed request root parity'
  if(i==3)warm_cond=previous
 enddo
 ! Wrong previous phase branch must return to the original complete solver.
 call trial_b2_shared_surface(r,reference);call valid(reference)
 call trial_b2_shared_surface_from_previous(r,warm_cond,seeded);call valid(seeded)
 if(.not.seeded%previous_seed_attempted.or.seeded%previous_seed_accepted.or.seeded%dry_condensation_mm/=0) &
  error stop 'inadmissible previous dry branch accepted'
 if(any(seeded%temperature/=reference%temperature).or.seeded%node_q/=reference%node_q)error stop 'fallback changed reference'
 ! A new actual root request is reevaluated; old zero sinks are never cached.
 changed=r;changed%hydraulic%pressure_head=[-500d0];changed%root_donor_c=[-1d0]
 call trial_b2_shared_surface(changed,reference);call valid(reference)
 call trial_b2_shared_surface_from_previous(changed,warm_cond,seeded);call valid(seeded)
 if(reference%transpiration_mm<=0.or.seeded%transpiration_mm<=0)error stop 'current native root demand ignored'
 if(abs(reference%transpiration_mm-seeded%transpiration_mm)>1d-8)error stop 'fresh root flux parity'
 call trial_b2_shared_surface_from_previous(r,none,seeded);call valid(seeded)
 if(seeded%previous_seed_attempted)error stop 'unproduced previous hint used'
 invalid=warm_cond;invalid%temperature(2)=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_shared_surface_from_previous(r,invalid,seeded);call valid(seeded)
 if(seeded%previous_seed_attempted)error stop 'nonfinite hint used'
 changed=r;changed%air_q=-1
 call trial_b2_shared_surface_from_previous(changed,warm_cond,seeded)
 if(seeded%produced.or.seeded%status/=B2_ENERGY_INPUT)error stop 'invalid new request bypassed'
 print '(a,es24.15)','B2_NATIVE_PREVIOUS_SURFACE_COORDINATES=PASS ',maximum_difference
contains
 subroutine valid(y)
  type(b2_surface_result_t),intent(in)::y
  if(.not.y%produced)then
   print *,y%status,y%solver_reason,y%residual;error stop 'native seeded surface refused'
  endif
  if(maxval(abs(y%residual))>=1d-5)error stop 'original raw gate'
  if(abs(sum(y%vapor_surface_w_m2)+y%surface_sensible_w_m2-y%h-y%vapor_air_w_m2-y%condensate_air_w_m2)>1d-5) &
   error stop 'independent node material enthalpy'
 end subroutine
end program
