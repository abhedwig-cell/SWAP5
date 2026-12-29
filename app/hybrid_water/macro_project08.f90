! Explicit normalized project adapter; all physical owners remain in production.
program macro_project08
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
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 type(mapped_v5_water_input_t)::m
 type(fmr_production_application_config_t)::config
 type(fmr_production_application_bootstrap_t)::app
 type(fmr_serialized_column_result_t),allocatable::results(:)
 type(fmr_b110_physical_forcing_t)::forcing,selected
 type(fmr_logical_column_t)::column
 type(kernel_committed_state_t)::owner
 class(transaction_state_t),allocatable::view
 integer(int64)::identity,tile,header(9)
 integer::s,n,i,index,count,u,bytes,j
 real(real64)::stocks0(4),stocks1(4),t0,t1,a0,a1,previous,initial(2),h,e,mr,wr,maximum,amounts(10),v(5)
 character(2048)::directory,prefix,argument,checkpoint,path
 logical::ok
 call get_command_argument(1,directory);call get_command_argument(2,argument);read(argument,*,iostat=s)identity
 call require(s==0,'declared material identity')
 call get_command_argument(3,argument);read(argument,*,iostat=s)index
 call require(s==0.and.index>0,'declared interval index')
 call get_command_argument(4,prefix);call get_command_argument(5,checkpoint)
 call read_source_bound_v5_material(trim(directory)//'/material.bin',identity,m,s,allow_dimensioned=.true.)
 call require(s==0.and.m%ready,'real normalized source material');n=size(m%z)
 path=trim(directory)//'/project.bin'
 call require(mapping_packet_integrity(trim(path)),'complete project packet CRC')
 open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',iostat=s)
 call require(s==0,'project packet open');read(u,iostat=s)header,initial
 call require(s==0,'complete project header')
 call require(header(1)==50802.and.header(2)==identity.and.header(3)==n,'source material and dimension binding')
 call require(header(4)>0.and.header(4)<=20000_int64/int(n,int64).and.header(5)>0,'bounded forcing dimensions and identity')
 call require(all(header(6:9)==[2_int64,0_int64,1_int64,0_int64]),'explicit physical boundary profile')
 call require(all(ieee_is_finite(initial)).and.all(initial==0d0),'explicit supported initial state')
 count=int(header(4));tile=header(5);call require(index<=count,'source interval endpoint')
 inquire(unit=u,size=bytes);call require(bytes==8*(11+count*(5+3*n))+4,'complete packet shape')
 allocate(forcing%root_extraction_sink(n),forcing%subsurface_irrigation_source(n),forcing%drainage_flux_by_level(1,n))
 allocate(forcing%macropore_top_input);forcing%macropore_top_input%supplied=.true.;previous=0d0
 do j=1,count
  read(u,iostat=s)v,forcing%root_extraction_sink,forcing%subsurface_irrigation_source,forcing%drainage_flux_by_level
  call require(s==0,'complete explicit forcing row')
  call require(all(ieee_is_finite(v)).and.v(1)==previous.and.v(2)>previous.and.v(5)>=0d0,'contiguous finite source clock/rain')
  call require(all(ieee_is_finite(forcing%root_extraction_sink)).and.all(forcing%root_extraction_sink>=0d0),'explicit root forcing')
  call require(all(forcing%root_extraction_sink==0d0),'explicit inactive root profile; no crop model inference')
  call require(all(ieee_is_finite(forcing%subsurface_irrigation_source)).and.all(forcing%subsurface_irrigation_source>=0d0),'explicit irrigation forcing')
  call require(all(ieee_is_finite(forcing%drainage_flux_by_level)).and.all(forcing%drainage_flux_by_level>=0d0),'explicit drainage forcing')
  previous=v(2);forcing%top_flux=v(3);forcing%bottom_flux=v(4)
  forcing%macropore_top_input%net_rain_rate_cm_per_day=v(5)
  if(j==index)then
   selected=forcing;t0=v(1);t1=v(2)
  endif
 enddo
 close(u);forcing=selected
 allocate(config%tiles(1));config%standard_macropore=.true.;config%allocate_macro_interval_mass=.true.
 call configure_fmr_macropore_core_iteration(config%macropore_policy,ok);call require(ok,'existing iteration profile')
 config%numerical%transaction%temporal_mode=TX_TEMPORAL_EXTERNAL_FULL_HALF
 config%numerical%transaction%temporal_tolerance=1d0;config%numerical%transaction%mass_tolerance=1d-9
 config%numerical%transaction%max_retries=4;config%numerical%transaction%retry_scale=.5d0
 config%numerical%max_committed_substeps=16
 associate(t=>config%tiles(1))
  t%tile_id=tile
  t%template%template_id=tile;t%template%physics_topology_id=607072_int64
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
 config%tiles(1)%base_forcing=forcing
 column%column_id=tile;column%template_id=tile;column%parameter_ref=1
 column%state_handle=1;column%forcing_handle=1;column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
 call initialize_column_context(m%dz);legacy_z=m%z;legacy_distance(:n)=config%tiles(1)%parameters%node_distance
 config%initial_time=t0
 if(trim(checkpoint)/='-')then
  call read_fmr_macropore_standard_restart(trim(checkpoint),column,config%tiles(1)%template,identity, &
   config%tiles(1)%parameters%macropore,owner,s);call require(s==0,'source-bound own disk import')
  call owner%current_time(h,ok);call require(ok.and.h==t0,'own physical/source clock')
  call owner%snapshot(view,ok);call require(ok,'own physical snapshot')
  select type(q=>view)
  type is(fmr_b110_physical_state_t);config%tiles(1)%initial_state=q
  class default;error stop 'wrong own physical state'
  end select
  deallocate(view);call app%initialize(config,s,[owner])
 else
  call require(index==1.and.t0==0d0,'original material equilibrium is interval1only')
  call app%initialize(config,s)
 endif
 call require(s==0.and.app%ready(),'existing production bootstrap')
 call app%copy_committed_for_crop(1,owner,s);call require(s==0,'complete actual initial owner')
 call publish('-initial.bin');call inventory(stocks0)
 call app%run_standalone_with_forcing(t0,t1,[forcing],results,s)
 if(s/=0)then
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'actual owner after refusal')
  call inventory(stocks1);call require(all(stocks0==stocks1),'refusal preserves actual stocks')
  call owner%current_time(h,ok);call require(ok.and.h==t0,'refusal preserves physical clock')
  call publish('-refused.bin');call app%close(s);error stop 2
 endif
 call require(size(results)==1,'one bounded production interval')
 call require(results(1)%completed.and.results(1)%committed.and.results(1)%mass%complete,'complete coupled commit')
 call require(allocated(results(1)%accepted_water_flux_substeps),'actual accepted component trace')
 amounts=0d0;maximum=0d0
 do i=1,size(results(1)%accepted_water_flux_substeps)
  associate(a=>results(1)%accepted_water_flux_substeps(i))
   h=a%t1-a%t0;e=h*sum(a%macropore_matrix_exchange_domain)
   mr=sum(m%dz*a%matrix_area_fraction*(a%water_end-a%water_start))+h*a%top_flux-h*a%bottom_flux-e- &
     h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)
   wr=sum(a%macropore_water_end-a%macropore_water_start)-h*sum(a%macropore_vertical_face_rate(:,1))+e+ &
     h*(sum(a%macropore_vertical_face_rate(:,n+1))+sum(a%macropore_external_outflow_rate))
   call require(max(abs(mr),abs(wr))<=1d-10,'independent accepted component inventories')
   call require(abs(e-h*sum(a%macropore_matrix_exchange))<=1d-12,'opposite internal exchange')
   maximum=max(maximum,abs(mr),abs(wr))
   amounts=amounts+[sum(m%dz*a%matrix_area_fraction*(a%water_end-a%water_start)), &
    sum(a%macropore_water_end-a%macropore_water_start),e,-e,-h*a%top_flux,h*a%bottom_flux, &
    h*sum(a%subsurface_source-a%root_sink-a%drainage_sink),h*sum(a%macropore_vertical_face_rate(:,1)), &
    h*sum(a%macropore_vertical_face_rate(:,n+1)),h*sum(a%macropore_external_outflow_rate)]
  end associate
 enddo
 call app%copy_committed_for_crop(1,owner,s);call require(s==0,'complete actual accepted owner')
 call inventory(stocks1)
 call require(abs(sum(stocks1)-sum(stocks0)-results(1)%mass%total_in+results(1)%mass%total_out)<=1d-9,'independent total water')
 write(*,*)'PROJECT_INTERVAL ',t0,t1,stocks0(:2),stocks1(:2),results(1)%mass%total_in,results(1)%mass%total_out,amounts,maximum
 call publish('-final.bin');call app%close(s);call require(s==0,'production closes')
 write(*,*)'PROJECT_INTERVAL_PASS ',index
contains
 subroutine require(condition,label)
  logical,intent(in)::condition
  character(*),intent(in)::label
  if(.not.condition)then
   write(*,*)'PROJECT_REFUSED ',label
   error stop 1
  endif
 end subroutine
 subroutine inventory(stocks)
  real(real64),intent(out)::stocks(4)
  call owner%snapshot(view,ok);call require(ok,'inventory of actual owner')
  select type(q=>view)
  type is(fmr_b110_physical_state_t)
   stocks=[sum(q%water_content*m%dz*config%tiles(1)%parameters%macropore%matrix_area_fraction), &
    sum(q%macropore%water_domain_cp),q%ponding_depth,0d0]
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
