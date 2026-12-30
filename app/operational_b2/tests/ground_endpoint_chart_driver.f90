! Manufactured native component requests; NOT reconstructed field packets.
program cold_dry_air_contract
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_operational_b2_ground_callback
 use mod_operational_b2_wet_callback
 use mod_b2_air_condensate_export,only:observe_b2_condensate_enthalpy
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::clear,y,hinted
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming,caught
 real(real64)::seed(5),hc,hv
 integer::status,k
 p%phase%available=.true.;p%phase%owner='COLD_COMPONENT_NOT_FIELD'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.07d0;p%pond_capacity=0;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.3d0;p%ice_k=2.2d0;p%water_k=.6d0
 open(91,file='normal.dat',access='stream',form='unformatted',status='replace')
 block
 type(b2_surface_request_t)::warm
 warm%experimental_enabled=.true.;warm%caloric_mode=.true.;warm%caloric_inputs_available=.true.
 warm%seconds=900;warm%air_c=15;warm%air_q=.005d0;warm%sw_down=300;warm%lw_down=340
 warm%ra=40;warm%rb=25;warm%rf=150;warm%stomatal=100
 warm%heat_conductance=12;warm%heat_intercept_c=8;warm%hydraulic_capacity_mm=.5d0
 warm%hydraulic%active_nodes=1;warm%hydraulic%pressure_head=[-500d0];warm%hydraulic%water_content=[.3d0]
 warm%root_donor_c=[10d0];warm%boesten_parameters%cofred=.54d0
 call trial_b2_shared_surface(warm,y)
 if(.not.y%produced)error stop 'unchanged warm default native control'
 call capture(y)
 end block
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=900;r%air_c=-3;r%air_q=.0015d0;r%sw_down=0;r%lw_down=250
 r%ra=40;r%rb=25;r%rf=150;r%stomatal=100
 r%heat_conductance=6;r%heat_intercept_c=-1;r%hydraulic_capacity_mm=.5d0
 r%boesten_parameters%cofred=.54d0
 r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
 r%root_donor_c=[-2d0,-2d0]
 r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
 r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_temperature_c=-5
 r%operational_constitutive_probes=.true.;r%operational_chord_newton=.true.
 r%operational_material_coordinate_hint=.true.
 g%water%ice=10;g%water%temperature=-5;g%snow_ice=10
 incoming%soil_donor_c=-2
 allocate(r%operational_ground_context)
 call prepare_operational_ground_context(p,g,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
  r%root_donor_c(1),r%boesten_parameters,r%boesten_state,r%operational_ground_context,status)
 if(status/=0)error stop 'native cold ground context'
 call select_operational_ground_mode(r%operational_ground_context,2)
 do k=1,2
  if(k==2)then
   r%cover=.8d0;r%lai=3;r%canopy_capacity_mm=1;r%storage_mm=.1d0
   r%canopy_phase_active=.true.;r%canopy_ice=.true.;r%canopy_temperature_c=-2;r%canopy_water_temperature0_c=-2
   c%water%ice=.1d0;c%water%temperature=-2
   r%sw_down=100;r%lw_down=300;r%heat_intercept_c=-4
   allocate(r%operational_wet_context)
   call prepare_operational_wet_context(p,c,1d0,caught,r%operational_wet_context,status)
   if(status/=0)error stop 'native cold wet context'
   call select_operational_wet_mode(r%operational_wet_context,2)
   call prepare_operational_ground_context(p,g,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
    r%root_donor_c(1),r%boesten_parameters,r%boesten_state,r%operational_ground_context,status)
   if(status/=0)error stop 'current covered ground context'
   call select_operational_ground_mode(r%operational_ground_context,2)
  endif
  seed=[r%air_c,r%air_c,0d0,r%air_c,r%air_q*1000]
  call observe_b2_condensate_enthalpy(p,-5d0,1d0,hc,hv,status);seed(3)=hc/B2_LIQUID_CP
  if(k==2)then
   call observe_b2_condensate_enthalpy(p,-2d0,1d0,hc,hv,status);seed(1)=hc/B2_LIQUID_CP
  endif
  call trial_b2_shared_surface(r,clear,initial_guess=seed,dry_condensation_branch=1, &
   air_condensation_branch=1,reduced_search_enabled=.false.)
  print *,'COLD_CLEAR_REFERENCE',k,clear%produced,clear%status,clear%solver_reason,clear%temperature
  if(.not.clear%produced)error stop 'native clear control did not produce'
  call capture(clear)
  call trial_b2_shared_surface_from_previous(r,clear,hinted)
  if(.not.hinted%produced.or..not.hinted%previous_seed_attempted.or..not.hinted%previous_seed_accepted) &
   error stop 'native cold produced metadata hint failed'
  call capture(hinted)
  seed(:4)=clear%temperature;seed(5)=1000*clear%node_q
  call observe_b2_condensate_enthalpy(p,clear%temperature(3),clear%operational_ground%target_ice_fraction,hc,hv,status)
  seed(3)=hc/B2_LIQUID_CP
  if(k==2)then
   call observe_b2_condensate_enthalpy(p,clear%temperature(1),clear%operational_wet%target_ice_fraction,hc,hv,status)
   seed(1)=hc/B2_LIQUID_CP
  endif
  call observe_b2_condensate_enthalpy(p,clear%temperature(4),merge(1d0,0d0,clear%temperature(4)<0),hc,hv,status)
  seed(4)=hc/B2_LIQUID_CP
  if(k==2)then
   call observe_b2_condensate_enthalpy(p,clear%temperature(2),merge(1d0,0d0,clear%temperature(2)<0),hc,hv,status)
   seed(2)=hc/B2_LIQUID_CP
  endif
  call trial_b2_shared_surface(r,y,initial_guess=seed,dry_condensation_branch=merge(2,1,k==2), &
   air_condensation_branch=2,reduced_search_enabled=.false.)
  print *,'COLD_WRONG_GRAPH',k,y%produced,y%status,y%solver_reason,y%solver_attempt,y%temperature
 enddo
 block
 type(b2_surface_request_t)::z
 type(b2_phase_pool_state_t)::thin
 type(b2_phase_pool_forcing_t)::zero
 z=r;z%lai=0;z%cover=0;z%storage_mm=0;z%canopy_capacity_mm=0;z%canopy_phase_precip_mm=0
 z%canopy_phase_active=.false.;z%canopy_water_temperature0_c=0
 if(allocated(z%operational_wet_context))deallocate(z%operational_wet_context)
 z%air_c=15;z%air_q=.003d0;z%sw_down=300;z%lw_down=340
 z%heat_conductance=12;z%heat_intercept_c=8;z%root_donor_c=10;z%hydraulic_capacity_mm=.5d0
 thin%water%ice=.001d0;thin%water%temperature=-.1d0
 call prepare_operational_ground_context(p,thin,zero,0d0,z%seconds,z%hydraulic_capacity_mm, &
  10d0,z%boesten_parameters,z%boesten_state,z%operational_ground_context,status)
 if(status/=0)error stop 'native thin ground context'
 call select_operational_ground_mode(z%operational_ground_context,2)
 call observe_b2_condensate_enthalpy(p,0d0,.5d0,hc,hv,status)
 seed=[15d0,15d0,hc/B2_LIQUID_CP,15d0,3d0]
 call trial_b2_shared_surface(z,y,initial_guess=seed,dry_condensation_branch=1, &
  air_condensation_branch=1,reduced_search_enabled=.false.,clear_regime_retry=.false., &
  opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 print *,'DEPLETED_GROUND_ROOT',y%produced,y%status,y%solver_reason,y%solver_attempt,y%temperature
 if(thin%water%ice/=.001d0.or.thin%water%temperature/=-.1d0)error stop 'depleted retry mutated base'
 end block
 close(91)
contains
 subroutine capture(v)
  type(b2_surface_result_t),intent(in)::v
  write(91)v%produced,v%status,v%previous_seed_attempted,v%previous_seed_accepted,v%previous_seed_fallback_reason
  write(91)v%temperature,v%node_q,v%residual,v%component_rn_w_m2,v%component_h_w_m2,v%vapor_surface_w_m2
  write(91)v%soil_mm,v%interception_mm,v%dew_mm,v%transpiration_mm,v%potential_transpiration_mm, &
   v%reference_vapor_mm,v%condensate_air_mm,v%g,v%root_liquid_w_m2,v%vapor_air_w_m2,v%root_sink_cm_day
  if(v%operational_ground%available)then
   write(91)v%operational_ground%phase%caloric%m0,v%operational_ground%phase%caloric%m1, &
    v%operational_ground%phase%caloric%source_in,v%operational_ground%phase%caloric%source_out, &
    v%operational_ground%phase%caloric%source_t,v%operational_ground%heat_j_m2
  endif
  if(v%operational_wet%available)then
   write(91)v%operational_wet%canopy%phase%caloric%m0,v%operational_wet%canopy%phase%caloric%m1, &
    v%operational_wet%canopy%phase%caloric%source_in,v%operational_wet%canopy%phase%caloric%source_out, &
    v%operational_wet%canopy%phase%caloric%source_t,v%operational_wet%heat_j_m2
  endif
 end subroutine
end program
