  subroutine prepare_growing_clock_prefix(accepted,config,node,end_day,indices,cache,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:),work_limit
    real(real64),intent(in)::end_day
    type(growing_clock_prefix_t),intent(out)::cache
    type(history_prefix_report_t),intent(out)::report
    type(growing_clock_prefix_t)::local
    type(history_prefix_report_t)::checked
    real(real64)::normal,alpha,smax,cell_height,diam,C,span0,len0,def0,def1,moment0,momentb0,seed0,shape0
    real(real64)::earliest
    real(real128)::accum,partial,frozen,factor,gamma0
    integer::limit,scan0,idx0,id0
    logical::found,shape_valid
    cache=growing_clock_prefix_t();report=history_prefix_report_t();limit=work_limit
    if(limit==0)then
      report%work_used=1;report%status=2;return
    endif
    if(limit<1.or.limit>20000)return
    call prepare_history_reference_prefix(accepted,config,node,end_day,indices,local%context,checked,limit)
    report%work_used=checked%work_used
    if(.not.checked%valid)then
      if(checked%status==2)report%status=2
      return
    endif
    normal=config%theta_s(node)-config%theta_r(node);alpha=config%sorptivity_alpha(node);smax=config%sorptivity_max(node)
    cell_height=config%height_cm(node);diam=config%diameter_cm(node);C=sum(accepted%volume_domain_cp(:,node))
    if(C/=sum(accepted%material_history%frames(indices(1))%capacity_begin_cm))return
    accum=0;earliest=huge(1d0);found=.false.
    associate(h=>accepted%material_history)
      do scan0=1,size(indices)
        idx0=indices(scan0)
        if(.not.tick())return
        if(h%frames(idx0)%node/=node.or.h%frames(idx0)%activation_epoch/=h%activation_epoch(node))cycle
        span0=h%frames(idx0)%end_day-h%frames(idx0)%begin_day
        do id0=1,accepted%num_domains
          if(.not.tick())return
          len0=h%frames(idx0)%wet_upper_end_cm(id0)-h%frames(idx0)%wet_upper_begin_cm(id0)
          if(len0==0)cycle
          if(len0<0.or.span0<=0)return
          earliest=min(earliest,h%frames(idx0)%begin_day);found=.true.
          def0=config%theta_s(node)-h%frames(idx0)%theta_begin
          def1=config%theta_s(node)-h%frames(idx0)%theta_end
          if(min(def0,def1)<=0)return
          call source_clock_shape_bounds(def0,def1,moment0,momentb0,seed0,shape0,shape_valid)
          if(.not.shape_valid)return
          if(.not.tick())return
          gamma0=4._real128*real(config%nominal_wall_fraction(id0,node),real128)/real(diam,real128)* &
            sqrt(1._real128-real(C,real128)/real(cell_height,real128))
          factor=gamma0*real(len0,real128)*real(smax,real128)/ &
            (real(normal,real128)**real(alpha,real128)*real(h%matrix_reference_volume_cm(node),real128)*sqrt(real(span0,real128)))
          partial=factor*real(shape0,real128)
          frozen=factor*real(max(def0,def1),real128)**real(alpha,real128)* &
            (1._real128+32._real128*size(config%source_nodes)*epsilon(1d0))
          accum=accum+max(partial,frozen)
        enddo
      enddo
    end associate
    if(.not.ieee_is_finite(accum).or.accum<0)return
    if(.not.tick())return
    local%past_value=accum;local%earliest=earliest;local%found=found;local%old_count=size(indices);local%valid=.true.
    cache=local;report%valid=.true.;report%status=1
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)report%status=2
    end function
    ! SHAPE_INSERT
  end subroutine
