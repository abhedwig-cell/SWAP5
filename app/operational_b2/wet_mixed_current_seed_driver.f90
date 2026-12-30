program wet_mixed_component
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_air_condensate_export,only:observe_b2_condensate_enthalpy
 use mod_operational_b2_wet_callback
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::point,other,y,old
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::caught
 real(real64)::x(5),crossing(5),hc,hv
 integer::status,j
 p%phase%available=.true.;p%phase%owner='CONTROLLED_WET_MIXED_COMPONENT_NOT_FIELD'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%liquid=.28650881997720040d0;base%water%temperature=.26312659413370848d0
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=1945.6169463694096d0;r%air_c=1.7640415934782823d0;r%air_q=.003175938967615366d0
 r%air_density=1.2d0;r%pressure_pa=101325;r%sw_down=0;r%lw_down=300
 r%cover=.28387976489843525d0;r%lai=.742016d0;r%storage_mm=base%water%liquid
 r%canopy_capacity_mm=.371008d0;r%canopy_water_temperature0_c=base%water%temperature
 r%ra=100;r%rb=50;r%rf=150;r%stomatal=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 r%root_donor_c=[.24066847849474113d0];r%hydraulic_capacity_mm=1
 r%boesten_parameters%cofred=.54d0
 r%heat_conductance=10;r%heat_intercept_c=.2d0
 r%canopy_phase_active=.true.;r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1
 r%air_condensate_export=.true.;r%phase_temperature_bounds_c=[-50d0,58d0]
 allocate(r%operational_wet_context)
 call prepare_operational_wet_context(p,base,r%canopy_capacity_mm,caught,r%operational_wet_context,status)
 if(status/=0)error stop 'native wet context'
 call select_operational_wet_mode(r%operational_wet_context,1)
 r%operational_material_coordinate_hint=.true.
 x=[-3.9722203929587411d-7,.54044094512382579d0,1d0, &
  1.0845435761517532d0,3.3745957995265292d0]
 crossing=x;crossing(1)=1.1877692845286774d-7
 call observe_point(r,x,point);call observe_point(r,crossing,other)
 print *, 'WET_POINT',point%residual,point%operational_wet%canopy%phase%candidate%water%ice
 print *, 'WET_CROSS',other%residual,other%operational_wet%canopy%phase%candidate%water%liquid
 r%operational_current_wet_mixed_retry=.false.
 call retry_current_wet_mixed_chart(r,x,crossing,1,1,old)
 if(old%produced)error stop 'default OFF entered retry'
 r%operational_current_wet_mixed_retry=.true.
 call retry_current_wet_mixed_chart(r,x,x,1,1,old)
 if(old%produced)error stop 'no crossing entered retry'
 call retry_current_wet_mixed_chart(r,x,crossing,1,2,old)
 if(old%produced)error stop 'SAT entered retry'
 call retry_current_wet_mixed_chart(r,x,crossing,1,1,y)
 print *, 'CURRENT_MIXED_WET_RESULT',y%produced,y%status,y%solver_reason,y%temperature,y%residual
 if(.not.y%produced)error stop 'mixed wet native solve refused'
 if(y%temperature(1)/=0.or..not.y%operational_wet%canopy%phase%ledger%admissible) &
  error stop 'FULL retained mixed wet missing'
 if(any(abs(y%residual)>1d-5))error stop 'native residual gate'
 if(y%operational_wet%target_ice_fraction<=0.or.y%operational_wet%target_ice_fraction>=1) &
  error stop 'native mixed phase absent'
 if(operational_wet_mode(r%operational_wet_context)/=1.or..not.r%operational_current_wet_mixed_retry.or. &
  base%water%liquid/=.28650881997720040d0)error stop 'immutable origin mutated'
 ! Additional manufactured native request: force the complementary dry graph
 ! to be tested after a converged, strictly REFUSED dry1 mixed wet endpoint.
 base=b2_phase_pool_state_t()
 base%water%liquid=.0027602019231100236d0;base%water%ice=.000065995385129603197d0
 r%seconds=2456.7978491894996d0;r%air_c=4.7950883833806301d0;r%air_q=.0035739445593208075d0
 r%pressure_pa=100892.3203125d0;r%sw_down=0;r%lw_down=244.24637152777777d0
 r%cover=.58038056968471863d0;r%lai=1.9297935483889210d0
 r%canopy_capacity_mm=.96489677419446052d0;r%storage_mm=base%water%liquid+base%water%ice
 r%canopy_water_temperature0_c=0;r%root_donor_c=7.5184105286552292d0
 r%heat_intercept_c=7.1650971595652493d0
 call prepare_operational_wet_context(p,base,r%canopy_capacity_mm,caught,r%operational_wet_context,status)
 if(status/=0)error stop 'native mixed origin'
 call select_operational_wet_mode(r%operational_wet_context,2)
 r%operational_current_wet_mixed_retry=.false.
 call observe_b2_condensate_enthalpy(p,0d0,.5d0,hc,hv,status)
 if(status/=0)error stop "native mixed seed encoding"
 x=[hc/4180d0,-1.7211981283899238d0,6.6559486258807876d0,-1.0782711761856345d0,3.5811186910796669d0]
 do j=1,2
 if(j==2)r%lw_down=220d0
 call trial_b2_shared_surface(r,old,initial_guess=x,dry_condensation_branch=1,air_condensation_branch=1, &
  reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
  opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 print *, 'NATIVE_DRY1_STRICT_REFUSAL',old%produced,old%status,old%solver_reason,old%solver_last_temperature, &
  old%dry_potential_vapor_mm,old%mean_wet_fraction
 if(old%produced.or.old%solver_reason/=7)error stop 'fixture needs real native dry1 sign refusal'
 point=old;point%solver_reason=4
 call retry_current_wet_dry_graph(r,point)
 if(point%produced.or.point%solver_reason/=4)error stop 'non-sign failure retried'
 point=old;point%mean_wet_fraction=1
 call retry_current_wet_dry_graph(r,point)
 if(point%produced.or.point%solver_reason/=7)error stop 'unrepresented dry area retried'
 point=old;point%solver_last_temperature(2)=point%solver_last_temperature(2)+1
 call retry_current_wet_dry_graph(r,point)
 if(point%produced.or.point%solver_reason/=7)error stop 'inconsistent failed coordinates retried'
 call retry_current_wet_dry_graph(r,old)
 print *, 'NATIVE_DRY2_CURRENT_RESULT',old%produced,old%status,old%solver_reason,old%temperature,old%residual
 if(.not.old%produced.or.old%dry_condensation_branch/=2)error stop 'complementary FULL dry2 not produced'
 if(j==2.and.old%temperature(2)>=0)error stop 'cold dry enthalpy path not exercised'
 enddo
 print *, 'PASS CURRENT-node mixed retry native wet'
contains
 subroutine observe_point(request,coordinate,result)
  type(b2_surface_request_t),intent(in)::request
  real(real64),intent(in)::coordinate(5)
  type(b2_surface_result_t),intent(out)::result
  call trial_b2_shared_surface(request,result,initial_guess=coordinate,dry_condensation_branch=1,air_condensation_branch=1, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
 end subroutine
end program
