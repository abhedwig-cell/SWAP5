module mod_macropore_history_prefix_cache
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_build_t,build_material_age_cache
  implicit none
  private
  public::build_history_prefix_age_cache
contains
  subroutine build_history_prefix_age_cache(accepted,config,node,end_day,power,absolute_tolerance,cache,report,work_limit, &
      frame_indices,initial_matrix_theta,mean_absolute_tolerance,positive_roots_only)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::end_day,power,absolute_tolerance
    type(material_age_cache_t),intent(out)::cache
    type(material_age_cache_build_t),intent(out)::report
    integer,intent(in),optional::work_limit
    integer,intent(in),optional::frame_indices(:)
    real(real64),intent(in),optional::initial_matrix_theta
    real(real64),intent(in),optional::mean_absolute_tolerance
    logical,intent(in),optional::positive_roots_only
    type(macropore_history_reference_result_t)::reference
    type(material_age_cache_build_t)::built
    real(real64),allocatable::ages(:),weights(:)
    real(real64)::begin_day,normal,alpha,smax,height,diam,C,gamma,S0,width,duration,u,deficit,multiplier
    integer::limit,used,first,last,nsource,i,j,id,k,remaining,scan,scan_count
    report=material_age_cache_build_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.ieee_is_finite(end_day))return
    if(.not.accepted%ready())return
    if(.not.allocated(accepted%material_history))return
    if(node<1.or.node>accepted%num_nodes)return
    associate(h=>accepted%material_history)
      if(h%activation_epoch(node)==0)then
        report%status=3;return
      endif
      begin_day=h%accepted_day
      if(end_day<=begin_day.or.h%revision==huge(h%revision))return
      call evaluate_history_reference(h,config,node,begin_day,2d-15,reference,limit,frame_indices)
      used=reference%work_used;report%work_used=used
      if(.not.reference%valid)then
        report%status=reference%status;return
      endif
      if(begin_day==h%activation_begin_day(node))then
        ! ready() plus begin==accepted_day excludes a positive-duration
        ! current frame. The actual outer matrix tuple supplies the otherwise
        ! missing initial seed; a bare macro carrier cannot infer it.
        if(.not.present(initial_matrix_theta))return
        if(.not.ieee_is_finite(initial_matrix_theta))return
        if(initial_matrix_theta/=config%theta_s(node).or.h%common_reference(node)/=0)return
        if(present(frame_indices))then
          if(size(frame_indices)/=0)return
        endif
        if(.not.tick())return
        allocate(ages(0),weights(0));remaining=limit-used
        if(remaining==0)then
          report%status=2;return
        endif
        call build_material_age_cache(ages,weights,begin_day,end_day,power,absolute_tolerance, &
          h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision+1,node,h%activation_epoch(node),cache,built,remaining, &
          mean_absolute_tolerance,positive_roots_only)
        report=built;report%work_used=used+built%work_used;return
      endif
      if(.not.reference%constant_geometry)then
        report%status=3;return
      endif
      if(abs(reference%reference-h%common_reference(node))> &
        max(reference%error_allowance,16*epsilon(1d0)*abs(reference%reference)))return
      first=0;last=0;nsource=0
      scan_count=size(h%frames)
      if(present(frame_indices))scan_count=size(frame_indices)
      do scan=1,scan_count
        if(.not.tick())return
        i=scan
        if(present(frame_indices))i=frame_indices(scan)
        if(i<1.or.i>size(h%frames))return
        associate(f=>h%frames(i))
          if(f%node/=node.or.f%activation_epoch/=h%activation_epoch(node))cycle
          if(first==0)first=i
          last=i;nsource=nsource+size(config%source_nodes)*count(f%wet_upper_end_cm>f%wet_upper_begin_cm)
        end associate
      enddo
      if(first==0.or.last==0)return
      if(any(accepted%volume_domain_cp(:,node)/=h%frames(last)%capacity_end_cm))return
      normal=config%theta_s(node)-config%theta_r(node);alpha=config%sorptivity_alpha(node);smax=config%sorptivity_max(node)
      height=config%height_cm(node);diam=config%diameter_cm(node);C=sum(accepted%volume_domain_cp(:,node))
      S0=smax*((config%theta_s(node)-h%frames(first)%theta_begin)/normal)**alpha
      if(S0>0)nsource=nsource+count(h%frames(first)%wet_upper_begin_cm>0)
      if(nsource>20000)then
        report%status=2;return
      endif
      allocate(ages(nsource),weights(nsource));k=0
      multiplier=1
      if(power==-.5d0)multiplier=.5d0
      do id=1,accepted%num_domains
        width=h%frames(first)%wet_upper_begin_cm(id)
        if(width==0.or.S0==0)cycle
        if(.not.tick())return
        gamma=4*config%nominal_wall_fraction(id,node)/diam*sqrt(1-C/height)
        k=k+1;ages(k)=begin_day-h%activation_begin_day(node)
        weights(k)=multiplier*gamma*S0*width/h%matrix_reference_volume_cm(node)
      enddo
      do scan=1,scan_count
        i=scan
        if(present(frame_indices))i=frame_indices(scan)
        associate(f=>h%frames(i))
          if(f%node/=node.or.f%activation_epoch/=h%activation_epoch(node))cycle
          duration=f%end_day-f%begin_day
          do id=1,accepted%num_domains
            width=(f%wet_upper_end_cm(id)-f%wet_upper_begin_cm(id))*duration/duration
            if(width==0)cycle
            gamma=4*config%nominal_wall_fraction(id,node)/diam*sqrt(1-C/height)
            do j=1,size(config%source_nodes)
              if(.not.tick())return
              u=(config%source_nodes(j)+1)/2
              deficit=(config%theta_s(node)-f%theta_begin)+ &
                ((config%theta_s(node)-f%theta_end)-(config%theta_s(node)-f%theta_begin))*(1-u*u)
              S0=smax*(deficit/normal)**alpha
              k=k+1;ages(k)=begin_day-f%end_day+duration*u*u
              weights(k)=multiplier*gamma*S0*(width*config%source_weights(j)*u)/h%matrix_reference_volume_cm(node)
            enddo
          enddo
        end associate
      enddo
      if(k/=nsource)return
      remaining=limit-used
      if(remaining==0)then
        report%status=2;return
      endif
      ! A cache is scoped to the next proposal revision and its fixed horizon.
      ! It is scratch, not a replacement for accepted scientific/raw memory.
      call build_material_age_cache(ages,weights,begin_day,end_day,power,absolute_tolerance, &
        h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision+1,node,h%activation_epoch(node),cache,built,remaining, &
        mean_absolute_tolerance,positive_roots_only)
      report=built;report%work_used=used+built%work_used
    end associate
  contains
    logical function tick() result(ok)
      used=used+1;report%work_used=used;ok=used<=limit
      if(.not.ok)report%status=2
    end function
  end subroutine build_history_prefix_age_cache
end module mod_macropore_history_prefix_cache
