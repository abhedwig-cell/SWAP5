! File-project host for the existing FMR production application. One planned day.
program macro_biology_season14
 use,intrinsic::iso_fortran_env,only:int64,real64
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_macro_biology14_application
 use mod_crop_prescribed_fixed_calendar,only:prescribed_fixed_day_view_t
 use mod_swap_daily_weather_file_adapter,only:swap_daily_weather_record_t
 use mod_fmr_wofost_accepted_window_lineage
 use mod_rutter_source_window_processor,only:rutter_source_state_t
 use mod_fmr_project_sources
 use mod_fmr_macropore_public_input08,only:PUBLIC08_COLUMN_ID
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_production_application_bootstrap
 use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t
 use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t,fmr_b110_physical_forcing_t,fmr_b110_boesten_macropore_state_t
 use mod_transaction_reference,only:transaction_state_t
 use mod_kernel_transactions,only:kernel_committed_state_t,kernel_result_t,kernel_checkpoint_t
 use mod_fmr_runtime_core,only:fmr_logical_column_t,FMR_BACKEND_SERIALIZED_REFERENCE
 use mod_fmr_macropore_surface_restart_file
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:legacy_z=>z,legacy_distance=>disnod
 implicit none
 type(fmr_project_sources_t)::sources
 type(fmr_production_application_config_t)::config,prepared13
 type(fmr_production_application_bootstrap_t)::app
 type(fmr_serialized_column_result_t),allocatable::results(:)
 type(fmr_b110_physical_forcing_t)::forcing
 type(mapped_v5_water_input_t)::material
 type(kernel_committed_state_t)::owner
 type(kernel_result_t)::event
 type(fmr_logical_column_t)::column
 class(transaction_state_t),allocatable::view
 character(2048)::directory,input,output
 character(64)::word
 integer(int64)::material_id
 real(real64)::t0,start,target,until,next_time,dt,previous,before,after,ins,outs
 real(real64)::stocks0(4),stocks1(4),previous_stocks(4),components(10),part(10),max_child_residual
 integer::s,j,limit,copy_status
 logical::ok
 type(biology14_parameters_t)::biology_parameters
 type(biology14_t)::biology,biology_origin,biology_candidate
 type(prescribed_fixed_day_view_t)::biology_view
 type(swap_daily_weather_record_t)::biology_weather
 type(kernel_committed_state_t)::day_origin
 type(kernel_checkpoint_t)::day_checkpoint,interval_checkpoint
 type(fmr_wofost_accepted_window_t)::crop_window
 type(fmr_wofost_trial_contribution_t)::crop_trial
 type(fmr_wofost_accepted_interval_certificate_t)::crop_certificate
 character(2048)::biology_input
 character(64)::diagnostic
 type(rutter_source_state_t)::initial_canopy14
 real(real64)::root_amount14,potential_amount14,new_capacity14,initial_export14
 real(real64)::caller_step14
 real(real64)::source_anchor14
 integer(int64)::source_tick14
 integer::biology_status14
 call get_command_argument(1,directory);call get_command_argument(2,input);call get_command_argument(3,output)
 call get_command_argument(4,word);read(word,*,iostat=s)material_id;call require(s==0,'material identity')
 call get_command_argument(5,word);read(word,*,iostat=s)target;call require(s==0,'planned job endpoint')
 call normalized_constructor13()
 call sources%initialize(trim(directory),material_id,config,s,prepared13,material)
 call require(s==0,'complete normalized source calendar and constructor')
 call load_biology14(trim(directory),material,biology_parameters)
 call get_command_argument(6,biology_input);call get_command_argument(7,diagnostic)
 call get_command_argument(8,word);read(word,*,iostat=s)caller_step14
 call require(s==0.and.ieee_is_finite(caller_step14),'explicit fixed caller step')
 call require(caller_step14>=config%tiles(1)%parameters%min_step_duration.and. &
  caller_step14<=material%values(3),'caller step within unchanged material and kernel limits')
 if(trim(diagnostic)=='reject-solver')then
  config%tiles(1)%parameters%max_iterations=1
  config%numerical%transaction%max_retries=0
 endif
 column%column_id=PUBLIC08_COLUMN_ID;column%template_id=config%tiles(1)%template%template_id
 column%parameter_ref=1;column%state_handle=1;column%forcing_handle=1;column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
 if(trim(input)=='-')then
  t0=0d0
 else
  call read_fmr_certified_macropore_surface_restart(trim(input),column,config%tiles(1)%template, &
   material_id,config%tiles(1)%parameters%macropore,owner,s,config%tiles(1)%parameters)
  call require(s==0,'complete own native import')
  call owner%current_time(t0,ok);call require(ok,'accepted input clock')
  call bind_initial_owner()
 endif
 call require(t0==anint(t0).and.target==t0+1d0.and.target<=sources%last_day(),'one predeclared original day')
 if(trim(input)=='-')then
  call require(trim(biology_input)=='-','joint initial soil/crop pair')
  call initialize_biology14(biology_parameters,t0,biology)
 else
  call read_biology14(trim(biology_input),biology_parameters,t0,biology)
 endif
 biology_origin=biology
 call view_biology14(biology_parameters,biology,t0,biology_view)
 call record14(trim(directory),material,t0,biology_weather)

 call initialize_column_context(config%tiles(1)%parameters%dz)
 legacy_z=config%tiles(1)%parameters%z;legacy_distance(:size(legacy_z))=config%tiles(1)%parameters%node_distance
 if(trim(input)=='-')then
  call config%tiles(1)%initial_state%rutter%capacity_candidate(biology_view%forcing%canopy_capacity_cm, &
   initial_canopy14,initial_export14,s)
  call require(s==0.and.initial_export14==0d0,'fresh biological canopy initialization without unaccounted water')
  config%tiles(1)%initial_state%rutter=initial_canopy14
  call app%initialize(config,s)
 else
  call app%initialize(config,s,[owner])
 endif
 call require(s==0.and.app%ready(),'existing production application')
 call app%copy_committed_for_crop(1,owner,s);call require(s==0,'actual initial owner')
 day_origin=owner
 call owner%capture_checkpoint(day_checkpoint,ok);call require(ok,'complete daily physical checkpoint')
 call open_wofost_accepted_window(day_checkpoint,target,crop_window,s)
 call require(s==0,'actual biological accepted root window')
 call write_biology14(trim(output)//'-crop-initial.bin',biology_parameters,biology)
 call report_biology14(biology_parameters,biology,'INITIAL')
 call publish(trim(output)//'-initial.bin');call inventory(stocks0)
 before=sum(stocks0);previous=before;previous_stocks=stocks0;components=0d0;max_child_residual=0d0
 ins=0d0;outs=0d0;start=t0;dt=caller_step14
 call sources%propose(owner,forcing,until,s,biology_view);call require(s==0,'actual mutable biological source proposal')
 call report_forcing13()
 source_anchor14=t0;source_tick14=0_int64
 limit=ceiling((target-t0)/config%tiles(1)%parameters%min_step_duration)+1
 do j=1,limit
  if(t0==until)then
   call sources%propose(owner,forcing,until,s,biology_view);call require(s==0,'next original source window')
   call report_forcing13()
   source_anchor14=t0;source_tick14=0_int64
  endif
  if(biology%mode==1)then
   ! An indexed grid limits clock error independently of the number of steps.
   ! Repeated addition left a 5.8e-12 day fragment before an authentic rain
   ! boundary at day304.642. Keep the existing snap and all kernel gates.
   source_tick14=source_tick14+1_int64
   next_time=min(target,until,source_anchor14+real(source_tick14,real64)*dt)
  else
   ! Preserve the complete qualified TSUM caller sequence literally.
   next_time=min(target,until,t0+dt)
  endif
  if(abs(min(target,until)-next_time)<=64d0*epsilon(1d0)*max(1d0,abs(target)))next_time=min(target,until)
  call require(next_time>t0,'positive planned source interval')
  call owner%capture_checkpoint(interval_checkpoint,ok);call require(ok,'real biological interval origin')
  call begin_wofost_trial_contribution(interval_checkpoint,next_time,crop_trial,s)
  call require(s==0,'real biological interval contribution')
  call app%run_standalone_with_forcing(t0,next_time,[forcing],results,s)
  if(allocated(results))then
   if(size(results)>0)print *,'PROJECT_INTERVAL',j,t0,next_time,s,results(1)%solver_headcalc_calls, &
    results(1)%solver_rejections,results(1)%temporal_rejections,results(1)%mass_rejections,results(1)%mass%residual
  endif
  if(s/=0)call rollback14('actual hydraulic refusal')
  call require(s==0.and.allocated(results),'accepted complete interval')
  call require(size(results)==1,'one project tile')
  call require(results(1)%completed.and.results(1)%committed.and.results(1)%mass%complete,'complete committed receipt')
  call require(abs(results(1)%mass%residual)<=1d-9,'unchanged interval mass gate')
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'owned accepted state')
  call inventory(stocks1);after=sum(stocks1)
  root_amount14=0d0;potential_amount14=0d0
  call component_inventory(part)
  call accumulate_wofost_trial_process_rate(crop_trial,t0,next_time,root_amount14/(next_time-t0), &
   potential_amount14/(next_time-t0),s)
  call require(s==0,'actual accepted macro root demand and uptake')
  call prevalidate_wofost_trial_admission(crop_window,crop_trial,s)
  call require(s==0,'prevalidate real accepted biological interval')
  call certify_fkt_accepted_interval(interval_checkpoint,owner,crop_certificate,s)
  call require(s==0,'FKT physical commit certificate for crop')
  call admit_wofost_accepted_trial(crop_window,crop_certificate,crop_trial,s)
  call require(s==0,'admit only actual accepted crop water integrals')
  call require(maxval(abs(part(1:2)-(stocks1(1:2)-previous_stocks(1:2))))<=1d-10,'trace matches authoritative component changes')
  components=components+part;previous_stocks=stocks1
  call require(abs(after-previous-results(1)%mass%storage_change)<=1d-10,'independent owned stock increment')
  ins=ins+results(1)%mass%total_in;outs=outs+results(1)%mass%total_out
  call require(abs(after-before-ins+outs)<=1d-9,'complete independent daily balance')
  previous=after;t0=next_time
  if(t0==target)exit
 enddo
 call require(t0==target,'whole planned day completed')
 call complete_biology14(biology_parameters,biology,biology_weather,crop_window,target,biology_candidate, &
  biology_status14,trim(diagnostic)=='reject-crop')
 if(biology_status14/=0)call rollback14('actual biological event refusal')
 biology=biology_candidate
 ! A change of canopy capacity is an existing certified water endpoint event.
 call view_biology14(biology_parameters,biology,target,biology_view)
 new_capacity14=biology_view%forcing%canopy_capacity_cm
 call app%run_canopy_capacity_event(1,new_capacity14,target,event,s)
 if(s/=0)call rollback14('biological canopy endpoint refusal')
 call require(event%completed.and.event%mass%complete,'certified daily crop canopy endpoint')
 call app%copy_committed_for_crop(1,owner,s);call require(s==0,'joint postcrop physical owner')
 call inventory(stocks1);after=sum(stocks1)
 call require(abs(after-previous-event%mass%storage_change)<=1d-10,'independent biological canopy endpoint export')
 ins=ins+event%mass%total_in;outs=outs+event%mass%total_out
 print *,'BIOLOGY14_CANOPY_EVENT',target,event%mass%total_in,event%mass%total_out
 call write_biology14(trim(output)//'-crop.bin',biology_parameters,biology)
 call report_biology14(biology_parameters,biology,'ACCEPTED')
 call require(abs(after-before-ins+outs)<=1d-9,'complete day and endpoint balance')
 call require(maxval(abs(components(1:2)-(stocks1(1:2)-stocks0(1:2))))<=1d-9,'complete component inventories')
 call require(abs(components(1)-components(3)-sum(components(5:7)))<=1d-9,'complete matrix balance')
 call require(abs(components(2)-components(4)-components(8)+sum(components(9:10)))<=1d-9,'complete macro balance')
 call require(abs(components(3)+components(4))<=1d-9,'complete opposite internal transfers')
 call publish(trim(output));call app%close(s);call require(s==0,'release existing production runtime')
 print *,'PROJECT_INVENTORY',start,target,stocks0,stocks1,ins,outs,after-before-ins+outs
 print *,'PROJECT_COMPONENTS',start,target,components,max_child_residual
 print *,'PROJECT_DAY_COMPLETE',target,j
contains
 subroutine rollback14(message)
  character(*),intent(in)::message
  integer::close_status
  ! Explicit close and reconstruction from the complete enclosing day origin.
  ! No rejected joint state or trial ledger is published as accepted.
  call app%close(close_status)
  owner=day_origin;biology=biology_origin
  call publish(trim(output)//'-retained.bin')
  call write_biology14(trim(output)//'-crop-retained.bin',biology_parameters,biology)
  print *,'BIOLOGY14_ROLLBACK',biology%day,trim(message)
  error stop 14
 end subroutine
 subroutine report_forcing13()
  print *,'NORMALIZED13_FORCING',t0,forcing%substep_root%request%rooted_nodes, &
   forcing%rutter%process%vegetation_cover_fraction,forcing%rutter%process%canopy_storage_capacity_cm, &
   forcing%substep_root%request%potential_transpiration
  if(allocated(forcing%substep_root%request%cumulative_root_fraction))then
   print *,'NORMALIZED13_CDF',t0,forcing%substep_root%request%cumulative_root_fraction
  else
   print *,'NORMALIZED13_CDF',t0
  endif
 end subroutine
 subroutine normalized_constructor13()
  use mod_fmr_macropore_public_input08,only:compose_mapped_macro_application08
  use mod_fmr_macropore_v5_forcing_mapping
  type(mapped_v5_first_forcing_t)::first13
  integer(int64)::header13(2)
  real(real64),allocatable::controls13(:)
  character(2048)::rains13(2)
  integer::unit13,bytes13
  call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,material,s,allow_dimensioned=.true.)
  call require(s==0,'immutable normalized material')
  rains13=[trim(directory)//'/sources/andelst_rain.998',trim(directory)//'/sources/andelst_rain.999']
  call map_source_bound_v5_first_forcing(trim(directory)//'/forcing.bin', &
   trim(directory)//'/sources/andelst_meteo.998',rains13,material,first13,s)
  call require(s==0.and.first13%ready,'normalized real first crop and forcing')
  call require(mapping_packet_integrity(trim(directory)//'/controls09.bin'),'normalized source controls integrity')
  open(newunit=unit13,file=trim(directory)//'/controls09.bin',access='stream',form='unformatted',status='old')
  inquire(unit=unit13,size=bytes13)
  call require(bytes13==20+8*(11+maxval(material%layer)),'complete normalized controls shape')
  allocate(controls13((bytes13-20)/8));read(unit13,iostat=s)header13,controls13;close(unit13)
  call require(s==0.and.all(header13==[50901_int64,material_id]),'normalized source controls binding')
  call compose_mapped_macro_application08(material,first13,controls13,material_id,prepared13,s)
  call require(s==0,'existing normalized production constructor')
 end subroutine
 subroutine component_inventory(amounts)
  real(real64),intent(out)::amounts(10)
  real(real64)::elapsed,h,c(10),covered,mr,wr
  integer::i,n,k
  call require(allocated(results(1)%accepted_water_flux_substeps),'accepted physical component flux receipt')
  elapsed=t0;amounts=0d0;n=size(config%tiles(1)%parameters%dz)
  call require(size(results(1)%accepted_water_flux_substeps)>0,'nonempty accepted receipt')
  do i=1,size(results(1)%accepted_water_flux_substeps)
   associate(a=>results(1)%accepted_water_flux_substeps(i))
    call require(a%t0==elapsed.and.a%t1>a%t0,'accepted physical chronology');elapsed=a%t1;h=a%t1-a%t0
    call require(a%macropore_surface_receipt_available,'complete macro physical fluxes')
    call require(allocated(a%matrix_area_fraction).and.allocated(a%water_start).and.allocated(a%water_end), &
      'complete matrix physical stocks')
    call require(allocated(a%macropore_water_start).and.allocated(a%macropore_water_end).and. &
      allocated(a%macropore_matrix_exchange).and.allocated(a%macropore_matrix_exchange_domain), &
      'complete macro physical stocks and exchange')
    call require(allocated(a%covered_top_input_domain_cm).and.allocated(a%macropore_vertical_face_rate).and. &
      allocated(a%macropore_external_outflow_rate).and.allocated(a%subsurface_source).and. &
      allocated(a%root_sink).and.allocated(a%drainage_sink),'complete accepted component rates')
    if(i==1)then
     call require(abs(sum(config%tiles(1)%parameters%dz*a%matrix_area_fraction*a%water_start)-previous_stocks(1))<=1d-10, &
       'trace starts at authoritative matrix stock')
     call require(abs(sum(a%macropore_water_start)-previous_stocks(2))<=1d-10,'trace starts at authoritative macro stock')
    endif
    if(i>1)then
     call require(all(a%water_start==results(1)%accepted_water_flux_substeps(i-1)%water_end), &
       'matrix physical trace continuity')
     call require(all(a%macropore_water_start==results(1)%accepted_water_flux_substeps(i-1)%macropore_water_end), &
       'macro physical trace continuity')
    endif
    covered=sum(a%covered_top_input_domain_cm);k=a%macropore_top_node
    c(1)=sum(config%tiles(1)%parameters%dz*a%matrix_area_fraction*(a%water_end-a%water_start))
    c(2)=sum(a%macropore_water_end-a%macropore_water_start)
    c(3)=h*sum(a%macropore_matrix_exchange)
    c(4)=-h*sum(a%macropore_matrix_exchange_domain)+covered
    c(5)=-h*a%top_flux;c(6)=h*a%bottom_flux
    c(7)=h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)
    call require(all(a%root_sink>=0d0),'nonnegative actual coupled seasonal roots')
    call require(all(a%root_sink(forcing%substep_root%request%rooted_nodes+1:)==0d0), &
     'no seasonal uptake outside actual source root support')
    if(a%substep_root_available)then
     call require(abs(a%root_potential_cm_day-sum(a%root_sink)-a%root_drought_reduction_cm_day- &
      a%root_oxygen_reduction_cm_day)*h<=1d-12,'actual accepted seasonal root budget')
    endif
    root_amount14=root_amount14+h*sum(a%root_sink)
    potential_amount14=potential_amount14+h*a%root_potential_cm_day
    print *,'NORMALIZED13_ROOT',a%t0,a%t1,h*sum(a%root_sink), &
     h*a%root_potential_cm_day,h*a%root_drought_reduction_cm_day,h*a%root_oxygen_reduction_cm_day
    c(8)=h*sum(a%macropore_vertical_face_rate(:,k))-covered
    c(9)=h*sum(a%macropore_vertical_face_rate(:,n+1));c(10)=h*sum(a%macropore_external_outflow_rate)
    call require(all(ieee_is_finite(c)),'finite component receipt')
    mr=c(1)-c(3)-sum(c(5:7));wr=c(2)-c(4)-c(8)+sum(c(9:10))
    call require(max(abs(mr),abs(wr),abs(c(3)+c(4)))<=1d-10,'independent child component balances')
    max_child_residual=max(max_child_residual,abs(mr),abs(wr));amounts=amounts+c
   end associate
  enddo
  call require(elapsed==next_time,'complete accepted component chronology')
 end subroutine
 subroutine require(condition,message)
  logical,intent(in)::condition
  character(*),intent(in)::message
  if(.not.condition)then;print *,'PROJECT_REFUSAL ',message;error stop 1;endif
 end subroutine
 subroutine bind_initial_owner()
  config%initial_time=t0;call owner%snapshot(view,ok);call require(ok,'imported full physical view')
  select type(q=>view)
  type is(fmr_b110_boesten_macropore_state_t)
   config%tiles(1)%initial_state=q%fmr_b110_physical_state_t
   config%tiles(1)%initial_boesten_spev=q%boesten_evaporation%spev
   config%tiles(1)%initial_boesten_saev=q%boesten_evaporation%saev
   config%tiles(1)%initial_rutter_canopy_storage_cm=q%rutter%canopy_storage()
  class default
   error stop 'unexpected complete project carrier'
  end select
  deallocate(view)
 end subroutine
 subroutine publish(path)
  character(*),intent(in)::path
  integer::write_status
  call write_fmr_certified_macropore_surface_restart(path,column,config%tiles(1)%template,material_id, &
   config%tiles(1)%parameters%macropore,owner,write_status)
  call require(write_status==0,'complete immutable native publication')
 end subroutine
 subroutine inventory(stocks)
  real(real64),intent(out)::stocks(4)
  class(transaction_state_t),allocatable::q
  logical::found
  call owner%snapshot(q,found);call require(found,'independent complete stock view')
  select type(p=>q)
  class is(fmr_b110_physical_state_t)
   stocks=[sum(p%water_content*config%tiles(1)%parameters%dz*config%tiles(1)%parameters%macropore%matrix_area_fraction), &
    sum(p%macropore%water_domain_cp),p%ponding_depth,p%rutter%canopy_storage()]
  class default
   error stop 'unexpected inventory carrier'
  end select
 end subroutine
end program
