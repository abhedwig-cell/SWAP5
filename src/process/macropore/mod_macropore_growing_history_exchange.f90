module mod_macropore_growing_history_exchange
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_value_t,evaluate_material_age_cache
  implicit none
  private
  type,public::macropore_growing_exchange_result_t
    character(32)::failure_stage='input-contract'
    logical::valid=.false.
    logical::zero_new_material=.false.
    logical::refined_old_support_bound=.false.
    logical::uniform_initial_max_integrated=.false.
    integer::status=0,work_used=0,birth_queries=0,cut_iterations=0,cut_refusal=0,cut_fallbacks=0
    real(real64)::reference=0,rate_cm_per_day=0,darcy_rate_cm_per_day=0,young_excess_cm_per_day=0
    real(real64)::initial_excess_cm_per_day=0
    real(real64)::clock_derivative_upper=0,old_darcy_margin=0,cut_derivative_margin=0,cut_root_age=0
    real(real64)::old_support_min_age_days=0
    real(real64)::rate_cache_error_cm_per_day=0
  end type
  public::evaluate_growing_history_exchange
contains
  subroutine evaluate_growing_history_exchange(candidate,config,node,domain,matrix_head_cm,macro_head_bottom_cm, &
      conductivity_cm_per_day,shape_factor,parallel_factor,flux_nodes,flux_weights,result,work_limit,prefix_cache,frame_indices)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,domain
    real(real64),intent(in)::matrix_head_cm,macro_head_bottom_cm,conductivity_cm_per_day,shape_factor,parallel_factor
    real(real64),intent(in)::flux_nodes(:),flux_weights(:)
    type(macropore_growing_exchange_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(material_age_cache_t),intent(in),optional::prefix_cache
    integer,intent(in),optional::frame_indices(:)
    type(macropore_history_reference_result_t)::clock,birth_clock
    integer::limit,last,first,i,j,id,nq,remaining,iteration,scan,scan_count
    real(real64)::now,begin,dt,wet,oldwet,newwidth,speed,theta,d,d0,normal,alpha,smax,cell_height,diam,C,gamma,A,Dcoef
    real(real64)::moisture,base,Lold,Lnew,Lmax,M2,M2b,initial_S0,age,coefficient,u,deficit,S0,duration,width
    real(real64)::dmin,dmax,delta,margin,Tcurrent,cut,fl,fh,lo,hi,mid,fm,square,trial,ft,integral,value
    real(real64)::reference_error,new_reference_upper,old_youngest,old_age,old_phi_upper,birth_reference_lower
    real(real64)::initial_gap,initial_phi,initial_a,initial_b,initial_error
    logical::alive
    result=macropore_growing_exchange_result_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.candidate%ready())return
    if(.not.allocated(candidate%material_history))return
    if(node<1.or.node>candidate%num_nodes.or.domain<1.or.domain>candidate%num_domains)return
    if(.not.all(ieee_is_finite([matrix_head_cm,macro_head_bottom_cm,conductivity_cm_per_day,shape_factor,parallel_factor])))return
    if(matrix_head_cm>0.or.conductivity_cm_per_day<=0.or.shape_factor<=0.or.parallel_factor<0.or.parallel_factor>1)return
    nq=size(flux_nodes)
    if(nq<1.or.nq>64.or.size(flux_weights)/=nq)return
    if(.not.all(ieee_is_finite(flux_nodes)).or..not.all(ieee_is_finite(flux_weights)))return
    if(any(abs(flux_nodes)>=1).or.any(flux_weights<=0).or.abs(sum(flux_weights)-2)>32*nq*epsilon(1d0))return
    associate(h=>candidate%material_history)
      now=h%accepted_day
      result%failure_stage='history-reference'
      call evaluate_history_reference(h,config,node,now,2d-15,clock,limit,frame_indices)
      result%work_used=clock%work_used
      if(.not.clock%valid)then
        result%status=clock%status;return
      endif
      result%failure_stage='constant-geometry'
      if(.not.clock%constant_geometry)then
        result%status=3;return
      endif
      Tcurrent=clock%reference
      result%failure_stage='published-reference'
      if(abs(Tcurrent-h%common_reference(node))>max(clock%error_allowance,16*epsilon(1d0)*abs(Tcurrent)))return
      last=0;first=0
      scan_count=size(h%frames)
      if(present(frame_indices))scan_count=size(frame_indices)
      do scan=1,scan_count
        i=scan
        if(present(frame_indices))i=frame_indices(scan)
        if(i<1.or.i>size(h%frames))return
        if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))then
          if(present(frame_indices))return
          cycle
        endif
        if(first==0)first=i
        last=i
      enddo
      if(last==0)return
      associate(f=>h%frames(last))
        result%failure_stage='current-frame-contact'
        if(any(candidate%volume_domain_cp(:,node)/=f%capacity_end_cm))return
        begin=f%begin_day;dt=now-begin;theta=f%theta_end
        if(dt<=0)return
        wet=f%wet_upper_end_cm(domain);oldwet=f%wet_upper_begin_cm(domain)
        newwidth=wet-oldwet;speed=newwidth/dt
        cell_height=config%height_cm(node);diam=config%diameter_cm(node);C=sum(candidate%volume_domain_cp(:,node))
        if(macro_head_bottom_cm<wet.or.abs(candidate%water_domain_cp(domain,node)- &
          candidate%volume_domain_cp(domain,node)*min(cell_height,macro_head_bottom_cm)/cell_height)>2d-14)return
        if(wet==0.or.config%nominal_wall_fraction(domain,node)==0)then
          result%reference=Tcurrent;result%valid=.true.;result%status=1;return
        endif
        result%failure_stage='point-law-input'
        normal=config%theta_s(node)-config%theta_r(node);alpha=config%sorptivity_alpha(node);smax=config%sorptivity_max(node)
        d=config%theta_s(node)-theta;d0=config%theta_s(node)-f%theta_begin
        if(matrix_head_cm==0.and.d==0.and.d0==0.and.Tcurrent==0.and.first==last)then
          ! One-sided nonlinear trial from a freshly opened zero seed. Its
          ! actual positive-age Phi is exactly zero on every support. The
          ! outer release gate never commits this provisional SAT endpoint.
          if(.not.tick())return
          Dcoef=8*shape_factor*config%nominal_wall_fraction(domain,node)*conductivity_cm_per_day/diam**2
          result%darcy_rate_cm_per_day=Dcoef*wet*(macro_head_bottom_cm-wet/2)
          if(.not.ieee_is_finite(result%darcy_rate_cm_per_day))return
          result%rate_cm_per_day=result%darcy_rate_cm_per_day;result%reference=0
          result%zero_new_material=all(f%wet_upper_end_cm==f%wet_upper_begin_cm)
          result%valid=.true.;result%status=1;return
        endif
        if(d<=0.or.alpha>1)return
        gamma=4*config%nominal_wall_fraction(domain,node)/diam*sqrt(1-C/cell_height)
        A=gamma*smax/normal**alpha
        moisture=parallel_factor+(1-parallel_factor)*(1-(d/normal)**alpha)
        Dcoef=8*shape_factor*config%nominal_wall_fraction(domain,node)*conductivity_cm_per_day/diam**2*moisture
        base=macro_head_bottom_cm-matrix_head_cm-wet
        if(.not.all(ieee_is_finite([A,Dcoef,base,gamma])))return
        if(min(A,Dcoef,base)<=0)return
        initial_S0=smax*((config%theta_s(node)-h%frames(first)%theta_begin)/normal)**alpha
        result%failure_stage='old-support-bound'
        old_youngest=h%activation_begin_day(node)
        Lold=0
        do id=1,candidate%num_domains
          if(.not.tick())return
          width=h%frames(first)%wet_upper_begin_cm(id)
          if(initial_S0>0.and.width>0)then
            age=begin-h%activation_begin_day(node)
            if(age<=0)then
              result%status=3;return
            endif
            Lold=Lold+(4*config%nominal_wall_fraction(id,node)/diam)*sqrt(1-C/cell_height)*initial_S0*width/ &
              (2*h%matrix_reference_volume_cm(node)*sqrt(age))
          endif
        enddo
        do scan=1,scan_count
          i=scan
          if(present(frame_indices))i=frame_indices(scan)
          if(i==last)exit
          associate(b=>h%frames(i))
            if(b%node/=node.or.b%activation_epoch/=h%activation_epoch(node))cycle
            duration=b%end_day-b%begin_day
            do id=1,candidate%num_domains
              width=b%wet_upper_end_cm(id)-b%wet_upper_begin_cm(id)
              if(width==0)cycle
              if(id==domain)old_youngest=max(old_youngest,b%end_day)
              do j=1,size(config%source_nodes)
                if(.not.tick())return
                u=(config%source_nodes(j)+1)/2;age=begin-b%end_day+duration*u*u
                if(age<=0)return
                deficit=(config%theta_s(node)-b%theta_begin)+ &
                  ((config%theta_s(node)-b%theta_end)-(config%theta_s(node)-b%theta_begin))*(1-u*u)
                S0=smax*(deficit/normal)**alpha
                coefficient=width*config%source_weights(j)*u*(4*config%nominal_wall_fraction(id,node)/diam)* &
                  sqrt(1-C/cell_height)*S0/h%matrix_reference_volume_cm(node)
                Lold=Lold+coefficient/(2*sqrt(age))
              enddo
            enddo
          end associate
        enddo
        old_age=now-old_youngest
        result%old_support_min_age_days=old_age
        result%old_darcy_margin=huge(1d0)
        if(oldwet>0)then
          if(old_age<=0)return
          old_phi_upper=A*(d+Tcurrent)**alpha/(2*sqrt(old_age))
          result%old_darcy_margin=Dcoef*(macro_head_bottom_cm-matrix_head_cm-oldwet)-old_phi_upper
          if(result%old_darcy_margin<=0.and.initial_S0==0d0.and. &
             oldwet==h%frames(first)%wet_upper_begin_cm(domain))then
            ! Inherited support at theta_s has one activation age/reference,
            ! even when its physical wet births precede this activation.
            ! Integrate its true pointwise max exactly instead of demanding
            ! a false all-Darcy condition. Past-grown cohorts still require
            ! their original bound; this branch cannot swallow those cohorts.
            if(.not.tick())return
            initial_gap=d+Tcurrent
            if(clock%error_allowance>=initial_gap)then
              result%status=3;return
            endif
            initial_phi=A*initial_gap**alpha/(2*sqrt(now-h%activation_begin_day(node)))
            initial_b=initial_phi-Dcoef*((macro_head_bottom_cm-oldwet)-matrix_head_cm)
            initial_a=initial_b-Dcoef*oldwet
            if(initial_a>=0)then
              result%initial_excess_cm_per_day=oldwet*initial_a+Dcoef*oldwet**2/2
            else if(initial_b>0)then
              result%initial_excess_cm_per_day=initial_b**2/(2*Dcoef)
            endif
            initial_error=oldwet*A*alpha*(initial_gap-clock%error_allowance)**(alpha-1)* &
              clock%error_allowance/(2*sqrt(now-h%activation_begin_day(node)))
            result%rate_cache_error_cm_per_day=initial_error+64*epsilon(1d0)* &
              (oldwet*abs(initial_phi)+result%initial_excess_cm_per_day)
            if(.not.all(ieee_is_finite([result%initial_excess_cm_per_day,result%rate_cache_error_cm_per_day])))return
            result%uniform_initial_max_integrated=.true.
          endif
          if(result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then
            ! The cheap bound combines the youngest age with birth reference
            ! zero. If inconclusive, bound each actual surviving birth frame:
            ! constant geometry makes T nondecreasing, so T(birth)>=T(begin).
            ! This changes no point law or source recipe. All fresh native
            ! reference queries consume this proposal's remaining budget.
            result%refined_old_support_bound=.true.
            old_phi_upper=0
            if(h%frames(first)%wet_upper_begin_cm(domain)>0) &
              old_phi_upper=A*(d+Tcurrent)**alpha/(2*sqrt(now-h%activation_begin_day(node)))
            do scan=1,scan_count
              i=scan
              if(present(frame_indices))i=frame_indices(scan)
              if(i==last)exit
              if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
              if(h%frames(i)%wet_upper_end_cm(domain)==h%frames(i)%wet_upper_begin_cm(domain))cycle
              if(.not.tick())return
              remaining=limit-result%work_used
              if(remaining<=0)then
                result%status=2;return
              endif
              call evaluate_history_reference(h,config,node,h%frames(i)%begin_day,2d-15,birth_clock,remaining,frame_indices)
              result%work_used=result%work_used+birth_clock%work_used
              if(.not.birth_clock%valid)then
                result%status=birth_clock%status;return
              endif
              birth_reference_lower=max(0d0,birth_clock%reference-birth_clock%error_allowance)
              age=now-h%frames(i)%end_day
              if(age<=0)return
              old_phi_upper=max(old_phi_upper,A*(max(0d0,d+Tcurrent-birth_reference_lower))**alpha/(2*sqrt(age)))
            enddo
            result%old_darcy_margin=Dcoef*(macro_head_bottom_cm-matrix_head_cm-oldwet)-old_phi_upper
          endif
        endif
        if(all(f%wet_upper_end_cm==f%wet_upper_begin_cm))then
          ! There is no current-born material in this cell. Its young
          ! integral is exactly zero regardless of current theta variation.
          ! Old support is either Darcy-dominated or integrated exactly by
          ! the uniform inherited-support branch above.
          result%clock_derivative_upper=Lold
          if(.not.ieee_is_finite(Lold).or. &
             (result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated))then
            result%status=3;return
          endif
          result%darcy_rate_cm_per_day=Dcoef*wet*(macro_head_bottom_cm-matrix_head_cm-wet/2)
          result%rate_cm_per_day=result%darcy_rate_cm_per_day+result%initial_excess_cm_per_day;result%reference=Tcurrent
          result%zero_new_material=.true.;result%valid=.true.;result%status=1
          return
        endif
        result%failure_stage='young-derivative-bound'
        Lnew=0;M2=0;M2b=0
        do j=1,size(config%source_nodes)
          if(.not.tick())return
          u=(config%source_nodes(j)+1)/2
          M2=M2+config%source_weights(j)*u*u
          M2b=M2b+config%source_weights(j)*u*u*(1-u*u)
        enddo
        dmin=min(d0,d);dmax=max(d0,d);delta=abs(d-d0)
        if(dmin==0)then
          if(first/=last.or.d0/=0.or.initial_S0/=0)then
            result%status=3;return
          endif
          Lnew=(alpha+1.5d0)*Tcurrent/dt
        else
          margin=1.5d0-alpha*max(0d0,d0-d)/dmin
          if(margin<=0)then
            result%status=3;return
          endif
          do id=1,candidate%num_domains
            if(.not.tick())return
            width=f%wet_upper_end_cm(id)-f%wet_upper_begin_cm(id)
            Lnew=Lnew+(4*config%nominal_wall_fraction(id,node)/diam)*sqrt(1-C/cell_height)/ &
              h%matrix_reference_volume_cm(node)*(width/dt)*sqrt(dt)* &
              (1.5d0*smax*(dmax/normal)**alpha*M2+alpha*delta*smax/normal**alpha*dmin**(alpha-1)*M2b)
          enddo
        endif
        Lmax=Lold+Lnew
        if(.not.ieee_is_finite(Lmax))return
        result%clock_derivative_upper=Lmax
        result%cut_derivative_margin=Dcoef*base-A*alpha*sqrt(dt)*Lmax*d**(alpha-1)
        if(result%cut_derivative_margin<=0.or. &
           (result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated))then
          result%status=3;return
        endif
        if(present(prefix_cache))then
          result%failure_stage='prefix-cache-contract'
          if(.not.prefix_cache%matches(h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision,node, &
            h%activation_epoch(node),begin,now,.5d0))return
          new_reference_upper=0
          do id=1,candidate%num_domains
            width=f%wet_upper_end_cm(id)-f%wet_upper_begin_cm(id)
            new_reference_upper=new_reference_upper+(4*config%nominal_wall_fraction(id,node)/diam)*sqrt(1-C/cell_height)* &
              width/h%matrix_reference_volume_cm(node)*smax*(max(d0,d)/normal)**alpha*sqrt(dt)*M2
          enddo
          reference_error=prefix_cache%error_bound()+clock%error_allowance+128*epsilon(1d0)*abs(Tcurrent)+ &
            (64+2*candidate%num_domains*size(config%source_nodes))*epsilon(1d0)*new_reference_upper
          if(reference_error>=d)then
            result%status=3;return
          endif
          ! Positive part is 1-Lipschitz. Under the proven exact-cut margin,
          ! a perturbed cut cannot add more than this full root-age integral
          ! bound. This is the cache perturbation, not a quadrature proof.
          result%rate_cache_error_cm_per_day=result%rate_cache_error_cm_per_day+speed*sqrt(dt)* &
            (A*alpha*(d-reference_error)**(alpha-1)*reference_error+4d-20)
        endif
        result%failure_stage='young-cut'
        alive=.true.;lo=0;hi=sqrt(dt);fl=G(lo);fh=G(hi)
        if(.not.alive)return
        if(fh>=0)then
          cut=hi
        else
          cut=0
          do iteration=1,64
            result%cut_iterations=iteration
            if(hi-lo<=8*spacing((lo+hi)/2))then
              cut=(lo+hi)/2;exit
            endif
            mid=(lo+hi)/2;fm=G(mid)
            if(.not.alive)return
            if(abs(fm)<=2d-20)then
              cut=mid;exit
            endif
            square=fm*fm-fl*fh
            if(square<=0)then
              result%cut_refusal=1;return
            endif
            trial=mid+(mid-lo)*fm/sqrt(square)
            if(trial<=lo.or.trial>=hi)then
              ! A rounded Ridder point can coincide with a bracket endpoint
              ! even for a regular root. Keep the existing bracket tolerance
              ! and iteration/work caps; use the already evaluated midpoint.
              result%cut_fallbacks=result%cut_fallbacks+1
              if(fm>0)then
                lo=mid;fl=fm
              else
                hi=mid;fh=fm
              endif
              cycle
            endif
            ft=G(trial)
            if(.not.alive)return
            if(abs(ft)<=2d-20)then
              cut=trial;exit
            endif
            if(fm*ft<0)then
              if(mid<trial)then
                lo=mid;fl=fm;hi=trial;fh=ft
              else
                lo=trial;fl=ft;hi=mid;fh=fm
              endif
            else if(fl*ft<0)then
              hi=trial;fh=ft
            else
              lo=trial;fl=ft
            endif
            if(hi-lo<=8*spacing((lo+hi)/2))then
              cut=(lo+hi)/2;exit
            endif
          enddo
          if(cut==0)then
            result%status=3;return
          endif
        endif
        integral=0
        do j=1,nq
          value=G(cut*(flux_nodes(j)+1)/2)
          if(.not.alive)return
          integral=integral+cut*flux_weights(j)/2*max(value,0d0)
        enddo
        result%darcy_rate_cm_per_day=Dcoef*wet*(macro_head_bottom_cm-matrix_head_cm-wet/2)
        result%young_excess_cm_per_day=speed*integral
        result%rate_cm_per_day=result%darcy_rate_cm_per_day+result%young_excess_cm_per_day+result%initial_excess_cm_per_day
        result%reference=Tcurrent;result%cut_root_age=cut
        if(.not.all(ieee_is_finite([result%rate_cm_per_day,Lmax,cut])))return
        result%valid=.true.;result%status=1
      end associate
    end associate
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
    function G(root_age) result(value)
      real(real64),intent(in)::root_age
      real(real64)::value,birth,Tbirth,gap
      type(material_age_cache_value_t)::cached
      value=0
      if(.not.tick())then
        alive=.false.;return
      endif
      if(root_age==0)then
        Tbirth=Tcurrent
      else
        birth=max(begin,min(now,now-root_age*root_age))
        remaining=limit-result%work_used
        if(remaining==0)then
          result%work_used=result%work_used+1;result%status=2;alive=.false.;return
        endif
        if(present(prefix_cache))then
          associate(h=>candidate%material_history)
            call evaluate_material_age_cache(prefix_cache,h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision, &
              node,h%activation_epoch(node),birth,cached,remaining)
          end associate
          result%work_used=result%work_used+cached%work_used;result%birth_queries=result%birth_queries+1
          if(.not.cached%valid)then
            result%status=cached%status;alive=.false.;return
          endif
          Tbirth=cached%value+current_partial_reference(birth)
          if(.not.alive)return
        else
          call evaluate_history_reference(candidate%material_history,config,node,birth,2d-15,clock,remaining,frame_indices)
          result%work_used=result%work_used+clock%work_used;result%birth_queries=result%birth_queries+1
          if(.not.clock%valid)then
            result%status=clock%status;alive=.false.;return
          endif
          Tbirth=clock%reference
        endif
      endif
      gap=d+Tcurrent-Tbirth
      if(gap<=0)then
        result%cut_refusal=3
        alive=.false.;return
      endif
      value=A*gap**alpha-2*root_age*Dcoef*(base+speed*root_age*root_age)
    end function G

    function current_partial_reference(time) result(value)
      real(real64),intent(in)::time
      real(real64)::value,elapsed,source_width,v,birth_deficit,seed,gamma_id
      integer::id,j
      value=0;elapsed=time-begin
      if(elapsed==0)return
      associate(h=>candidate%material_history,f=>candidate%material_history%frames(last))
        do id=1,candidate%num_domains
          source_width=(f%wet_upper_end_cm(id)-f%wet_upper_begin_cm(id))*elapsed/dt
          if(source_width==0)cycle
          gamma_id=4*config%nominal_wall_fraction(id,node)/diam*sqrt(1-C/cell_height)
          do j=1,size(config%source_nodes)
            if(.not.tick())then
              alive=.false.;return
            endif
            v=(config%source_nodes(j)+1)/2
            birth_deficit=d0+(d-d0)*(elapsed/dt)*(1-v*v)
            seed=smax*(birth_deficit/normal)**alpha
            value=value+gamma_id*seed*(source_width*config%source_weights(j)*v)/h%matrix_reference_volume_cm(node)* &
              sqrt(elapsed*v*v)
          enddo
        enddo
      end associate
    end function current_partial_reference
  end subroutine evaluate_growing_history_exchange
end module mod_macropore_growing_history_exchange
