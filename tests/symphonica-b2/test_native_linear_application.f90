program test_native_linear_application
 use iso_fortran_env, only: real64,int64
 use mod_rutter_interception_process
 use mod_rutter_source_window_processor
 use mod_interception_source_window_runtime
 use mod_fmr_rutter_source_window_application
 use mod_b110_dynamic_top_boundary_provider, only: b110_dynamic_top_boundary_request_t
 use mod_crop_root_uptake_input_contract, only: crop_root_uptake_input_t
 use mod_root_water_uptake_process
 use mod_process_hydraulic_view, only: process_hydraulic_view_t
 implicit none
 real(real64),parameter::tol=1.e-12_real64
 type(interception_source_window_t)::w
 type(rutter_source_state_t)::st
 type(rutter_source_trial_t)::trial
 type(rutter_interval_input_t)::f
 type(rutter_interval_result_t)::res
 type(b110_dynamic_top_boundary_request_t)::top,btop
 type(crop_root_uptake_input_t)::root,broot
 type(fmr_rutter_source_application_diagnostics_t)::diag
 type(root_water_uptake_parameters_t)::params
 type(root_water_uptake_request_t)::req
 type(root_water_uptake_flux_result_t)::flux
 type(root_water_uptake_diagnostics_t)::rd
 type(process_hydraulic_view_t)::hyd
 real(real64)::wet,ptra,actual_wet,actual_dry
 integer::status
 call initialize_interception_window(1_int64,0.0_real64,1.0_real64,0.0_real64,w,status)
 if(status/=0)error stop 'window'
 call initialize_rutter_source_state(w,0.03_real64,st,status)
 if(status/=0)error stop 'state'
 f%wetness_law=RUTTER_WETNESS_LINEAR_STORAGE
 f%canopy_storage_capacity_cm=0.06_real64
 f%interception_evaporation_capacity_cm_per_day=0.06_real64
 f%potential_transpiration_dry_cm_per_day=0.4_real64
 f%potential_transpiration_wet_cm_per_day=0.1_real64
 f%vegetation_cover_fraction=1.0_real64
 top%step_duration_day=1.0_real64
 top%precipitation_rate_cm_per_day=9.0_real64
 root%crop_emerged=.true.
 root%rooted_nodes=2
 root%cumulative_root_fraction=[0.0_real64,0.5_real64,1.0_real64]
 call fmr_prepare_rutter_source_window_application(w,st,1.0_real64,f,top,root,2,res,trial,btop,broot,diag)
 if(.not.diag%result_produced)error stop 'application binding'
 wet=0.5_real64*(1-exp(-1.0_real64))
 ptra=0.4_real64-0.3_real64*wet
 if(abs(broot%potential_transpiration-ptra)>tol)error stop 'root potential'
 if(abs(btop%precipitation_rate_cm_per_day)>tol)error stop 'net rain'
 if(abs(st%canopy_storage()-0.03_real64)>tol)error stop 'uncommitted canopy'
 params%active_nodes=2
 params%hlim3l=-100.0_real64
 params%hlim3h=-100.0_real64
 params%hlim4=-1000.0_real64
 params%adcrl=0.0_real64
 params%adcrh=1.0_real64
 req%potential_transpiration=broot%potential_transpiration
 req%rooted_nodes=broot%rooted_nodes
 req%cumulative_root_fraction=broot%cumulative_root_fraction
 hyd%active_nodes=2
 hyd%pressure_head=[-50.0_real64,-50.0_real64]
 call evaluate_macro_feddes_drought_uptake(params,hyd,req,flux,rd)
 if(rd%status/=ROOT_UPTAKE_OK)error stop 'wet Feddes'
 actual_wet=flux%actual_uptake_total
 if(abs(actual_wet-ptra)>tol)error stop 'unstressed uptake'
 hyd%pressure_head=[-50.0_real64,-550.0_real64]
 call evaluate_macro_feddes_drought_uptake(params,hyd,req,flux,rd)
 if(rd%status/=ROOT_UPTAKE_OK)error stop 'dry Feddes'
 actual_dry=flux%actual_uptake_total
 if(abs(actual_dry-0.75_real64*ptra)>tol)error stop 'stressed uptake'
 if(abs(sum(flux%root_extraction_sink)-actual_dry)>tol)error stop 'sink ledger'
 print '(a,f12.8,a,f12.8,a,f12.8)','PTRA=',ptra,' unstressed=',actual_wet,' stressed=',actual_dry
 print '(a)','PASS native application binding and Feddes sink (no coupled solver/energy claim)'
end program
