program test_trace_frontier_receipts
 use iso_fortran_env,only:real64,int64
 use mod_fmr_water_flux_trace_contract,only:fmr_water_flux_substep_trace_t
 use mod_b111_soil_n_mineral_owner
 use mod_b111_soil_n_reactive_owner
 use mod_soil_n_pool_state
 use mod_fmr_b111_mineral_route,only:consume_mineral_trace,aggregate_mineral_trace,mineral_daily_carrier_t
 use mod_fmr_b111_reactive_n_route,only:consume_reactive_n_trace
 use mod_b111_reactive_solute_substep,only:b111_reactive_solute_substep_forcing_t
 use mod_fmr_b111_matrix_solute_route,only:matrix_solute_state_t,matrix_solute_receipt_t,initialize_matrix_solute,MATRIX_OK
 use mod_fmr_b111_surface_solute_route,only:consume_accepted_surface_trace
 use mod_b111_surface_supply,only:surface_supply_t
 use mod_solute_mobile_salt_state,only:mobile_salt_state_t
 use mod_solute_compartment_state,only:solute_compartment_state_t
 implicit none
 type(fmr_water_flux_substep_trace_t)::t(1),bad(1),surface_trace(1)
 type(reactive_parameters_t)::p
 type(mineral_state_t)::m,m_direct
 type(reactive_state_t)::r,r_direct
 type(mineral_receipt_t)::mr,mr_direct
 type(reactive_receipt_t)::rr,rr_direct
 type(mineral_daily_carrier_t)::carrier
 type(soil_n_pool_state_t)::pools,ms,md,rs,rd,saved
 type(b111_reactive_solute_substep_forcing_t)::chemical
 type(matrix_solute_state_t)::s,saved_solute
 type(matrix_solute_receipt_t)::sr
 type(surface_supply_t)::supply
 type(mobile_salt_state_t)::mobile
 type(solute_compartment_state_t)::companion
 real(real64)::clock,water,clock2,water2
 real(real64),allocatable::water_profile(:)
 integer(int64)::revision,rev2
 integer::status
 ! Independent one-day source-free matrix water trajectory: 30 cm column;
 ! storage loss 0.3 cm = bottom outflow 0.2 cm + root uptake 0.1 cm.
 call parameters(p)
 call initialize_soil_n_pool_state(p%mineral%inventory,[10d0,20d0],5d0,40d0,.02d0,.03d0,pools,status)
 call require(status==0,'N pools')
 call initialize_mineral(p%mineral,9001_int64,0d0,.34d0,pools,m,status);call require(status==MINERAL_OK,'mineral initialize')
 call initialize_reactive(p,9002_int64,0d0,.34d0,pools,r,status);call require(status==MINERAL_OK,'reactive initialize')
 m_direct=m;r_direct=r
 t(1)%t0=0d0;t(1)%t1=1d0;t(1)%top_flux=0d0;t(1)%bottom_flux=-.2d0
 t(1)%water_start=spread(.34d0,1,4);t(1)%water_end=spread(.33d0,1,4)
 t(1)%root_sink=spread(.025d0,1,4);t(1)%net_node_source=-t(1)%root_sink
 allocate(t(1)%drainage_sink_by_level(0,4))
 call aggregate_mineral_trace(m,t,carrier,status);call require(status==MINERAL_OK,'daily carrier valid')
 call near(carrier%outflow,.002d0,'daily outflow m');call near(carrier%root_water,.001d0,'daily root m')
 call near(carrier%water_end,.33d0,'daily water content');call near(carrier%in_bottom,0d0,'no bottom input')
 write(*,'(a,3(1x,z16.16))')'MINERAL_CARRIER',transfer(carrier%outflow,0_int64),transfer(carrier%root_water,0_int64),transfer(carrier%water_end,0_int64)
 bad=t;bad(1)%net_node_source(1)=0d0
 call consume_mineral_trace(m,bad,mr);call require(mr%status/=MINERAL_OK,'bad mineral water receipt refusal')
 call m%snapshot(clock,water,ms,revision);call require(clock==0d0.and.revision==0,'mineral rollback clock');call same_pools(ms,pools,'mineral rollback pools')
 call consume_reactive_n_trace(r,bad,rr);call require(rr%status/=MINERAL_OK,'bad reactive water receipt refusal')
 call r%snapshot(clock,water,rs,revision);call require(clock==0d0.and.revision==0,'reactive rollback clock');call same_pools(rs,pools,'reactive rollback pools')
 call consume_mineral_trace(m,t,mr);call require(mr%status==MINERAL_OK,'mineral accepted trace')
 call advance_mineral_day(m_direct,0d0,1d0,.33d0,.002d0,0d0,0d0,.001d0,mr_direct);call require(mr_direct%status==MINERAL_OK,'mineral direct oracle')
 call m%snapshot(clock,water,ms,revision);call m_direct%snapshot(clock2,water2,md,rev2)
 call same_pools(ms,md,'mineral transport agrees with direct water rates');call near(mr%residual,0d0,'mineral mass balance')
 call require(clock==1d0.and.revision==1.and.rev2==1.and.mr%external_out>0d0,'mineral actual commit and outflow')
 write(*,'(a,4(1x,z16.16))')'MINERAL_MASS',transfer(ms%ammonium_n_kg_m2,0_int64),transfer(ms%nitrate_n_kg_m2,0_int64),transfer(mr%external_out,0_int64),transfer(mr%residual,0_int64)
 call consume_mineral_trace(m,t,mr);call require(mr%status/=MINERAL_OK,'mineral replay refusal');call m%snapshot(clock,water,saved,revision);call same_pools(ms,saved,'mineral replay atomic')
 call consume_reactive_n_trace(r,t,rr);call require(rr%status==MINERAL_OK.and.rr%reactions_executed,'reactive accepted trace')
 call advance_reactive_day(r_direct,0d0,1d0,.33d0,.002d0,0d0,0d0,.001d0,rr_direct);call require(rr_direct%status==MINERAL_OK,'reactive direct oracle')
 call r%snapshot(clock,water,rs,revision);call r_direct%snapshot(clock2,water2,rd,rev2)
 call same_pools(rs,rd,'reactive trajectory agrees with direct water rates');call near(rr%residual,0d0,'reactive mass balance')
 call require(clock==1d0.and.revision==1.and.rr%process%exchange%nh4_nitrified_kg_m2>0d0,'reactive actual commit and nitrification')
 write(*,'(a,4(1x,z16.16))')'REACTIVE_MASS',transfer(rs%ammonium_n_kg_m2,0_int64),transfer(rs%nitrate_n_kg_m2,0_int64),transfer(rr%process%exchange%nh4_nitrified_kg_m2,0_int64),transfer(rr%residual,0_int64)
 call consume_reactive_n_trace(r,t,rr);call require(rr%status/=MINERAL_OK,'reactive replay refusal');call r%snapshot(clock,water,saved,revision);call same_pools(rs,saved,'reactive replay atomic')
 ! Separate one-cell surface chemical companion: 0.05 cm net water and
 ! 0.0125 mg/cm2 concentration-weighted input, with no decay/root/bottom loss.
 chemical%dz_cm=[1d0];chemical%theta=[.3d0];chemical%bulk_density=[1.3d0];chemical%kf=[.2d0]
 chemical%temperature_c=[20d0];chemical%gampar=[.05d0];chemical%rtheta=[.3d0];chemical%bexp=[1d0];chemical%decpot=[0d0];chemical%fdepth=[1d0]
 chemical%face_distance_cm=[real(real64)::];chemical%face_left_weight=[real(real64)::];chemical%face_right_weight=[real(real64)::]
 chemical%theta_sat_left=[real(real64)::];chemical%dispersivity_cm=[real(real64)::]
 call initialize_matrix_solute(chemical,7001_int64,0d0,[.3d0],[.4d0],s,status);call require(status==MATRIX_OK,'surface solute initialize')
 surface_trace(1)%t0=0d0;surface_trace(1)%t1=.1d0;surface_trace(1)%top_flux=-.5d0;surface_trace(1)%bottom_flux=0d0
 surface_trace(1)%water_start=[.3d0];surface_trace(1)%water_end=[.35d0];surface_trace(1)%root_sink=[0d0];surface_trace(1)%net_node_source=[0d0]
 allocate(surface_trace(1)%drainage_sink_by_level(0,1));surface_trace(1)%converged_gross_sources_available=.true.
 surface_trace(1)%converged_rain_rate_cm_day=.25d0;surface_trace(1)%converged_irrigation_rate_cm_day=.25d0
 supply=surface_supply_t(777_int64,0_int64,0d0,.1d0,.25d0,.25d0,.125d0,.375d0)
 saved_solute=s;bad=surface_trace;bad(1)%converged_rain_rate_cm_day=.2d0
 call consume_accepted_surface_trace(s,bad,supply,sr);call require(sr%status/=MATRIX_OK.and.s%same_state(saved_solute),'foreign surface source rejection atomic')
 call consume_accepted_surface_trace(s,surface_trace,supply,sr);call require(sr%status==MATRIX_OK,'surface chemical accepted trace')
 call near(sr%external_in,.0125d0,'independent surface solute input');call near(sr%external_out,0d0,'surface no loss');call near(sr%residual,0d0,'surface chemical mass')
 call s%snapshot(clock,water_profile,mobile,companion,revision);call require(clock==.1d0.and.revision==1,'surface solute actual commit')
 write(*,'(a,4(1x,z16.16))')'SURFACE_SOLUTE_MASS',transfer(sr%external_in,0_int64),transfer(sr%mass_after,0_int64),transfer(sr%residual,0_int64),transfer(mobile%concentration_mg_cm3(1),0_int64)
 saved_solute=s;call consume_accepted_surface_trace(s,surface_trace,supply,sr);call require(sr%status/=MATRIX_OK.and.s%same_state(saved_solute),'surface replay refusal atomic')
 write(*,'(a)')'TRACE_FRONTIER_N_AND_SURFACE_RECEIPTS_PASS'
