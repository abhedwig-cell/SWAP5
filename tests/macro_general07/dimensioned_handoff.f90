! One explicitly manufactured material-to-existing-runtime handoff, not field data.
program dimensioned_handoff
 use,intrinsic::iso_fortran_env,only:int64,real64
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_production_application_bootstrap
 use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t
 use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t,fmr_b110_physical_forcing_t,prepare_fmr_b110_default_mvg
 use mod_fmr_runtime_core
 use mod_fmr_macropore_core_profile
 use mod_fmr_macropore_standard_restart_file
 use mod_kernel_transactions,only:kernel_committed_state_t
 use mod_transaction_reference,only:transaction_state_t,TX_TEMPORAL_EXTERNAL_FULL_HALF
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:legacy_z=>z,legacy_distance=>disnod
 implicit none
 type(mapped_v5_water_input_t)::m
 type(fmr_production_application_config_t)::config
 type(fmr_production_application_bootstrap_t)::app
 type(fmr_serialized_column_result_t),allocatable::results(:)
 type(fmr_b110_physical_forcing_t)::forcing
 type(fmr_logical_column_t)::column
 type(kernel_committed_state_t)::owner
 class(transaction_state_t),allocatable::view
 integer(int64)::identity
 integer::s,n,i,first,j
 real(real64)::stocks0(2),stocks1(2),t0,t1,h,e,mr,wr
 character(2048)::packet,prefix,argument,action,checkpoint
 logical::ok
 call get_command_argument(1,packet);call get_command_argument(2,argument);read(argument,*,iostat=s)identity
 call require(s==0,'declared material identity')
 call get_command_argument(3,action);call get_command_argument(4,prefix);call get_command_argument(5,checkpoint)
 call require(trim(action)=='hot'.or.trim(action)=='cold','declared hot/cold action')
 call read_source_bound_v5_material(trim(packet),identity,m,s,allow_dimensioned=.true.)
 call require(s==0.and.m%ready,'real normalized source material')
 n=size(m%z);call require(n==5.and.m%macro%geometry%num_domains==2,'single predeclared manufactured geometry')
 allocate(config%tiles(1));config%standard_macropore=.true.;config%allocate_macro_interval_mass=.true.
 call configure_fmr_macropore_core_iteration(config%macropore_policy,ok);call require(ok,'existing iteration profile')
 call get_command_argument(6,argument)
 if(trim(argument)=='trace')config%macropore_policy%emit_stage_diagnostics=.true.
 config%numerical%transaction%temporal_mode=TX_TEMPORAL_EXTERNAL_FULL_HALF
 config%numerical%transaction%temporal_tolerance=1d0;config%numerical%transaction%mass_tolerance=1d-9
 config%numerical%transaction%max_retries=4;config%numerical%transaction%retry_scale=.5d0
 config%numerical%max_committed_substeps=16
 associate(t=>config%tiles(1))
  t%tile_id=607071_int64
  t%template%template_id=607071_int64;t%template%physics_topology_id=607072_int64
  t%template%vertical_layout_id=607073_int64;t%template%state_layout_id=607074_int64
  t%template%solver_interface_id=607075_int64
  t%template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_MACROPORE
  t%template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_NONE
  t%template%compatible_backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  associate(p=>t%parameters)
   p%parameter_set_id=identity;p%active_nodes=n;p%z=m%z;p%dz=m%dz;p%cofgen=m%hydraulics%cofgen(:24,:)
   allocate(p%node_distance(n));p%node_distance(1)=.5d0*m%dz(1)
   do i=2,n;p%node_distance(i)=.5d0*(m%dz(i-1)+m%dz(i));enddo
   p%bottom_mode=2;p%swkimpl=0;p%swkmean=1;p%swsophy=0
   p%macropore_active=.true.;allocate(p%macropore,source=m%macro)
   p%max_iterations=30;p%max_backtracking=4;p%min_step_duration=1d-5
   call configure_fmr_macropore_core_residual_budget(p%compartment_balance_tolerance,p%total_balance_tolerance,ok)
   call require(ok,'unchanged complete residual budget')
   call prepare_fmr_b110_default_mvg(p,ok);call require(ok,'existing constitutive provider')
  end associate
  t%initial_state%active_nodes=n;t%initial_state%pressure_head=m%head;t%initial_state%water_content=m%theta
  t%initial_state%ponding_depth=0d0;t%initial_state%groundwater_level=m%values(2)
  allocate(t%initial_state%macropore,source=m%initial_macro)
 end associate
 ! This manufactured case declares no root uptake, subsurface irrigation or
 ! matrix-drain flux. The production forcing contract requires explicit arrays
 ! even for those inactive processes; absence must never silently become zero.
 allocate(forcing%root_extraction_sink(n),forcing%subsurface_irrigation_source(n),forcing%drainage_flux_by_level(1,n))
 forcing%root_extraction_sink=0d0;forcing%subsurface_irrigation_source=0d0;forcing%drainage_flux_by_level=0d0
 forcing%bottom_flux=0d0;allocate(forcing%macropore_top_input)
 forcing%macropore_top_input%supplied=.true.;forcing%macropore_top_input%net_rain_rate_cm_per_day=10d0
 forcing%top_flux=-10d0*config%tiles(1)%parameters%macropore%matrix_area_fraction(1)
 config%tiles(1)%base_forcing=forcing
 column%column_id=607071_int64;column%template_id=607071_int64;column%parameter_ref=1
 column%state_handle=1;column%forcing_handle=1;column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
 call initialize_column_context(m%dz);legacy_z=m%z;legacy_distance(:n)=config%tiles(1)%parameters%node_distance
 first=0
 if(trim(action)=='cold')then
  call read_fmr_macropore_standard_restart(trim(checkpoint),column,config%tiles(1)%template,identity, &
   config%tiles(1)%parameters%macropore,owner,s);call require(s==0,'actual own disk import')
  call owner%current_time(t0,ok);call require(ok.and.t0==.001d0,'own checkpoint clock')
  call owner%snapshot(view,ok);call require(ok,'own physical snapshot')
  select type(q=>view)
  type is(fmr_b110_physical_state_t);config%tiles(1)%initial_state=q
  class default;error stop 'wrong own physical state'
  end select
  deallocate(view);config%initial_time=t0;call app%initialize(config,s,[owner]);first=1
 else
  call app%initialize(config,s)
 endif
 call require(s==0.and.app%ready(),'existing production bootstrap')
 call app%copy_committed_for_crop(1,owner,s);call require(s==0,'complete initial owner')
 call publish('-initial.bin')
 do j=first,1
  t0=j*.001d0;t1=(j+1)*.001d0
  if(j==1)then
   forcing%top_flux=0d0;forcing%macropore_top_input%net_rain_rate_cm_per_day=0d0
  endif
  call inventory(stocks0)
  call app%run_standalone_with_forcing(t0,t1,[forcing],results,s)
  if(s/=0)then
   write(*,*)'DIMENSIONED_RUNTIME_STATUS ',s
   if(allocated(results))then
    do i=1,size(results)
     write(*,*)'DIMENSIONED_RESULT ',trim(results(i)%admission_status),trim(results(i)%solver_route), &
      results(i)%admitted,results(i)%solver_executed,results(i)%kernel_status,results(i)%solver_status, &
      results(i)%solver_headcalc_calls,results(i)%solver_rejections,results(i)%temporal_rejections, &
      results(i)%mass_rejections,results(i)%initial_revision,results(i)%final_revision
    enddo
   endif
   call app%copy_committed_for_crop(1,owner,s);call require(s==0,'actual owner after refusal')
   call inventory(stocks1);call require(all(stocks0==stocks1),'refusal preserves actual stocks')
   call owner%current_time(h,ok);call require(ok.and.h==t0,'refusal preserves physical clock')
   call publish('-refused.bin');call app%close(s);call require(s==0,'refused application closes')
   error stop 2
  endif
  call require(s==0.and.size(results)==1,'one bounded manufactured production interval')
  call require(results(1)%completed.and.results(1)%committed.and.results(1)%mass%complete,'complete coupled commit')
  call require(allocated(results(1)%accepted_water_flux_substeps),'actual accepted component trace')
  do i=1,size(results(1)%accepted_water_flux_substeps)
   associate(a=>results(1)%accepted_water_flux_substeps(i))
    h=a%t1-a%t0;e=h*sum(a%macropore_matrix_exchange_domain)
    mr=sum(m%dz*a%matrix_area_fraction*(a%water_end-a%water_start))+h*a%top_flux-h*a%bottom_flux-e- &
      h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)
    wr=sum(a%macropore_water_end-a%macropore_water_start)-h*sum(a%macropore_vertical_face_rate(:,1))+e+ &
      h*(sum(a%macropore_vertical_face_rate(:,n+1))+sum(a%macropore_external_outflow_rate))
    call require(max(abs(mr),abs(wr))<=1d-10,'independent accepted component inventories')
    call require(abs(e-h*sum(a%macropore_matrix_exchange))<=1d-12,'opposite internal exchange')
   end associate
  enddo
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'complete accepted owner')
  call inventory(stocks1)
  call require(abs(sum(stocks1)-sum(stocks0)-results(1)%mass%total_in+results(1)%mass%total_out)<=1d-9,'independent total water')
  write(*,*)'DIMENSIONED_INTERVAL ',t0,t1,stocks0,stocks1,results(1)%mass%total_in,results(1)%mass%total_out
  if(j==0)call publish('-checkpoint.bin')
 enddo
 call publish('-final.bin');call app%close(s);call require(s==0,'production closes')
 write(*,*)'DIMENSIONED_HANDOFF_PASS ',trim(action)
contains
 subroutine require(condition,label)
  logical,intent(in)::condition
  character(*),intent(in)::label
  if(.not.condition)then
   write(*,*)'DIMENSIONED_REFUSED ',label
   error stop 1
  endif
 end subroutine
 subroutine inventory(stocks)
  real(real64),intent(out)::stocks(2)
  call owner%snapshot(view,ok);call require(ok,'inventory of actual owner')
  select type(q=>view)
  type is(fmr_b110_physical_state_t)
   stocks=[sum(q%water_content*m%dz*config%tiles(1)%parameters%macropore%matrix_area_fraction), &
    sum(q%macropore%water_domain_cp)+q%ponding_depth]
  class default;error stop 'invalid inventory type'
  end select
  deallocate(view)
 end subroutine
 subroutine publish(suffix)
  character(*),intent(in)::suffix
  call write_fmr_macropore_standard_restart(trim(prefix)//suffix,column,config%tiles(1)%template,identity, &
   config%tiles(1)%parameters%macropore,owner,s)
  call require(s==0,'complete actual native publication')
 end subroutine
end program
