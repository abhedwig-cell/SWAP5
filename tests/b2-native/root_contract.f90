program root_contract
 use iso_fortran_env, only: real64
 use ieee_arithmetic
 use mod_b2_trial_root_sink_provider
 use mod_soil_water_solver_contract, only: hydraulic_evaluation_context_t
 use mod_root_water_uptake_process
 implicit none
 type(b2_trial_root_sink_provider_t),target :: provider
 type(root_water_uptake_parameters_t) :: p
 type(root_water_uptake_request_t) :: q
 type(root_water_uptake_flux_result_t) :: f
 type(root_water_uptake_diagnostics_t) :: d
 type(hydraulic_evaluation_context_t) :: context
 real(real64) :: h(2),theta(2),sink(2),saved(2)
 integer :: status
 p%active_nodes=2;p%hlim3h=-200d0;p%hlim3l=-800d0;p%hlim4=-8000d0
 p%adcrh=.5d0;p%adcrl=.1d0
 q%potential_transpiration=.5d0;q%rooted_nodes=2
 q%cumulative_root_fraction=[0d0,.25d0,1d0]
 call bind_b2_trial_root_sink_provider(provider,p,q,status)
 if(status/=0)error stop 'binding'
 context%root_sink=>provider
 h=-100d0;theta=.3d0
 call context%root_sink%evaluate(h,theta,sink)
 if(maxval(abs(sink-[.125d0,.375d0]))>1d-13)error stop 'unstressed demand'
 saved=sink
 ! Mutating caller config after binding must not alter provider configuration.
 q%cumulative_root_fraction=[0d0,.5d0,1d0]
 q%potential_transpiration=10d0
 h=[-4100d0,-9000d0]
 call context%root_sink%evaluate(h,theta,sink)
 if(maxval(abs(sink-[.0625d0,0d0]))>1d-13)error stop 'trial-head drought'
 call provider%trial(h,theta,f,d)
 if(d%status/=0.or.abs(f%actual_uptake_total-sum(sink))>1d-13)error stop 'single flux'
 h=-100d0
 call context%root_sink%evaluate(h,theta,sink)
 if(any(saved/=sink))error stop 'discard retry drift'
 theta(1)=ieee_value(0d0,ieee_quiet_nan)
 call provider%trial(h,theta,f,d)
 if(d%status/=ROOT_UPTAKE_INVALID_HYDRAULIC_VIEW)error stop 'nan accepted'
 theta=.3d0
 call provider%trial(h(:1),theta,f,d)
 if(d%status/=ROOT_UPTAKE_INVALID_HYDRAULIC_VIEW)error stop 'shape accepted'
 q%potential_transpiration=0d0;q%cumulative_root_fraction=[0d0,.5d0,.7d0]
 call bind_b2_trial_root_sink_provider(provider,p,q,status)
 if(status/=ROOT_UPTAKE_INVALID_REQUEST)error stop 'zero demand invalid CDF accepted'
 q%cumulative_root_fraction=[0d0,.5d0,1d0]
 call bind_b2_trial_root_sink_provider(provider,p,q,status)
 if(status/=0)error stop 'zero demand binding'
 call provider%evaluate(h,theta,sink)
 if(any(sink/=0d0))error stop 'zero demand sink'
 p%empirical_oxygen_enabled=.true.;p%hlim1=-10d0;p%hlim2u=-50d0;p%hlim2l=-100d0
 p%upper_layer_bottom_node=1;q%potential_transpiration=.5d0
 call bind_b2_trial_root_sink_provider(provider,p,q,status)
 if(status/=0)error stop 'oxygen binding'
 h=-10d0
 call provider%evaluate(h,theta,sink)
 if(any(sink/=0d0))error stop 'saturation oxygen'
 print '(a)','B2_ROOT_TRIAL_PROVIDER_CONTRACT=PASS'
end program
