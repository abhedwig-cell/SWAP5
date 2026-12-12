program table_case
 use,intrinsic::iso_fortran_env,only:int64,real64
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_project_sources
 use mod_crop_fixed_forcing_view
 use mod_crop_fixed_phenology
 use mod_crop_prescribed_fixed_calendar
 use mod_crop_rotation_calendar
 use mod_fmr_macropore_public_input08
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_macropore_v5_forcing_mapping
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
 type(mapped_v5_water_input_t)::material
 type(mapped_v5_first_forcing_t)::mapped
 real(real64),allocatable::controls(:)
 integer(int64)::header(2),phase_header(4)
 real(real64)::phase_bounds(2),until,next_time,target
 type(fmr_b110_physical_forcing_t)::forcing
 type(crop_calendar_t)::calendar
 type(prescribed_fixed_calendar_t)::plan
 type(prescribed_fixed_day_view_t)::phase,before_phase,after_phase
 type(fmr_project_sources_t)::sources
 type(fixed_crop_state_t)::crop_state,candidate
 type(fixed_crop_parameters_t)::development
 real(real64),allocatable::cf(:,:),leaf(:,:),depth(:,:),density(:,:)
 real(real64)::knot
 integer(int64)::crop_header(8)
 real(real64)::crop_values(16)
 integer::outer_limit
 integer::u,bytes
 character(2048)::rains(2)
 real(real64)::root_amount,h,component_residual,e,mr,wr,ends(2),md,wd,elapsed,covered
 real(real64)::root_potential,root_drought,root_oxygen,max_root_head,root_extended,root_outside
 integer::k,n
 type(fmr_production_application_bootstrap_t)::app
 type(fmr_serialized_column_result_t),allocatable::results(:)
 type(kernel_committed_state_t)::owner,origin
 type(fmr_logical_column_t)::column
 class(transaction_state_t),allocatable::view
 character(2048)::directory,output,checkpoint
 character(40)::mode,idword
 integer(int64)::material_id
 real(real64)::dt,t0,before,after,previous,total_in,total_out
 integer::s,j,count
 logical::ok
 call get_command_argument(1,mode);call get_command_argument(2,directory)
 call get_command_argument(3,output);call get_command_argument(4,idword);read(idword,*,iostat=s)material_id
 call require(s==0,'material identity argument')
 call sources%initialize(trim(directory),material_id,config,s)
 call require(s==0,'original complete project sources')
 call require(config%macropore_policy%source_window_step_proposal,'unchanged original source-window policy')
 call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,material,s)
 call require(s==0,'original material')
 rains=[trim(directory)//'/sources/andelst_rain.998',trim(directory)//'/sources/andelst_rain.999']
 call map_source_bound_v5_first_forcing(trim(directory)//'/crop-1.bin', &
  trim(directory)//'/sources/andelst_meteo.998',rains,material,mapped,s)
 call require(s==0.and.mapped%ready,'original first crop parameters')
 open(newunit=u,file=trim(directory)//'/project-calendar.bin',access='stream',form='unformatted',status='old')
 read(u)phase_header,phase_bounds;close(u)
 call require(phase_header(2)==material_id.and.phase_bounds(1)==material%values(1),'bound original crop calendar')
 call initialize_crop_calendar([phase_bounds(1)],[phase_bounds(2)],calendar,s);call require(s==0,'first source calendar')
 call construct_prescribed_fixed_calendar(calendar,[mapped%crop_parameters],plan,s);call require(s==0,'original prescribed plan')
 call plan%evaluate_day(material%values(1)+62d0,material%z-.5d0*material%dz,before_phase,s)
 call require(s==0.and.before_phase%valid,'original before-knot day62')
 call plan%evaluate_day(material%values(1)+63d0,material%z-.5d0*material%dz,after_phase,s)
 call require(s==0.and.after_phase%valid,'original after-knot day63')
 open(newunit=u,file=trim(directory)//'/crop-1.bin',access='stream',form='unformatted',status='old')
 read(u)crop_header,crop_values
 allocate(cf(2,crop_header(2)),leaf(2,crop_header(3)),depth(2,crop_header(4)),density(2,crop_header(5)))
 read(u)cf,leaf,depth,density;close(u)
 knot=min(cf(1,2),leaf(1,2),depth(1,2))
 call require(knot==leaf(1,2).and.knot==depth(1,2),'first shared source LAI/root knot')
 call require(before_phase%forcing%development_stage<knot.and.after_phase%forcing%development_stage>knot, &
  'original recurrence crosses rounded source knot between62and63')
 call dump_view('day62',before_phase%forcing)
 call dump_view('day63',after_phase%forcing)
 development=mapped%crop_parameters%phenology()
 call initialize_fixed_crop(development,crop_state,s);call require(s==0,'fixed crop diagnostic origin')
 do j=1,62
  call propose_fixed_crop_day(development,crop_state,0d0,candidate,s);call require(s==0,'source daily recurrence')
  crop_state=candidate
 enddo
 call require(crop_state%development_stage==before_phase%forcing%development_stage,'source before recurrence exact')
 call propose_fixed_crop_day(development,crop_state,0d0,candidate,s)
 call require(s==0.and.candidate%development_stage==after_phase%forcing%development_stage,'source after recurrence exact')
 call knot_view('left',nearest(knot,-1d0))
 call knot_view('exact',knot)
 call knot_view('right',nearest(knot,1d0))
 call initialize_column_context(config%tiles(1)%parameters%dz)
 legacy_z=config%tiles(1)%parameters%z
 legacy_distance(:size(legacy_z))=config%tiles(1)%parameters%node_distance
 normal=config;dt=.001d0;t0=0d0;count=1
 column%column_id=PUBLIC08_COLUMN_ID;column%template_id=config%tiles(1)%template%template_id
 column%parameter_ref=1_int64;column%state_handle=1_int64;column%forcing_handle=1_int64
 column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
 call get_command_argument(5,checkpoint)
 call read_fmr_certified_macropore_surface_restart(trim(checkpoint),column,config%tiles(1)%template, &
  material_id,config%tiles(1)%parameters%macropore,owner,s,config%tiles(1)%parameters)
 call require(s==0,'unaltered original or own certified native import')
 call owner%current_time(t0,ok);call require(ok,'accepted input clock')
 call require((trim(mode)=='hot'.and.t0==62d0).or.(trim(mode)=='cold'.and.t0==63.001d0),'selected source context clock')
 call configure_owner(config,owner,t0)
 call app%initialize(config,s,[owner])
 call require(s==0.and.app%ready(),'real production bootstrap')
 call app%copy_committed_for_crop(1,owner,s);call require(s==0,'owned initial copy')
 call write_owner(trim(output)//'-initial.bin',owner)
 before=inventory(owner);previous=before;total_in=0d0;total_out=0d0

 until=t0;target=63.002d0
 outer_limit=ceiling((target-t0)/config%tiles(1)%parameters%min_step_duration)+1
 do j=1,outer_limit
  phase=before_phase
  if(t0>=63d0)phase=after_phase
  if(t0>=until)then
   call sources%propose(owner,forcing,until,s)
   call require(s==0,'unchanged production source proposal')
   call require(forcing%rutter%process%vegetation_cover_fraction==phase%forcing%canopy%vegetation_cover_fraction, &
    'table-derived canopy reaches coupled owner')
   call require(forcing%substep_root%request%rooted_nodes==phase%forcing%rooted_nodes.and. &
    all(forcing%substep_root%request%cumulative_root_fraction==phase%forcing%cumulative_root_fraction), &
    'table-derived root support and CDF reach coupled owner')
   print *,'TABLE12_ACTIVE',t0,phase%completed_crop_days,phase%forcing%rooted_nodes, &
    forcing%substep_root%request%potential_transpiration
  endif
  dt=.002d0
  if(t0>=63d0)dt=.001d0
  next_time=min(target,until,t0+dt)
  if(abs(min(target,until)-next_time)<=64d0*epsilon(1d0)*max(1d0,abs(target)))next_time=min(target,until)
  dt=next_time-t0
  call app%run_standalone_with_forcing(t0,t0+dt,[forcing],results,s)
  if(allocated(results))then
   if(size(results)>0)print *,'PUBLIC_RESULT',s,results(1)%completed,results(1)%solver_headcalc_calls, &
    results(1)%solver_rejections,results(1)%mass%residual,trim(results(1)%admission_status), &
    results(1)%kernel_status,results(1)%solver_status
  endif
  call require(s==0.and.allocated(results),'public interval completed')
  call require(size(results)==1,'one source-bound tile')
  call require(results(1)%completed.and.results(1)%committed.and.results(1)%mass%complete,'complete committed receipt')
  call require(abs(results(1)%mass%residual)<=1d-9,'unchanged interval mass budget')
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'accepted owned copy')
  root_amount=0d0;root_potential=0d0;root_drought=0d0;root_oxygen=0d0;component_residual=0d0;elapsed=t0
  max_root_head=-huge(1d0)
  root_extended=0d0;root_outside=0d0
  call require(allocated(results(1)%accepted_water_flux_substeps),'actual accepted root/component trace')
  n=size(config%tiles(1)%parameters%dz)
  do k=1,size(results(1)%accepted_water_flux_substeps)
   associate(a=>results(1)%accepted_water_flux_substeps(k))
    call require(a%t0==elapsed.and.a%t1>a%t0,'actual accepted trace chronology');elapsed=a%t1
    call require(a%substep_root_available,'actual reevaluated root owner')
    call require(all(ieee_is_finite(a%root_sink)).and.all(a%root_sink>=0d0),'finite nonnegative root sink')
    call require(all(ieee_is_finite([a%root_potential_cm_day,a%root_drought_reduction_cm_day, &
     a%root_oxygen_reduction_cm_day])).and.min(a%root_potential_cm_day,a%root_drought_reduction_cm_day, &
     a%root_oxygen_reduction_cm_day)>=0d0,'finite nonnegative root diagnostics')
    h=a%t1-a%t0;root_amount=root_amount+h*sum(a%root_sink)
    root_extended=root_extended+h*a%root_sink(31)
    root_outside=root_outside+h*sum(a%root_sink(phase%forcing%rooted_nodes+1:))
    max_root_head=max(max_root_head,maxval(a%root_pressure_head_start( &
     :config%tiles(1)%base_forcing%substep_root%request%rooted_nodes)))
    root_potential=root_potential+h*a%root_potential_cm_day
    root_drought=root_drought+h*a%root_drought_reduction_cm_day
    root_oxygen=root_oxygen+h*a%root_oxygen_reduction_cm_day
    e=h*sum(a%macropore_matrix_exchange_domain)
    mr=sum(config%tiles(1)%parameters%dz*a%matrix_area_fraction*(a%water_end-a%water_start))+h*a%top_flux-h*a%bottom_flux-e- &
      h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)
    wr=sum(a%macropore_water_end-a%macropore_water_start)-h*sum(a%macropore_vertical_face_rate(:,1))+e+ &
      h*(sum(a%macropore_vertical_face_rate(:,n+1))+sum(a%macropore_external_outflow_rate))
    call require(max(abs(mr),abs(wr))<=1d-10,'independent matrix/macro component balances')
    covered=sum(a%covered_top_input_domain_cm)
    call require(abs(h*sum(a%macropore_matrix_exchange)-e+covered)<=1d-10,'opposite internal transfers')
    call require(a%rutter_reservoir_available.and.a%pond_storage_available,'actual atomic canopy and pond ledger')
    call require(abs(a%rutter_reservoir_residual_cm)<=1d-12,'independent atomic canopy residual')
    md=sum(config%tiles(1)%parameters%dz*a%matrix_area_fraction*(a%water_end-a%water_start))
    wd=sum(a%macropore_water_end-a%macropore_water_start)
    e=md+wd+a%pond_end_cm-a%pond_start_cm+a%rutter_canopy_end_cm-a%rutter_canopy_start_cm- &
      h*(a%rutter_gross_rain_rate_cm_day+a%rutter_gross_irrigation_rate_cm_day+a%bottom_flux+ &
      sum(a%subsurface_source-a%root_sink-a%drainage_sink)-a%converged_bare_soil_evaporation_cm_day- &
      a%converged_pond_evaporation_cm_day-sum(a%macropore_vertical_face_rate(:,n+1))- &
      sum(a%macropore_external_outflow_rate))+a%rutter_evaporation_cm+a%converged_runoff_depth_cm
    call require(abs(e)<=1d-10,'independent canopy pond matrix macro inventory')
    component_residual=max(component_residual,abs(mr),abs(wr),abs(e),abs(a%rutter_reservoir_residual_cm))
   end associate
  enddo
  call require(elapsed==t0+dt,'complete accepted trace chronology')
  call require(root_outside==0d0,'no accepted uptake outside source root support')
  if(t0<63d0)call require(root_extended==0d0,'cell31 inactive before source transition')
  print *,'TABLE12_SUPPORT',t0,t0+dt,phase%forcing%rooted_nodes,root_extended,root_outside
  call require(abs(root_potential-root_amount-root_drought-root_oxygen)<=1d-12,'accepted root demand budget')
  print *,'CROP10_ROOT_BUDGET',t0,t0+dt,root_potential,root_drought,root_oxygen,root_amount
  print *,'CROP10_ROOT_HEAD_MAX',t0,t0+dt,max_root_head
  print *,'CROP09_ROOT',t0,t0+dt,root_amount,component_residual,results(1)%mass%total_in,results(1)%mass%total_out
  after=inventory(owner)
  call require(abs(after-previous-results(1)%mass%storage_change)<=1d-10,'independent storage increment')
  total_in=total_in+results(1)%mass%total_in;total_out=total_out+results(1)%mass%total_out
  call require(abs(after-before-total_in+total_out)<=1d-9,'independent period inventory')
  print *,'PUBLIC_INVENTORY',t0+dt,before,after,total_in,total_out,after-before-total_in+total_out
  if(j==1)call write_owner(trim(output)//'-first.bin',owner)
  previous=after;t0=next_time
  if(t0==63d0)call write_owner(trim(output)//'-boundary.bin',owner)
  if(t0==63.001d0)call write_owner(trim(output)//'-post-first.bin',owner)
  if(t0==target)exit
 enddo
 call require(t0==target,'selected first phase endpoint')
 call write_owner(trim(output),owner)
 call app%close(s);call require(s==0,'release public runtime')
 print *,'SOURCE_BOUND_PUBLIC_BOOTSTRAP_PASS',trim(mode)
contains
 subroutine dump_view(label,v)
  character(*),intent(in)::label
  type(fixed_crop_forcing_view_t),intent(in)::v
  print *,'TABLE12_VIEW ',trim(label),v%development_stage,v%leaf_area_index,v%root_depth_cm, &
   v%rooted_nodes,v%canopy%vegetation_cover_fraction,v%canopy_capacity_cm
  print *,'TABLE12_CDF ',trim(label),v%cumulative_root_fraction
 end subroutine
 subroutine knot_view(label,dvs)
  character(*),intent(in)::label
  real(real64),intent(in)::dvs
  type(fixed_crop_forcing_view_t)::v
  type(fixed_crop_state_t)::x
  integer::status
  call initialize_fixed_crop(development,x,status);call require(status==0,'diagnostic initialized source crop')
  x%development_stage=dvs
  call evaluate_fixed_crop_forcing_view(mapped%crop_parameters,x,.true.,material%z-.5d0*material%dz,v,status)
  call require(status==0.and.v%valid,'diagnostic source table view only')
  call dump_view(label,v)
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
end program
