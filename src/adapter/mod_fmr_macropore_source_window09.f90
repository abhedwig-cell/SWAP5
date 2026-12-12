! Source-window composition only. Committed stocks/history are read-only.
module mod_fmr_macropore_source_window09
 use,intrinsic::iso_fortran_env,only:int64,real64
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_macropore_public_input08
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_production_application_bootstrap,only:fmr_production_application_config_t
 use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_forcing_t,fmr_b110_physical_state_t
 use mod_kernel_transactions,only:kernel_committed_state_t
 use mod_transaction_reference,only:transaction_state_t
 use mod_rutter_source_window_processor,only:rutter_source_restart_t
 use mod_interception_source_window_runtime,only:initialize_interception_window
 use mod_swap_detailed_rain_file_adapter
 implicit none
 private
 integer,parameter,public::WINDOW09_OK=0,WINDOW09_INVALID=1,WINDOW09_INCOMPLETE_OR_SLIVER=2
 public::prepare_macro_source_window09
contains
 subroutine prepare_macro_source_window09(directory,material_id,owner,forcing,until,status)
  character(*),intent(in)::directory
  integer(int64),intent(in)::material_id
  type(kernel_committed_state_t),intent(in)::owner
  type(fmr_b110_physical_forcing_t),intent(out)::forcing
  real(real64),intent(out)::until
  integer,intent(out)::status
  type(fmr_production_application_config_t)::config
  type(mapped_v5_water_input_t)::m
  type(fmr_b110_physical_forcing_t)::f
  type(rutter_source_restart_t)::history
  type(swap_detailed_rain_series_t)::rain
  class(transaction_state_t),allocatable::view
  character(2048)::paths(2)
  real(real64)::time,start,finish,rate,amount,segment_end,tol
  integer(int64)::window_id
  integer::s
  logical::ok,new_window
  forcing=fmr_b110_physical_forcing_t();until=0d0;status=WINDOW09_INVALID
  if(.not.owner%ready().or.owner%current_lineage_id()/=PUBLIC08_COLUMN_ID)return
  call owner%current_time(time,ok);if(.not.ok)return
  if(.not.ieee_is_finite(time).or.time<.002d0.or.time>=1d0)return
  call prepare_public_macro_application08(directory,material_id,config,s);if(s/=0)return
  call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,m,s);if(s/=0)return
  call owner%snapshot(view,ok);if(.not.ok)return
  select type(q=>view)
  class is(fmr_b110_physical_state_t)
   if(q%active_nodes/=112.or..not.allocated(q%rutter).or..not.allocated(q%macropore))return
   call q%rutter%export_restart(history,s);if(s/=0)return
  class default
   return
  end select
  if(history%source_progress%accepted_until/=time)return
  tol=64d0*epsilon(1d0)*max(1d0,abs(time),abs(history%source_progress%t1))
  new_window=abs(history%source_progress%t1-time)<=tol
  if(new_window)then
   if(history%source_progress%id>=huge(0_int64))return
   window_id=history%source_progress%id+1;start=time;finish=1d0
  else
   status=WINDOW09_INCOMPLETE_OR_SLIVER
   if(history%source_progress%t1-time<config%tiles(1)%parameters%min_step_duration)return
   window_id=history%source_progress%id;start=history%source_progress%t0;finish=history%source_progress%t1
   if(start>time.or.finish>1d0)return
  endif
  paths=[trim(directory)//'/sources/andelst_rain.998',trim(directory)//'/sources/andelst_rain.999']
  call read_swap_detailed_rain_files(paths,m%values(1),m%values(1)+480d0,rain,s,clock_origin_t1900=m%values(1))
  if(s/=SWAP_RAIN_FILE_OK)return
  call rain%segment(start,finish,segment_end,rate,s);if(s/=SWAP_RAIN_FILE_OK)return
  if(new_window)then
   finish=segment_end;amount=rate*(finish-start)
  else
   if(segment_end/=finish)return
   amount=rate*(finish-start)
   if(amount/=history%source_progress%aggregate)return
  endif
  if(finish<=time)return
  f=config%tiles(1)%base_forcing
  call initialize_interception_window(window_id,start,finish,amount,f%rutter%source_window,s);if(s/=0)return
  f%boesten_evaporation%precipitation_rate_cm_per_day=rate
  forcing=f;until=finish;status=WINDOW09_OK
 end subroutine
end module
