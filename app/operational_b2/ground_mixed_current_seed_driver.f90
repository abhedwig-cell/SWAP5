program bare_mixed_current_component
 use iso_fortran_env,only:real64,int64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_canopy_capacity_release
 use mod_operational_b2_ground_callback
 use mod_operational_b2_ground_pond
 implicit none
 type(b2_surface_request_t)::r,trial
 type(b2_surface_result_t)::point,other,y,old
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base,donor
 type(b2_phase_pool_forcing_t)::incoming,event_forcing
 type(b2_canopy_capacity_release_t)::release
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::snapshot
 type(ground_pond_projection_t)::projection
 type(ground_pond_trial_t)::event
 type(b2_phase_pool_result_t)::event_phase
 real(real64)::x(5),crossing(5),g_observed,ssnow,slw,pond
 integer::status
 logical::match
 p%phase%available=.true.;p%phase%owner='OPERATIONAL_B2_DECLARED_PW31'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 ! Native zero-time material construction of the PUBLIC actual S0. This is
 ! a declared component donor fixture, not a reconstruction of field history.
 call initialize_empty_ground_pond(owner,p,repeat('b',64),1,0d0,0d0,0d0,status)
 if(status/=0)error stop 'fixture empty owner'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 donor%water%ice=.097590653236906327d0;donor%water%temperature=-.93527546556852048d0
 call trial_ground_pond_capacity(snapshot,p,donor,0d0,release,event_forcing,event,status)
 if(status/=0)error stop 'fixture native capacity transfer'
 call observe_ground_pond_trial(event,event_phase,projection,g_observed,match,status)
 ! Observe without manufacturing opaque owner/snapshot internals.
 pond=projection%native_pond_cm
 call commit_ground_pond(owner,snapshot,event,pond,0d0,0d0,projection,status)
 if(status/=0)error stop 'fixture stock event commit'
 ssnow=projection%ssnow_cm;slw=projection%slw_cm
 pond=projection%native_pond_cm
 call observe_ground_pond(owner,pond,ssnow,slw,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,base,projection,status)
 if(status/=0.or.base%water%ice/=donor%water%ice.or.base%water%temperature/=donor%water%temperature) &
  error stop 'fixture S0 words'
 incoming%rain=.061601550014164029d0;incoming%snow=.0019096804564486169d0
 incoming%rain_c=2.1954488086719834d0;incoming%snow_c=0;incoming%soil_donor_c=-1.6595678737685478d0
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=2286.4042969420552d0;r%air_c=2.1954488086719834d0;r%air_q=.0028256599325686693d0
 r%pressure_pa=99447.5546875d0
 r%air_density=r%pressure_pa/(287.05d0*(r%air_c+273.15d0)*(1+.609133d0*r%air_q))
 r%sw_down=144.63975694444446d0;r%lw_down=229.12055555555557d0
 r%rain_mm=incoming%rain;r%rain_temperature_c=incoming%rain_c
 r%root_donor_c=[incoming%soil_donor_c]
 ! Bare has no RWU query. One finite hydraulic slot supplies only the named
 ! top donor/pond interface; these unused profile placeholders are not field data.
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-75d0];r%hydraulic%water_content=[.3d0]
 r%hydraulic_capacity_mm=1.4544900931229788d-5
 r%boesten_parameters%cofred=.54d0
 r%boesten_state%spev=.25276769502858876d0;r%boesten_state%saev=r%boesten_state%spev
 r%dynamic_transfer=.true.;r%prepare_transfer_geometry=.true.
 r%transfer_parameters%canopy_active=.false.
 r%transfer_parameters%reference_height_m=29.627882435519744d0
 r%transfer_parameters%wind_m_s=9.9277951241192142d0;r%transfer_parameters%blh_m=1052.0443115234375d0
 r%transfer_parameters%stability_root_continuation=.true.
 r%transfer_parameters%stability_root_anchor_inv_m=.0080985445885271793d0
 r%ground_albedo=.15d0;r%ground_emissivity=.98d0
 r%phase_temperature_bounds_c=[-50d0,58d0]
 r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_temperature_c=base%water%temperature
 r%operational_combined_pond=.true.;allocate(r%operational_pond_origin);r%operational_pond_origin=snapshot
 allocate(r%operational_ground_context)
 call prepare_operational_ground_context(p,base,incoming,0d0,r%seconds,r%hydraulic_capacity_mm, &
  incoming%soil_donor_c,r%boesten_parameters,r%boesten_state,r%operational_ground_context,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.false.)
 if(status/=0)error stop 'fixture native ground context'
 call select_operational_ground_mode(r%operational_ground_context,1)
 r%operational_material_coordinate_hint=.true.
 x=[.45840467859975775d0,.45840467859975775d0,1.8112390443373926d-8, &
  .45840467859975775d0,3.6230283386576847d0]
 crossing=[.45840457937042789d0,.45840457937042789d0,-1.0407457567966763d-7, &
  .45840457937042789d0,3.6230283101799383d0]
 ! The field trace does not serialize its thermal Schur coefficients.
 ! Recover its observed G at this PUBLIC point from the native zero-G
 ! residual. The one-component heat response is explicit, not field-bit proof;
 ! at the target Tskin=0 only this intercept enters the mixed-chart solve.
 call observe_point(r,x,point)
 g_observed=point%residual(3)-(-3.1713840197535319d0)
 r%heat_conductance=1;r%heat_intercept_c=x(3)-g_observed
 call observe_point(r,x,point);call observe_point(r,crossing,other)
 print *, 'ACTUAL_PUBLIC_PW_STATE',base%water%ice,base%water%temperature
 print *, 'OBSERVED_POINT',point%residual,point%operational_ground%phase%candidate%water%liquid
 print *, 'CROSS_POINT',other%residual,other%operational_ground%phase%candidate%water%ice
 if(abs(point%residual(4)-(-.43524581633619164d0))>1d-8.or. &
  abs(point%residual(5)-(-.39779806486640518d0))>1d-8)error stop 'public atmospheric point mismatch'
 r%operational_current_mixed_retry=.false.
 call retry_current_ground_mixed_chart(r,x,crossing,0,1,old)
 if(old%produced)error stop 'default OFF entered retry'
 r%operational_current_mixed_retry=.true.
 call retry_current_ground_mixed_chart(r,x,x,0,1,old)
 if(old%produced)error stop 'no crossing entered retry'
 call retry_current_ground_mixed_chart(r,x,crossing,0,2,old)
 if(old%produced)error stop 'unsupported SAT topology entered retry'
 call retry_current_ground_mixed_chart(r,x,crossing,0,1,y)
 print *, 'CURRENT_MIXED_NATIVE_RESULT',y%produced,y%status,y%solver_reason,y%temperature,y%node_q,y%residual
 if(.not.y%produced.or.y%status/=0)error stop 'CURRENT mixed root not produced'
 if(y%temperature(3)/=0.or.y%operational_ground%target_ice_fraction<=0.or. &
  y%operational_ground%target_ice_fraction>=1)error stop 'retained mixed solution missing'
 if(.not.y%operational_ground%phase%produced.or..not.y%operational_ground%phase%ledger%admissible) &
  error stop 'FULL native phase missing'
 if(min(y%operational_ground%phase%candidate%water%liquid,y%operational_ground%phase%candidate%water%ice)<=0) &
  error stop 'retained mixed stock missing'
 print *, 'RETAINED_NATIVE_MIXED',y%operational_ground%target_ice_fraction, &
  y%operational_ground%phase%candidate%water%liquid,y%operational_ground%phase%candidate%water%ice
 if(any(abs(y%residual)>1d-5))error stop 'native residual gate'
 print *, 'PASS CURRENT-node mixed retry; native PW31/E13 and all Shared sign gates'
contains
 subroutine observe_point(request,coordinate,result)
  type(b2_surface_request_t),intent(in)::request
  real(real64),intent(in)::coordinate(5)
  type(b2_surface_result_t),intent(out)::result
  call trial_b2_shared_surface(request,result,initial_guess=coordinate,dry_condensation_branch=0,air_condensation_branch=1, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
 end subroutine
end program
