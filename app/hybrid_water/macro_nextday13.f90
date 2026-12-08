program macro_nextday13
 use,intrinsic::iso_fortran_env,only:int64,real64
 use mod_fmr_macropore_public_input08
 use mod_fmr_macropore_day_forcing11
 use mod_fmr_macropore_v5_input_mapping,only:mapped_v5_water_input_t,read_source_bound_v5_material
 use mod_swap_detailed_rain_file_adapter
 use mod_interception_source_window_runtime,only:initialize_interception_window
 use mod_rutter_source_window_processor,only:rutter_source_restart_t
 use mod_fmr_production_application_bootstrap
 use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t
 use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t,fmr_b110_physical_forcing_t
 use mod_transaction_reference,only:transaction_state_t
 use mod_kernel_transactions,only:kernel_committed_state_t
 use mod_fmr_runtime_core,only:fmr_logical_column_t,FMR_BACKEND_SERIALIZED_REFERENCE
 use mod_fmr_macropore_surface_restart_file
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:legacy_z=>z,legacy_distance=>disnod
 implicit none
 type(fmr_production_application_config_t)::config,normal
 type(fmr_production_application_bootstrap_t)::app
 type(fmr_serialized_column_result_t),allocatable::results(:)
 type(fmr_b110_physical_forcing_t)::forcing
 type(kernel_committed_state_t)::owner,origin
 type(fmr_logical_column_t)::column
 type(mapped_v5_water_input_t)::source_material
 type(swap_detailed_rain_series_t)::source_rain
 class(transaction_state_t),allocatable::view
 character(2048)::directory,input,output
 character(2048)::rain_paths(2)
 character(40)::mode,idword
 integer(int64)::material_id
 real(real64)::dt,t0,target,until,before,after,previous,total_in,total_out,next_time
 integer::s,j,outer_limit,copy_status
 logical::ok,checkpoint_written
 call get_command_argument(1,mode);call get_command_argument(2,directory)
 call get_command_argument(3,input);call get_command_argument(4,output)
 call get_command_argument(5,idword);read(idword,*,iostat=s)material_id
 call require(s==0,'source material identity')
 call prepare_public_macro_application08(trim(directory),material_id,config,s)
 call require(s==0,'source-based public configuration')
 normal=config
 column%column_id=PUBLIC08_COLUMN_ID;column%template_id=config%tiles(1)%template%template_id
 column%parameter_ref=1;column%state_handle=1;column%forcing_handle=1;column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
 call read_fmr_certified_macropore_surface_restart(trim(input),column,config%tiles(1)%template, &
  material_id,config%tiles(1)%parameters%macropore,owner,s,config%tiles(1)%parameters)
 call require(s==0,'unaltered own certified native import')
 call owner%current_time(t0,ok);call require(ok,'own accepted physical clock')
 call prepare_macro_day_forcing11(trim(directory),material_id,owner,forcing,until,s)
 if(trim(mode)=='old-refuse')then
  call require(s==DAY11_INCOMPLETE_OR_SLIVER.and..not.allocated(forcing%rutter),'old incomplete source has no forcing publication')
  call write_owner(trim(output),owner)
  print *,'DAY11_ORIGINAL_INCOMPLETE_REFUSAL_PASS';stop
 endif
 call require(s==DAY11_OK,'source-window continuation proposal')
 if(trim(mode)=='day')then
  call require(t0>=2d0.and.t0<3d0,'one selected original next day')
  call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,source_material,s)
  call require(s==0,'immutable source material for this process')
  rain_paths=[trim(directory)//'/sources/andelst_rain.998',trim(directory)//'/sources/andelst_rain.999']
  call read_swap_detailed_rain_files(rain_paths,source_material%values(1),source_material%values(1)+480d0, &
   source_rain,s,clock_origin_t1900=source_material%values(1))
  call require(s==SWAP_RAIN_FILE_OK,'immutable detailed rain for this process')
 endif
 call require(trim(mode)=='prefix'.or.trim(mode)=='wet'.or.trim(mode)=='wet-two'.or. &
  trim(mode)=='cold'.or.trim(mode)=='reject'.or.trim(mode)=='direct'.or.trim(mode)=='day','bounded selected public mode')
 call initialize_column_context(config%tiles(1)%parameters%dz)
 legacy_z=config%tiles(1)%parameters%z;legacy_distance(:size(legacy_z))=config%tiles(1)%parameters%node_distance
 if(trim(mode)=='reject')then
  config%tiles(1)%parameters%max_iterations=1;config%numerical%transaction%max_retries=0
 endif
 call configure_owner(config,owner,t0)
 call app%initialize(config,s,[owner]);call require(s==0.and.app%ready(),'existing production runtime from complete own state')
 call write_owner(trim(output)//'-initial.bin',owner)
 before=inventory(owner);previous=before;total_in=0d0;total_out=0d0
 if(trim(mode)=='reject')then
  origin=owner
  call app%run_standalone_with_forcing(t0,t0+.002d0,[forcing],results,s)
  call require(s/=0.and.allocated(results),'wet nonlinear negative control refuses')
  call require(size(results)==1,'one rejected wet column')
  call require(results(1)%solver_headcalc_calls>0.and..not.results(1)%committed,'actual rejected wet physical trial')
  print *,'DAY11_REJECTION_WORK',results(1)%solver_headcalc_calls,results(1)%solver_rejections
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'retained wet refusal origin')
  call write_owner(trim(output)//'-rejected.bin',owner)
  call require(owner%current_revision()==origin%current_revision().and.inventory(owner)==before,'exact retained wet origin')
  call app%close(s);call require(s==0,'close tightened runtime')
  config=normal;call configure_owner(config,owner,t0)
  call app%initialize(config,s,[owner]);call require(s==0,'normal-policy retry from complete retained owner')
 endif
 dt=.002d0
 if(trim(mode)=='wet-two'.or.trim(mode)=='cold'.or.trim(mode)=='reject'.or.trim(mode)=='direct')dt=.001d0
 target=min(until,t0+.002d0)
 if(trim(mode)=='prefix')target=until
 if(trim(mode)=='cold'.or.trim(mode)=='reject'.or.trim(mode)=='direct')target=min(until,t0+.001d0)
 if(trim(mode)=='cold')then
  call get_command_argument(6,idword)
  if(len_trim(idword)>0)then
   read(idword,*,iostat=s)target
   call require(s==0.and.target>t0.and.target<=until.and.target<=t0+.002d0,'explicit own continuation endpoint')
  endif
 endif
 outer_limit=500;checkpoint_written=.false.
 if(trim(mode)=='day')then
  target=real(floor(t0)+1,real64)
  outer_limit=ceiling((target-t0)/config%tiles(1)%parameters%min_step_duration)+1
 endif
 do j=1,outer_limit
  if(trim(mode)=='day'.and.t0==until)then
   call advance_cached_source(s)
   if(s/=DAY11_OK)then
    call write_owner(trim(output)//'-retained.bin',owner)
    print *,'NEXT13_SOURCE_REFUSAL',s,t0
   endif
   call require(s==DAY11_OK,'next actual source window proposal')
  endif
  next_time=min(target,until,t0+dt)
  ! Complete the declared endpoint under the incumbent64epsilon clock guard;
  ! never request a spurious sub-DTMIN solve after two rounded half steps.
  if(abs(min(target,until)-next_time)<=64d0*epsilon(1d0)*max(1d0,abs(target)))next_time=min(target,until)
  call app%run_standalone_with_forcing(t0,next_time,[forcing],results,s)
  if(allocated(results))then
   if(size(results)>0)print *,'NEXT13_STEP',j,t0,next_time,s,results(1)%solver_headcalc_calls, &
    results(1)%solver_rejections,results(1)%temporal_rejections,results(1)%mass_rejections,results(1)%mass%residual
  endif
  if(s/=0)then
   call app%copy_committed_for_crop(1,owner,copy_status)
   if(copy_status==0)call write_owner(trim(output)//'-retained.bin',owner)
   print *,'NEXT13_PHYSICAL_REFUSAL',s,copy_status,t0,next_time
  endif
  call require(s==0.and.allocated(results),'source window interval completed')
  call require(size(results)==1,'one source-bound tile')
  call require(results(1)%completed.and.results(1)%committed.and.results(1)%mass%complete,'complete committed water receipt')
  call require(abs(results(1)%mass%residual)<=1d-9,'unchanged interval mass gate')
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'own committed source-window state')
  after=inventory(owner)
  call require(abs(after-previous-results(1)%mass%storage_change)<=1d-10,'independent owned stock increment')
  total_in=total_in+results(1)%mass%total_in;total_out=total_out+results(1)%mass%total_out
  call require(abs(after-before-total_in+total_out)<=1d-9,'independent cumulative source-window water balance')
  t0=next_time;previous=after
  if(j==1)call write_owner(trim(output)//'-first.bin',owner)
  if(.not.checkpoint_written.and.t0>=2.5d0)then
   call write_owner(trim(output)//'-checkpoint.bin',owner);checkpoint_written=.true.
  endif
  if(t0==target)exit
 enddo
 call require(t0==target,'bounded selected source endpoint reached')
 call write_owner(trim(output),owner)
 call app%close(s);call require(s==0,'release source-window runtime')
 print *,'NEXT13_INVENTORY',t0,before,after,total_in,total_out,after-before-total_in+total_out
 print *,'SOURCE_BOUND_NEXT13_PASS',trim(mode),j
contains
 subroutine advance_cached_source(status)
  integer,intent(out)::status
  type(rutter_source_restart_t)::history
  real(real64)::finish,rate,amount,tolerance
  integer(int64)::window_id
  integer::local_status
  logical::available
  status=DAY11_INVALID
  if(floor(t0)/=2)return
  call owner%snapshot(view,available);if(.not.available)return
  select type(q=>view)
  class is(fmr_b110_physical_state_t)
   if(.not.allocated(q%rutter))return
   call q%rutter%export_restart(history,local_status);if(local_status/=0)return
  class default
   return
  end select
  if(history%source_progress%accepted_until/=t0)return
  tolerance=64d0*epsilon(1d0)*max(1d0,abs(t0),abs(history%source_progress%t1))
  if(abs(history%source_progress%t1-t0)>tolerance)return
  if(history%source_progress%id>=huge(0_int64))return
  window_id=history%source_progress%id+1
  call source_rain%segment(t0,3d0,finish,rate,local_status)
  if(local_status/=SWAP_RAIN_FILE_OK.or.finish<=t0)return
  amount=rate*(finish-t0)
  call initialize_interception_window(window_id,t0,finish,amount,forcing%rutter%source_window,local_status)
  if(local_status/=0)return
  forcing%boesten_evaporation%precipitation_rate_cm_per_day=rate
  until=finish;status=DAY11_OK
  print *,'NEXT13_SOURCE_WINDOW',rate,t0,finish
 end subroutine
 subroutine require(condition,message)
  logical,intent(in)::condition
  character(*),intent(in)::message
  if(.not.condition)then;print *,'PUBLIC_FAILURE ',message;error stop 1;endif
 end subroutine
 subroutine configure_owner(c,o,t)
  type(fmr_production_application_config_t),intent(inout)::c
  type(kernel_committed_state_t),intent(in)::o
  real(real64),intent(in)::t
  c%initial_time=t;call o%snapshot(view,ok);call require(ok,'compound import physical view')
  select type(q=>view)
  class is(fmr_b110_physical_state_t)
   c%tiles(1)%initial_state=q
  class default
   error stop 'unexpected public physical owner'
  end select
  ! Boesten is part of the complete compound subtype, not the sliced base view.
  block
   use mod_fmr_serialized_reference_backend,only:fmr_b110_boesten_macropore_state_t
   select type(q=>view)
   type is(fmr_b110_boesten_macropore_state_t)
    c%tiles(1)%initial_boesten_spev=q%boesten_evaporation%spev
    c%tiles(1)%initial_boesten_saev=q%boesten_evaporation%saev
    c%tiles(1)%initial_rutter_canopy_storage_cm=q%rutter%canopy_storage()
   class default
    error stop 'unexpected public compound subtype'
   end select
  end block
  deallocate(view)
 end subroutine
 subroutine write_owner(path,o)
  character(*),intent(in)::path
  type(kernel_committed_state_t),intent(in)::o
  call write_fmr_certified_macropore_surface_restart(path,column,normal%tiles(1)%template,material_id, &
   normal%tiles(1)%parameters%macropore,o,s)
  call require(s==0,'complete compound native publication')
 end subroutine
 real(real64)function inventory(o)result(stock)
  type(kernel_committed_state_t),intent(in)::o
  class(transaction_state_t),allocatable::q
  logical::found
  call o%snapshot(q,found);call require(found,'independent stock snapshot')
  select type(p=>q)
  class is(fmr_b110_physical_state_t)
   stock=sum(p%water_content*normal%tiles(1)%parameters%dz*normal%tiles(1)%parameters%macropore%matrix_area_fraction)+ &
    sum(p%macropore%water_domain_cp)+p%ponding_depth+p%rutter%canopy_storage()
  class default
   error stop 'unexpected inventory carrier'
  end select
 end function
end program macro_nextday13
