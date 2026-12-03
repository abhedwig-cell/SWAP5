  subroutine science03_group_unit() bind(C,name='science03_group_unit')
    use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
    type(grown_arrival_context_t)::ctx
    type(material_age_cache_build_t)::report
    integer::n,nq,k,j,u,guard,limit
    logical::supported
    real(real64)::alpha,ts,tr,Cbase,seed,epoch,normal,actual_Cbase
    character(2048)::path,arg
    call get_command_argument(1,path);call get_command_argument(2,arg);read(arg,*)guard
    call get_command_argument(3,arg);read(arg,*)limit
    open(newunit=u,file=trim(path),status='old',action='read')
    read(u,*)n,nq;read(u,*)alpha,ts,tr,Cbase,seed,epoch
    allocate(ctx%origin%material_history)
    allocate(ctx%origin%material_history%frames(n),ctx%origin%material_history%activation_begin_day(1), &
      ctx%origin%material_history%matrix_reference_volume_cm(1))
    ctx%owner_node=1;ctx%origin%material_history%activation_begin_day=epoch
    ctx%origin%material_history%matrix_reference_volume_cm=1
    allocate(ctx%config%theta_s(1),ctx%config%theta_r(1),ctx%config%sorptivity_alpha(1),ctx%config%sorptivity_max(1), &
      ctx%config%source_nodes(nq),ctx%config%source_weights(nq))
    ctx%config%theta_s=ts;ctx%config%theta_r=tr;ctx%config%sorptivity_alpha=alpha;ctx%config%sorptivity_max=1
    normal=ts-tr;ctx%birth_geometry=Cbase*normal**alpha;ctx%initial_birth_amplitude=seed
    allocate(ctx%birth_frames(n),ctx%birth_amplitude(nq,n),ctx%birth_age(nq,n))
    do j=1,nq
      read(u,*)ctx%config%source_nodes(j),ctx%config%source_weights(j)
    enddo
    do k=1,n
      ctx%birth_frames(k)=k
      associate(f=>ctx%origin%material_history%frames(k))
        allocate(f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1),f%wet_lower_begin_cm(1),f%wet_lower_end_cm(1))
        f%wet_lower_begin_cm=0;f%wet_lower_end_cm=0
        read(u,*)f%begin_day,f%end_day,f%theta_begin,f%theta_end,f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1)
      end associate
      do j=1,nq
        read(u,*)ctx%birth_amplitude(j,k),ctx%birth_age(j,k)
      enddo
    enddo
    close(u)
    select case(guard)
    case(1);ctx%birth_amplitude(1,2)=-1
    case(2);ctx%birth_age(1,2)=0
    case(3);ctx%origin%material_history%frames(2)%wet_lower_end_cm=1d-6
    case(4);ctx%config%sorptivity_alpha=.5d0
    case(5);ctx%origin%material_history%frames(3)%begin_day=ctx%origin%material_history%frames(2)%begin_day
    case(6);ctx%origin%material_history%frames(2)%wet_upper_end_cm=ctx%origin%material_history%frames(2)%wet_upper_begin_cm-1d-6
    case(7);ctx%origin%material_history%frames(2)%theta_begin=ts
    case(8);ctx%config%source_weights(1)=0
    case(9);ctx%birth_amplitude(1,2)=ieee_value(0d0,ieee_quiet_nan)
    case(10);ctx%initial_birth_amplitude=-1
    end select
    actual_Cbase=ctx%birth_geometry*ctx%config%sorptivity_max(1)/(ts-tr)**ctx%config%sorptivity_alpha(1)
    report=material_age_cache_build_t();report%valid=.true.;report%status=1
    call try_group_birth_derivative_plan(ctx,report,limit,supported)
    write(*,*)'GROUP_UNIT ',guard,supported,report%valid,report%status,report%work_used,allocated(ctx%birth_slope_upper)
    write(*,'(A,ES27.17)')'GROUP_UNIT_CBASE ',actual_Cbase
    if(allocated(ctx%birth_slope_upper))then
      do k=1,n
        write(*,'(A,I0,1X,ES27.17)')'GROUP_UNIT_UPPER ',k,ctx%birth_slope_upper(k)
      enddo
    endif
  end subroutine