contains
 subroutine require(ok,label)
 logical,intent(in)::ok
 character(*),intent(in)::label
 if(.not.ok)then;print '(a)','FAIL '//label;stop 1;end if
 end subroutine
 subroutine near(a,b,label)
 real(real64),intent(in)::a,b
 character(*),intent(in)::label
 call require(abs(a-b)<=1d-12*max(1d0,abs(a),abs(b)),label)
 end subroutine
 subroutine same_pools(a,b,label)
 type(soil_n_pool_state_t),intent(in)::a,b
 character(*),intent(in)::label
 call require(all(abs(a%fom_kg_m3-b%fom_kg_m3)<=1d-12),label)
 call near(a%biomass_kg_m3,b%biomass_kg_m3,label);call near(a%humus_kg_m3,b%humus_kg_m3,label)
 call near(a%ammonium_n_kg_m2,b%ammonium_n_kg_m2,label);call near(a%nitrate_n_kg_m2,b%nitrate_n_kg_m2,label)
 end subroutine
 subroutine parameters(p)
   type(reactive_parameters_t),intent(out)::p
   p%mineral%dz_cm=[5d0,5d0,10d0,10d0];p%mineral%inventory%depth_m=.3d0
   p%mineral%inventory%nfrac_fom=[.015d0,.025d0]
   p%mineral%inventory%nfrac_biomass=.04d0;p%mineral%inventory%nfrac_humus=.02d0
   p%mineral%drybd=1300d0;p%mineral%sorption=.0002d0
   p%mineral%c_bottom=[.1d0,.2d0];p%mineral%c_lateral=[.3d0,.4d0]
   p%organic_reference%ratecon_fom=[.04d0,.015d0]
   p%organic_reference%asfa_fom_bio=[.2d0,.25d0];p%organic_reference%asfa_fom_hum=[.15d0,.1d0]
   p%organic_reference%ratecon_bio=.008d0;p%organic_reference%ratecon_hum=.0008d0
   p%organic_reference%asfa_bio=.3d0;p%organic_reference%asfa_hum=.2d0
   p%cfrac_fom=[.45d0,.45d0];p%cfrac_biomass=.45d0;p%cfrac_humus=.45d0;p%wfpscrit=.6d0
   p%environment%temperature_c=20d0;p%environment%temperature_reference_c=20d0
   p%environment%wfrac_sat=.423d0;p%environment%wfpscrit2=.5d0
   p%environment%cdissi_half_kg_m2=.1d0
   p%environment%nitrification_ref_per_day=.02d0;p%environment%denitrification_ref_per_day=.03d0
 end subroutine
end program
