program clock_case
 use,intrinsic::iso_fortran_env,only:int64,real64
 use mod_fmr_macropore_public_input08
 use mod_fmr_production_application_bootstrap,only:fmr_production_application_config_t
 use mod_fmr_runtime_core,only:fmr_logical_column_t,FMR_BACKEND_SERIALIZED_REFERENCE
 use mod_kernel_transactions,only:kernel_committed_state_t
 use mod_transaction_reference,only:transaction_state_t
 use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t
 use mod_fmr_macropore_surface_restart_file
 use mod_rutter_source_window_processor
 use mod_rutter_interception_process
 use mod_interception_source_window_runtime
 implicit none
 type(fmr_production_application_config_t)::config
 type(kernel_committed_state_t)::owner
 type(fmr_logical_column_t)::column
 class(transaction_state_t),allocatable::view
 type(interception_source_window_t)::next_window
 type(rutter_source_restart_t)::record
 type(rutter_interval_result_t)::result
 type(rutter_source_trial_t)::trial
 type(rutter_diagnostics_t)::diagnostics
 character(2048)::directory,input,output
 character(40)::word
 integer(int64)::material_id
 real(real64)::time
 integer::s
 logical::ok
 call get_command_argument(1,directory);call get_command_argument(2,input)
 call get_command_argument(3,output);call get_command_argument(4,word);read(word,*)material_id
 call prepare_public_macro_application08(trim(directory),material_id,config,s)
 call require(s==0,'source configuration')
 column%column_id=PUBLIC08_COLUMN_ID;column%template_id=config%tiles(1)%template%template_id
 column%parameter_ref=1;column%state_handle=1;column%forcing_handle=1;column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
 call read_fmr_certified_macropore_surface_restart(trim(input),column,config%tiles(1)%template,material_id, &
  config%tiles(1)%parameters%macropore,owner,s,config%tiles(1)%parameters)
 call require(s==0,'unaltered own PUBLIC08 native input')
 call owner%current_time(time,ok);call require(ok.and.time==.002d0,'exact original accepted clock')
 call owner%snapshot(view,ok);call require(ok,'complete original physical snapshot')
 select type(q=>view)
 class is(fmr_b110_physical_state_t)
  call q%rutter%export_restart(record,s);call require(s==0,'original canopy source history')
  call require(record%source_progress%accepted_until==time,'accepted source and physical clock equal')
  call require(record%source_progress%t1-time>64d0*epsilon(1d0),'source not complete at actual clock')
  call initialize_interception_window(material_id+1, time,.004d0,0d0,next_window,s)
  call require(s==0,'next declared source window')
  call prepare_rutter_source_trial(next_window,q%rutter,.004d0,config%tiles(1)%base_forcing%rutter%process, &
   result,trial,diagnostics,s)
  call require(s==RUTTER_WINDOW_REJECTED,'actual incumbent transition refuses incomplete prior source')
  print *,'ORIGINAL_WINDOW_CLOCK_REFUSAL_PASS',time,record%source_progress%t1,s
 class default
  error stop 'unexpected complete native physical carrier'
 end select
 call write_fmr_certified_macropore_surface_restart(trim(output),column,config%tiles(1)%template,material_id, &
  config%tiles(1)%parameters%macropore,owner,s)
 call require(s==0,'original complete owner retained')
contains
 subroutine require(condition,message)
  logical,intent(in)::condition
  character(*),intent(in)::message
  if(.not.condition)then;print *,'CLOCK_FAILURE ',message;error stop 1;endif
 end subroutine
end program
