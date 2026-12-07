program macro_public08
 use,intrinsic::iso_fortran_env,only:int64,real64
 use mod_fmr_macropore_public_input08
 use mod_fmr_production_application_bootstrap
 use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t
 use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t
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
 call prepare_public_macro_application08(trim(directory),material_id,config,s)
 if(trim(mode)=='refuse-input')then
  call require(s/=0.and..not.allocated(config%tiles),'invalid public input has no partial configuration')
  print *,'PUBLIC_INPUT_REFUSAL_PASS';stop
 endif
 call require(s==0,'source public configuration')
 call initialize_column_context(config%tiles(1)%parameters%dz)
 legacy_z=config%tiles(1)%parameters%z
 legacy_distance(:size(legacy_z))=config%tiles(1)%parameters%node_distance
 normal=config;dt=.001d0;t0=0d0;count=1
 column%column_id=PUBLIC08_COLUMN_ID;column%template_id=config%tiles(1)%template%template_id
 column%parameter_ref=1_int64;column%state_handle=1_int64;column%forcing_handle=1_int64
 column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
 if(trim(mode)=='cold')then
  call get_command_argument(5,checkpoint)
  call read_fmr_certified_macropore_surface_restart(trim(checkpoint),column,config%tiles(1)%template, &
   material_id,config%tiles(1)%parameters%macropore,owner,s,config%tiles(1)%parameters)
  call require(s==0,'own complete native read')
  call owner%current_time(t0,ok);call require(ok,'own accepted clock')
  call configure_owner(config,owner,t0)
  call app%initialize(config,s,[owner])
 else
  if(trim(mode)=='reject')then
   config%tiles(1)%parameters%max_iterations=1;config%numerical%transaction%max_retries=0
  endif
  call app%initialize(config,s)
 endif
 call require(s==0.and.app%ready(),'real production bootstrap')
 call app%copy_committed_for_crop(1,owner,s);call require(s==0,'owned initial copy')
 call write_owner(trim(output)//'-initial.bin',owner)
 before=inventory(owner);previous=before;total_in=0d0;total_out=0d0
 call require(abs(before-154.7122696654261d0)<1d-9.or.trim(mode)=='cold','independent source inventory')
 if(trim(mode)=='reject')then
  origin=owner
  call app%run_standalone_with_forcing(0d0,.002d0,[config%tiles(1)%base_forcing],results,s)
  call require(s/=0,'one-iteration negative control truly refuses')
  call require(allocated(results),'negative control runtime record')
  call require(size(results)==1,'one rejected column')
  print *,'PUBLIC_REJECTION_WORK',results(1)%solver_headcalc_calls,results(1)%solver_rejections
  call require(results(1)%solver_headcalc_calls>0,'actual nonlinear work before refusal')
  call require(.not.results(1)%committed,'rejection does not commit')
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'retained rejected origin')
  call write_owner(trim(output)//'-rejected.bin',owner)
  call require(owner%current_revision()==origin%current_revision(),'rejection keeps revision')
  call require(inventory(owner)==before,'rejection keeps inventory')
  ! Public bootstrap exposes no mutable numerical-policy setter. Reconstruct
  ! normal policy from the actual retained compound owner, without rebinding it.
  call app%close(s);call require(s==0,'close tightened negative-control runtime')
  config=normal;call configure_owner(config,owner,0d0)
  call app%initialize(config,s,[owner]);call require(s==0,'normal-policy retry with retained full owner')
 endif
 if(trim(mode)=='two')count=2
 if(trim(mode)=='run')dt=.002d0
 call require(trim(mode)=='run'.or.trim(mode)=='two'.or.trim(mode)=='direct'.or.trim(mode)=='reject'.or. &
  trim(mode)=='cold','bounded public mode')
 do j=1,count
  call app%run_standalone_with_forcing(t0,t0+dt,[config%tiles(1)%base_forcing],results,s)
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
  after=inventory(owner)
  call require(abs(after-previous-results(1)%mass%storage_change)<=1d-10,'independent storage increment')
  total_in=total_in+results(1)%mass%total_in;total_out=total_out+results(1)%mass%total_out
  call require(abs(after-before-total_in+total_out)<=1d-9,'independent period inventory')
  print *,'PUBLIC_INVENTORY',t0+dt,before,after,total_in,total_out,after-before-total_in+total_out
  if(j==1)call write_owner(trim(output)//'-first.bin',owner)
  previous=after;t0=t0+dt
 enddo
 call write_owner(trim(output),owner)
 call app%close(s);call require(s==0,'release public runtime')
 print *,'SOURCE_BOUND_PUBLIC_BOOTSTRAP_PASS',trim(mode)
contains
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
