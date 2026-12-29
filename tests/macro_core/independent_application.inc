  subroutine independent_application()
    type(fmr_production_application_bootstrap_t)::app
    type(fmr_production_application_config_t)::input
    type(fmr_serialized_column_result_t),allocatable::outputs(:)
    type(kernel_committed_state_t)::actual
    character(1024)::prefix,capsule
    character(32)::action
    real(real64)::start,finish,stock0,previous,current,total_in,total_out,macro_final,upper_final
    integer::st,j,first_step
    call get_command_argument(2,action);call get_command_argument(3,prefix);call get_command_argument(4,capsule)
    if(.not.allocated(forcing%macropore_top_input))allocate(forcing%macropore_top_input)
    forcing%macropore_top_input%supplied=.true.
    forcing%macropore_top_input%net_rain_rate_cm_per_day=100d0
    forcing%top_flux=-100d0*parameters%macropore%matrix_area_fraction(1)
    input%standard_macropore=.true.;input%macropore_policy=policy;input%numerical=config
    input%numerical%transaction%mass_tolerance=1d-9;input%allocate_macro_interval_mass=.true.
    allocate(input%tiles(1));input%tiles(1)%tile_id=column_id;input%tiles(1)%template=template
    input%tiles(1)%parameters=parameters;input%tiles(1)%base_forcing=forcing;input%tiles(1)%initial_state=physical
    first_step=0
    if(trim(action)=='cold')then
      actual=kernel_committed_state_t()
      call read_fmr_macropore_standard_restart(trim(capsule),column,template,parameters%parameter_set_id, &
        parameters%macropore,actual,st);call require(st==0,'independent own disk native import')
      call actual%current_time(start,ok);call require(ok.and.start==.001d0,'independent actual wet checkpoint clock')
      input%initial_time=start;call actual%snapshot(snapshot,ok);call require(ok,'independent cold physical view')
      select type(q=>snapshot)
      type is(fmr_b110_physical_state_t);input%tiles(1)%initial_state=q
      class default;error stop 'independent cold owner type'
      end select
      deallocate(snapshot);call app%initialize(input,st,[actual]);first_step=1
    else
      call require(trim(action)=='hot','independent predeclared hot/cold mode')
      call app%initialize(input,st)
    endif
    call require(st==0.and.app%ready(),'independent production application ready')
    call app%copy_committed_for_crop(1,actual,st);call require(st==0,'independent owned initial copy')
    call write_fmr_macropore_standard_restart(trim(prefix)//'-initial.bin',column,template,parameters%parameter_set_id, &
      parameters%macropore,actual,st);call require(st==0,'independent initial native')
    stock0=independent_inventory(actual);previous=stock0;total_in=0d0;total_out=0d0
    do j=first_step,2000
      start=real(j,real64)*.001d0;finish=real(j+1,real64)*.001d0
      if(j>0)then
        forcing%top_flux=0d0;forcing%macropore_top_input%net_rain_rate_cm_per_day=0d0
      endif
      call app%run_standalone_with_forcing(start,finish,[forcing],outputs,st)
      call require(st==0.and.size(outputs)==1,'independent production interval')
      call require(outputs(1)%completed.and.outputs(1)%committed.and.outputs(1)%mass%complete,'independent complete coupled commit')
      call app%copy_committed_for_crop(1,actual,st);call require(st==0,'independent accepted owner')
      current=independent_inventory(actual)
      call require(abs(current-previous-outputs(1)%mass%total_in+outputs(1)%mass%total_out)<=1d-9,'independent interval inventory')
      total_in=total_in+outputs(1)%mass%total_in;total_out=total_out+outputs(1)%mass%total_out
      call require(abs(current-stock0-total_in+total_out)<=1d-9,'independent full application inventory')
      if(j==0)call require(abs(total_in-.1d0)<=1d-12,'independent documented complete pulse')
      previous=current
      if(j==0)then
        call write_fmr_macropore_standard_restart(trim(prefix)//'-checkpoint.bin',column,template,parameters%parameter_set_id, &
          parameters%macropore,actual,st);call require(st==0,'independent accepted own checkpoint')
      endif
    enddo
    call actual%snapshot(snapshot,ok);call require(ok,'independent final owned snapshot')
    select type(q=>snapshot)
    type is(fmr_b110_physical_state_t)
      macro_final=sum(q%macropore%water_domain_cp);upper_final=q%macropore%water_domain_cp(1,1)
      call require(all(q%macropore%water_domain_cp>=0d0),'independent nonnegative macro water')
    end select
    deallocate(snapshot)
    call require(total_out>1d-12,'independent actual rapid macro drainage')
    call require(upper_final==0d0,'independent upper macro contact dry')
    call write_fmr_macropore_standard_restart(trim(prefix)//'-final.bin',column,template,parameters%parameter_set_id, &
      parameters%macropore,actual,st);call require(st==0,'independent final native')
    call app%close(st);call require(st==0,'independent application closes')
    write(*,*)'INDEPENDENT_APPLICATION_PASS ',trim(action),stock0,current,total_in,total_out, &
      current-stock0-total_in+total_out,macro_final,upper_final
  end subroutine
  real(real64)function independent_inventory(owner)result(stock)
    type(kernel_committed_state_t),intent(in)::owner
    class(transaction_state_t),allocatable::view
    logical::found
    call owner%snapshot(view,found);call require(found,'independent inventory authority')
    select type(q=>view)
    type is(fmr_b110_physical_state_t)
      stock=sum(q%water_content*parameters%dz*parameters%macropore%matrix_area_fraction)+ &
        sum(q%macropore%water_domain_cp)+q%ponding_depth
    class default;error stop 'independent inventory type'
    end select
  end function
