program winter_overflow_driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_dynamic_top_boundary_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_b2_surface_phase_pool
 implicit none
 type(soil_water_parameter_set_t),target::g
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t)::hyd
 type(point_law_dynamic_top81_provider_t)::normal,spill,badbind
 type(soil_water_boundary_conditions_t)::bc
 type(soil_water_top_boundary_result_t)::adapter
 type(b110_dynamic_top_boundary_request_t)::r,shift
 type(b110_dynamic_top_boundary_result_t)::a,b,plus,minus,bad,linear
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::pool
 real(real64)::cof(24,1),ka,ks,dt,derivative,edge,up,epsilon,water_error
 integer::st,j
 logical::ready,enabled
 g%active_nodes=1;g%dz=[1d0];g%node_distance=[.5d0];g%z=[-.5d0]
 cof=0;cof(1,1)=.032d0;cof(2,1)=.423d0;cof(3,1)=.89265579844686371d0
 cof(4,1)=.0135d0;cof(5,1)=.365d0;cof(6,1)=1.455d0;cof(7,1)=1-1/cof(6,1)
 cof(8,1)=cof(4,1);cof(10,1)=cof(3,1);cof(11,1)=.999d0;cof(12,1)=.99d0*cof(3,1)
 cof(22,1)=-1d6;cof(23,1)=1d-12
 call initialize_b110_default_mvg_parameters(hp,cof)
 dt=900d0/86400
 call bind_b110_default_mvg_provider(hyd,hp,dt)
 call bind_point_law_dynamic_top81(normal,g,hp,hyd,.423d0,1,0d0,dt,2.3594066036740893d0, &
  0d0,0d0,0d0,0d0,0d0,.2d0,0d0,1d0,cof(3,1),st)
 call check(st==POINT81_OK,'default binding')
 call bind_point_law_dynamic_top81(spill,g,hp,hyd,.423d0,1,0d0,dt,2.3594066036740893d0, &
  0d0,0d0,0d0,0d0,0d0,.2d0,0d0,1d0,cof(3,1),st,instantaneous_overflow=.true.)
 call check(st==POINT81_OK,'explicit spill binding')
 call inspect_point_law_dynamic_top81(spill,ready,ka,ks,enabled)
 call check(ready.and.enabled,'explicit native mode bound')
 call normal%evaluate(52.068396781847753d0,.423d0,0d0,bc,adapter)
 call check(adapter%status==SW_TOP_BOUNDARY_UNAVAILABLE.and.adapter%route=='active-runoff-outside-profile','default refusal preserved')
 r%conductivity_mean_method=1;r%water_content_top=.423d0;r%step_duration_day=dt
 r%precipitation_rate_cm_per_day=2.3594066036740893d0;r%ponding_max_cm=.2d0
 r%fixed_top_node_conductivity_cm_per_day=cof(3,1);r%instantaneous_overflow=.true.
 r%pressure_head_top_cm=52.068396781847753d0
 call evaluate_b110_dynamic_top_boundary_points81(g,hp,r,a,ka,ks)
 call check(a%status==B110_DYN_TOP_AVAILABLE,'native hardcap')
 call check(a%surface_head_cm==r%ponding_max_cm.and.a%runoff_depth_cm>0,'hard cap positive integrated runoff')
 call check(a%surface_head_derivative_available.and.a%surface_head_dpressure_head_top==0,'head derivative exactly zero')
 water_error=a%candidate_ponding_depth_cm-r%previous_ponding_depth_cm- &
  (r%precipitation_rate_cm_per_day+a%actual_top_flux_cm_per_day)*dt+a%runoff_depth_cm
 call check(abs(water_error)<1d-13,'independent surface water identity')
 epsilon=1d-4;shift=r;shift%pressure_head_top_cm=r%pressure_head_top_cm+epsilon
 call evaluate_b110_dynamic_top_boundary_points81(g,hp,shift,plus,ka,ks)
 shift%pressure_head_top_cm=r%pressure_head_top_cm-epsilon
 call evaluate_b110_dynamic_top_boundary_points81(g,hp,shift,minus,ka,ks)
 derivative=(plus%actual_top_flux_cm_per_day-minus%actual_top_flux_cm_per_day)/(2*epsilon)
 call check(abs(derivative-a%surface_face_conductivity_cm_per_day/g%node_distance(1))<1d-8,'capped native flux Jacobian FD')
 call spill%evaluate(r%pressure_head_top_cm,.423d0,0d0,bc,adapter)
 call check(adapter%status==SW_TOP_BOUNDARY_AVAILABLE.and.adapter%actual_top_flux==a%actual_top_flux_cm_per_day,'typed production callback')
 call check(adapter%runoff_depth==a%runoff_depth_cm.and.adapter%surface_head_dpressure_head_top==0,'typed mass and derivative')
 up=(r%ponding_max_cm-r%precipitation_rate_cm_per_day*dt)/dt
 edge=r%ponding_max_cm+g%node_distance(1)*(up/a%surface_face_conductivity_cm_per_day+1)
 do j=-1,1
  shift=r;shift%pressure_head_top_cm=edge+j*epsilon
  call evaluate_b110_dynamic_top_boundary_points81(g,hp,shift,b,ka,ks)
  call check(b%status==B110_DYN_TOP_AVAILABLE.and.b%runoff_depth_cm>=0,'cap crossing admitted')
  call check(abs(b%candidate_ponding_depth_cm- &
   (shift%precipitation_rate_cm_per_day+b%actual_top_flux_cm_per_day)*dt+b%runoff_depth_cm)<1d-13,'crossing mass')
  if(j<0)call check(b%runoff_depth_cm==0.and.b%surface_head_cm<.2d0,'below cap reference branch')
  if(j>0)call check(b%surface_head_cm==.2d0.and.b%surface_head_dpressure_head_top==0,'above cap constraint')
 enddo
 shift=r;shift%instantaneous_overflow=.false.;shift%runoff_resistance_day=.01d0
 call evaluate_b110_dynamic_top_boundary_points81(g,hp,shift,linear,ka,ks)
 call check(linear%status==B110_DYN_TOP_AVAILABLE.and.linear%route=='ponded-head-linear-runoff','legacy linear law retained')
 shift=r;shift%runoff_resistance_day=.01d0
 call evaluate_b110_dynamic_top_boundary_points81(g,hp,shift,bad,ka,ks)
 call check(bad%status==B110_DYN_TOP_UNSUPPORTED,'conflicting spill/rate laws refused')
 shift=r;shift%step_duration_day=ieee_value(0d0,ieee_quiet_nan)
 call evaluate_b110_dynamic_top_boundary_points81(g,hp,shift,bad,ka,ks)
 call check(bad%status==B110_DYN_TOP_INVALID_INPUT,'invalid duration rejected')
 call evaluate_b110_dynamic_top_boundary_points81(g,hp,r,b,ka,ks)
 call check(a%actual_top_flux_cm_per_day==b%actual_top_flux_cm_per_day.and.a%runoff_depth_cm==b%runoff_depth_cm,'discarded retry exact')
 p%phase%available=.true.;p%phase%owner='native-PW31-instant-spill-proof'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50;p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000;p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%temperature=5;f%rain=r%precipitation_rate_cm_per_day*dt*10;f%rain_c=5
 f%exfiltration=a%actual_top_flux_cm_per_day*dt*10;f%soil_donor_c=5
 call trial_b2_surface_phase_pool(p,base,f,pool)
 call check(pool%produced,'actual PW31 overflow owner')
 call check(abs(pool%runoff-10*a%runoff_depth_cm)<1d-12.and.pool%pond_liquid==2,'boundary and PW31 integrated runoff match')
 call check(abs(pool%ledger%energy_column)<1d-7.and.abs(pool%ledger%water_column)<1d-12,'native E13 runoff material enthalpy')
 print *,'B2_NATIVE_INSTANT_POOL_OVERFLOW=PASS',a%runoff_depth_cm,pool%runoff,water_error,pool%ledger%energy_column
contains
 subroutine check(ok,label)
 logical,intent(in)::ok
 character(*),intent(in)::label
 if(.not.ok)then
  print *,'FAILED ',label,a%status,a%route,b%status,b%route,adapter%status,adapter%route
  error stop 1
 endif
 end subroutine
end program
