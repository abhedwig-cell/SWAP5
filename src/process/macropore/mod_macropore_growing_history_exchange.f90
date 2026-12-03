module mod_macropore_growing_history_exchange
  use,intrinsic::iso_fortran_env,only:real64,real128,error_unit
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference,history_reference_prefix_t,history_prefix_report_t, &
    prepare_history_reference_prefix,bind_history_reference_prefix
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_value_t,evaluate_material_age_cache
  use mod_macropore_past_begin_cache,only:past_begin_cache_t,past_begin_report_t,evaluate_cached_past_begins
  use mod_macropore_current_reference_receipt,only:current_reference_receipt_t,consume_current_reference_receipt
  implicit none
  private
  type,public::macropore_growing_exchange_result_t
    character(32)::failure_stage='input-contract'
    logical::valid=.false.
    logical::zero_new_material=.false.
    logical::refined_old_support_bound=.false.
    logical::uniform_initial_max_integrated=.false.
    logical::past_support_max_integrated=.false.
    integer::status=0,work_used=0,birth_queries=0,cut_iterations=0,cut_refusal=0,cut_fallbacks=0
    real(real64)::reference=0,rate_cm_per_day=0,darcy_rate_cm_per_day=0,young_excess_cm_per_day=0
    real(real64)::initial_excess_cm_per_day=0
    real(real64)::past_excess_cm_per_day=0,old_cut_derivative_margin=huge(1d0)
    real(real64)::clock_derivative_upper=0,old_darcy_margin=0,cut_derivative_margin=0,cut_root_age=0
    real(real64)::old_support_min_age_days=0
    real(real64)::rate_cache_error_cm_per_day=0
  end type
  type,public::growing_clock_prefix_t
    private
    logical::valid=.false.,found=.false.
    integer::old_count=0
    real(real128)::past_value=0
    real(real64)::earliest=huge(1d0)
    type(history_reference_prefix_t)::context
  end type
  public::prepare_growing_clock_prefix
  public::evaluate_growing_history_exchange
contains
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
    subroutine source_clock_shape_bounds(def0,def1,moment2,momentb,seed_moment,upper,ok)
      real(real64),intent(in)::def0,def1
      real(real64),intent(out)::moment2,momentb,seed_moment,upper
      logical,intent(out)::ok
      real(real64)::v,q,z,change,weight,positive_term,signed_term,qbegin,qend,scale,allowance
      integer::k
      moment2=0;momentb=0;seed_moment=0;upper=0;qend=0;scale=0;ok=.false.
      if(min(def0,def1)<0.or.alpha<=0.or.alpha>1)return
      change=def1-def0
      do k=1,size(config%source_nodes)
        if(.not.tick())return
        v=(config%source_nodes(k)+1)/2;q=1-v*v
        weight=config%source_weights(k)*v*v
        z=def0+change*q
        moment2=moment2+weight;momentb=momentb+weight*q
        seed_moment=seed_moment+weight*z**alpha
        if(min(def0,def1)==0)cycle
        positive_term=1.5d0*z**alpha
        signed_term=alpha*change*q*z**(alpha-1)
        qend=qend+weight*(positive_term+signed_term)
        scale=scale+weight*(abs(positive_term)+abs(signed_term))
      enddo
      ! Preserve the separate exact fresh-onset power branch. A terminal
      ! zero deficit is not certified by this positive-deficit proof.
      if(min(def0,def1)==0)then
        ok=.true.;return
      endif
      ! For the actual frozen source rule, Tnew(t)=C*t**1.5*sum(w*v²*z**alpha),
      ! z=def0+change*(t/span)*(1-v²). Its derivative is C*sqrt(t)*Q(t/span).
      ! Q'(r)=sum(w*v²*alpha*change*q*z**(alpha-2)*
      !                  (2.5*def0+(alpha+1.5)*change*r*q)).
      ! The bracket is positive for positive endpoints and 0<alpha<=1.
      ! Thus Q is monotone with sign(change); both bounds are endpoints.
      ! Signed endpoint contributions need not individually be positive.
      qbegin=1.5d0*def0**alpha*moment2
      allowance=128*epsilon(1d0)*(abs(qbegin)+scale)
      if(min(qbegin,qend)<=allowance)return
      upper=max(qbegin,qend)+allowance
      ok=ieee_is_finite(upper)
    end subroutine

  end subroutine

  subroutine evaluate_growing_history_exchange(candidate,config,node,domain,matrix_head_cm,macro_head_bottom_cm, &
      conductivity_cm_per_day,shape_factor,parallel_factor,flux_nodes,flux_weights,result,work_limit,prefix_cache,frame_indices,past_begin_cache,current_receipt,paid_prefix,bounded_source_enclosures,clock_prefix)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,domain
    real(real64),intent(in)::matrix_head_cm,macro_head_bottom_cm,conductivity_cm_per_day,shape_factor,parallel_factor
    real(real64),intent(in)::flux_nodes(:),flux_weights(:)
    type(macropore_growing_exchange_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(material_age_cache_t),intent(in),optional::prefix_cache
    integer,intent(in),optional::frame_indices(:)
    type(past_begin_cache_t),intent(inout),optional::past_begin_cache
    type(current_reference_receipt_t),intent(inout),optional::current_receipt
    integer,intent(in),optional::paid_prefix
    logical,intent(in),optional::bounded_source_enclosures
    type(growing_clock_prefix_t),intent(in),optional::clock_prefix
    logical::use_bounded_source
    integer::receipt_work
    logical::current_supplied
    type(past_begin_report_t)::past_batch
    logical::use_past_batch
    type(macropore_history_reference_result_t)::clock,birth_clock
    integer::limit,last,first,i,j,id,nq,remaining,iteration,scan,scan_count
    real(real64)::now,begin,dt,wet,oldwet,newwidth,speed,theta,d,d0,normal,alpha,smax,cell_height,diam,C,gamma,A,Dcoef
    real(real64)::moisture,base,Lold,Lnew,Lmax,M2,M2b,initial_S0,age,coefficient,u,deficit,S0,duration,width
    real(real64)::dmin,dmax,delta,margin,Tcurrent,cut,fl,fh,lo,hi,mid,fm,square,trial,ft,integral,value
    real(real64)::reference_error,new_reference_upper,old_youngest,old_age,old_phi_upper,birth_reference_lower
    real(real64)::initial_gap,initial_phi,initial_a,initial_b,initial_error
    real(real64)::old_begin,old_end,old_speed,old_wet_end,old_tau,old_Tend,old_Terror,old_query_error,old_round_scale
    real(real64)::old_clock_lipschitz
    real(real64)::shape_upper,shape_seed
    logical::nonzero_seed_static
    logical::global_old_ready,old_certified,old_enclosed
    real(real64)::global_old_clock
    logical::query_clock_bound_valid,young_boxed,young_full
    real(real64)::query_clock_bound,young_midpoint,young_allowance
    logical::alive,old_support_done,old_power_clock,old_integral_ok,shape_ok
    result=macropore_growing_exchange_result_t();limit=20000;old_support_done=.false.
    query_clock_bound_valid=.false.;query_clock_bound=0;reference_error=0
    global_old_ready=.false.;global_old_clock=0
    use_bounded_source=.false.
    if(present(bounded_source_enclosures))use_bounded_source=bounded_source_enclosures
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.candidate%ready())return
    if(.not.allocated(candidate%material_history))return
    if(candidate%material_history%schema==3)then
      result%status=3;result%failure_stage='contact-path-identity';return
    endif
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
      current_supplied=.false.;receipt_work=0
      if(present(current_receipt).and.present(paid_prefix).and.present(frame_indices))then
        if(current_receipt%ready())then
          call consume_current_reference_receipt(current_receipt,h,config,node,frame_indices,now,2d-15, &
            paid_prefix,clock,limit)
          receipt_work=clock%work_used
          if(clock%status==2)then
            result%work_used=receipt_work;result%status=2;return
          endif
          current_supplied=clock%valid
        endif
      endif
      if(current_supplied)then
        result%work_used=receipt_work
      else
        remaining=limit-receipt_work
        if(remaining<=0)then
          result%work_used=limit+1;result%status=2;return
        endif
        call evaluate_history_reference(h,config,node,now,2d-15,clock,remaining,frame_indices)
        result%work_used=receipt_work+clock%work_used
      endif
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
        if(clock%prefix_bound)then
          ! Fresh raw-reference evaluation/opaque receipt attests the exact
          ! immutable accepted-prefix slope at this same bound proposal point.
          if(.not.tick())return
          Lold=clock%old_clock_slope;old_youngest=clock%old_youngest_day
        else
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
        endif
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
            old_support_done=.true.
          endif
          if(result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then
            call certify_old_by_clock(old_certified)
            if(result%status==2)return
          endif
          if(use_bounded_source.and.global_old_ready.and.result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then
            call try_all_old_enclosures(old_enclosed)
            if(result%status==2)return
            if(old_enclosed)old_support_done=.true.
          endif
          if(result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated.and..not.old_support_done)then
            ! The cheap bound combines the youngest age with birth reference
            ! zero. If inconclusive, bound each actual surviving birth frame:
            ! constant geometry makes T nondecreasing, so T(birth)>=T(begin).
            ! This changes no point law or source recipe. All fresh native
            ! reference queries consume this proposal's remaining budget.
            result%refined_old_support_bound=.true.
            old_phi_upper=0
            if(h%frames(first)%wet_upper_begin_cm(domain)>0) &
              old_phi_upper=A*(d+Tcurrent)**alpha/(2*sqrt(now-h%activation_begin_day(node)))
            use_past_batch=.false.
            if(present(past_begin_cache).and.present(frame_indices))then
              if(past_begin_cache%ready())then
                remaining=limit-result%work_used
                if(remaining<=0)then
                  result%work_used=limit+1;result%status=2;return
                endif
                call evaluate_cached_past_begins(past_begin_cache,candidate,config,node,frame_indices,past_batch,remaining)
                result%work_used=result%work_used+past_batch%work_used
                if(past_batch%status==2)then
                  result%status=2;return
                endif
                ! An unavailable/mismatched context supplies no value. The
                ! original full path retains every already paid binding unit.
                use_past_batch=past_batch%valid
              endif
            endif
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
              if(use_past_batch)then
                birth_reference_lower=max(0d0,past_batch%reference(scan)-past_batch%error(scan))
              else
                call evaluate_history_reference(h,config,node,h%frames(i)%begin_day,2d-15,birth_clock,remaining,frame_indices)
                result%work_used=result%work_used+birth_clock%work_used
                if(.not.birth_clock%valid)then
                  result%status=birth_clock%status;return
                endif
                birth_reference_lower=max(0d0,birth_clock%reference-birth_clock%error_allowance)
              endif
              age=now-h%frames(i)%end_day
              if(age<=0)return
              old_phi_upper=max(old_phi_upper,A*(max(0d0,d+Tcurrent-birth_reference_lower))**alpha/(2*sqrt(age)))
            enddo
            result%old_darcy_margin=Dcoef*(macro_head_bottom_cm-matrix_head_cm-oldwet)-old_phi_upper
          endif
          nonzero_seed_static=.false.
          if(result%old_darcy_margin<=0.and..not.old_support_done.and.initial_S0>0)then
            nonzero_seed_static=.true.
            do id=1,candidate%num_domains
              if(.not.tick())return
              if(h%frames(first)%wet_upper_end_cm(id)/=h%frames(first)%wet_upper_begin_cm(id))nonzero_seed_static=.false.
            enddo
          endif
          if(result%old_darcy_margin<=0.and..not.old_support_done.and.(initial_S0==0.or.nonzero_seed_static))then
            result%failure_stage='past-support-integral'
            call integrate_past_support(old_integral_ok)
            if(.not.old_integral_ok)return
            old_support_done=.true.;result%past_support_max_integrated=.true.
          endif
        endif
        if(all(f%wet_upper_end_cm==f%wet_upper_begin_cm))then
          ! There is no current-born material in this cell. Its young
          ! integral is exactly zero regardless of current theta variation.
          ! Old support is either Darcy-dominated or integrated exactly by
          ! the uniform inherited-support branch above.
          result%clock_derivative_upper=Lold
          if(.not.ieee_is_finite(Lold).or. &
             (result%old_darcy_margin<=0.and..not.old_support_done))then
            result%status=3;return
          endif
          result%darcy_rate_cm_per_day=Dcoef*wet*(macro_head_bottom_cm-matrix_head_cm-wet/2)
          result%rate_cm_per_day=result%darcy_rate_cm_per_day+result%initial_excess_cm_per_day+ &
            result%past_excess_cm_per_day;result%reference=Tcurrent
          result%zero_new_material=.true.;result%valid=.true.;result%status=1
          return
        endif
        result%failure_stage='young-derivative-bound'
        Lnew=0
        call source_clock_shape_bounds(d0,d,M2,M2b,shape_seed,shape_upper,shape_ok)
        if(.not.shape_ok)then
          if(result%status/=2)result%status=3
          return
        endif
        dmin=min(d0,d);dmax=max(d0,d);delta=abs(d-d0)
        if(dmin==0)then
          if(first/=last.or.d0/=0.or.initial_S0/=0)then
            result%status=3;return
          endif
          Lnew=(alpha+1.5d0)*Tcurrent/dt
        else
          do id=1,candidate%num_domains
            if(.not.tick())return
            width=f%wet_upper_end_cm(id)-f%wet_upper_begin_cm(id)
            Lnew=Lnew+(4*config%nominal_wall_fraction(id,node)/diam)*sqrt(1-C/cell_height)/ &
              h%matrix_reference_volume_cm(node)*(width/dt)*sqrt(dt)* &
              smax/normal**alpha*shape_upper
          enddo
        endif
        Lmax=Lold+Lnew
        if(.not.ieee_is_finite(Lmax))return
        result%clock_derivative_upper=Lmax
        result%cut_derivative_margin=Dcoef*base-A*alpha*sqrt(dt)*Lmax*d**(alpha-1)
        if(result%cut_derivative_margin<=0.or. &
           (result%old_darcy_margin<=0.and..not.old_support_done))then
          call diagnose_young_bound('cut-monotonicity',result%cut_derivative_margin)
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
        young_boxed=.false.;young_full=.false.
        if(use_bounded_source.and.global_old_ready)then
          call enclose_current_young_cut(global_old_clock,reference_error,young_midpoint,young_allowance,young_full,young_boxed)
          if(result%status==2)return
        endif
        if(query_clock_bound_valid.or.young_boxed)then
          if(.not.young_boxed)then
          call enclose_current_young(query_clock_bound,reference_error,young_midpoint,young_allowance,young_full,young_boxed)
          endif
          if(result%status==2)return
          if(young_boxed)then
            result%young_excess_cm_per_day=young_midpoint
            result%rate_cache_error_cm_per_day=result%rate_cache_error_cm_per_day+young_allowance
            result%darcy_rate_cm_per_day=Dcoef*wet*(macro_head_bottom_cm-matrix_head_cm-wet/2)
            result%rate_cm_per_day=result%darcy_rate_cm_per_day+result%initial_excess_cm_per_day+ &
              result%past_excess_cm_per_day+result%young_excess_cm_per_day
            result%reference=Tcurrent;result%cut_root_age=0
            if(young_full)result%cut_root_age=sqrt(dt)
            if(.not.all(ieee_is_finite([result%rate_cm_per_day,result%rate_cache_error_cm_per_day])))return
            result%failure_stage='young-range-enclosed';result%valid=.true.;result%status=1;return
          endif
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
        result%rate_cm_per_day=result%darcy_rate_cm_per_day+result%young_excess_cm_per_day+ &
          result%initial_excess_cm_per_day+result%past_excess_cm_per_day
        result%reference=Tcurrent;result%cut_root_age=cut
        if(.not.all(ieee_is_finite([result%rate_cm_per_day,Lmax,cut])))return
        result%valid=.true.;result%status=1
      end associate
    end associate
  contains
    subroutine enclose_current_young(M,reference_allowance,midpoint,error,full_support,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::M,reference_allowance
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::full_support,boxed
      real(real128)::eps,time_pad,E,cut,phi_lower,phi_upper,Dmax,gmin,W,lower,upper,amount_error,pad
      real(real64)::lower64,upper64
      integer::q
      midpoint=0;error=0;boxed=.false.;full_support=.false.
      if(.not.ieee_is_finite(M).or.M<0.or.reference_allowance<0.or..not.ieee_is_finite(reference_allowance))return
      if(dt<=0.or.speed<=0.or.base<=0.or.Dcoef<=0.or.A<=0.or.d<=0)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128);cut=sqrt(real(dt,real128))
      time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      E=max(8.e-15_real128,real(reference_allowance,real128))+2._real128*real(M,real128)*time_pad+ &
        256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
      phi_lower=real(A,real128)*max(0._real128,real(d,real128)-E)**real(alpha,real128)
      phi_upper=real(A,real128)*(real(d,real128)+real(M,real128)*real(dt,real128)+E)**real(alpha,real128)
      Dmax=2._real128*cut*real(Dcoef,real128)*(real(base,real128)+real(speed,real128)*real(dt,real128))
      pad=512._real128*eps*(abs(phi_lower)+abs(Dmax))
      gmin=max(0._real128,phi_lower-Dmax-pad)
      W=0
      do q=1,nq
        if(.not.tick())return
        W=W+real(flux_weights(q),real128)
      enddo
      lower=real(speed,real128)*cut*gmin*min(1._real128,W/2._real128)*(1._real128-512._real128*eps)
      upper=real(speed,real128)*cut*phi_upper*max(1._real128,W/2._real128)*(1._real128+512._real128*eps)
      if(.not.ieee_is_finite(lower).or..not.ieee_is_finite(upper).or.lower<0.or.upper<lower)return
      if(upper>=real(huge(1d0),real128))return
      lower64=max(0d0,nearest(real(lower,real64),-1d0));upper64=nearest(real(upper,real64),1d0)
      midpoint=real((real(lower64,real128)+real(upper64,real128))/2._real128,real64)
      error=max(midpoint-lower64,upper64-midpoint)+128*epsilon(1d0)*(abs(midpoint)+abs(upper64))
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      full_support=gmin>0;boxed=.true.
    end subroutine

    subroutine enclose_current_young_cut(M,reference_allowance,midpoint,error,full_support,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::M,reference_allowance
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::full_support,boxed
      real(real128)::eps,time_pad,E,R,Plo,Phi,rl,rh,pad,v,glo,ghi,lower,upper,amount_error
      real(real64)::lower64,upper64
      integer::q
      midpoint=0;error=0;full_support=.false.;boxed=.false.
      if(.not.all(ieee_is_finite([M,reference_allowance])))return
      if(M<0.or.reference_allowance<0.or.alpha<=0.or.alpha>1)return
      if(dt<=0.or.speed<=0.or.base<=0.or.Dcoef<=0.or.A<=0.or.d<=0)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128);R=sqrt(real(dt,real128));pad=4096._real128*eps
      time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      E=max(8.e-15_real128,real(reference_allowance,real128))+2._real128*real(M,real128)*time_pad+ &
        256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
      if(real(d,real128)<=E)return
      Plo=real(A,real128)*(real(d,real128)-E)**real(alpha,real128)
      Phi=real(A,real128)*(real(d,real128)+real(M,real128)*real(dt,real128)+E)**real(alpha,real128)
      ! The exact pointwise root and every original finite solver exit are
      ! enclosed: residual<=2e-20 or an eight-spacing sign bracket. The
      ! all-point amplitude interval also covers rounded birth timestamps.
      rl=max(0._real128,min(R,(Plo-2.e-20_real128)/(2._real128*real(Dcoef,real128)* &
        (real(base,real128)+real(speed,real128)*real(dt,real128))))-16._real128*eps*R)*(1._real128-pad)
      rh=min(R,max(0._real128,(Phi+2.e-20_real128)/(2._real128*real(Dcoef,real128)* &
        real(base,real128)))+16._real128*eps*R)*(1._real128+pad)
      if(.not.all(ieee_is_finite([rl,rh,Plo,Phi])).or.rl<0.or.rh<rl)return
      lower=0;upper=0
      do q=1,nq
        if(.not.tick())return
        if(flux_weights(q)<=0.or.flux_nodes(q)<=-1.or.flux_nodes(q)>=1)return
        v=(real(flux_nodes(q),real128)+1._real128)/2._real128
        glo=Plo-2._real128*rh*v*real(Dcoef,real128)*(real(base,real128)+real(speed,real128)*(rh*v)**2)
        ghi=Phi-2._real128*rl*v*real(Dcoef,real128)*(real(base,real128)+real(speed,real128)*(rl*v)**2)
        lower=lower+real(speed,real128)*rl*real(flux_weights(q),real128)/2._real128*max(0._real128,glo)
        upper=upper+real(speed,real128)*rh*real(flux_weights(q),real128)/2._real128*max(0._real128,ghi)
      enddo
      lower=max(0._real128,lower*(1._real128-pad));upper=upper*(1._real128+pad)
      if(.not.all(ieee_is_finite([lower,upper])).or.lower<0.or.upper<lower.or.upper>=real(huge(1d0),real128))return
      lower64=max(0d0,nearest(real(lower,real64),-1d0));upper64=nearest(real(upper,real64),1d0)
      midpoint=real((real(lower64,real128)+real(upper64,real128))/2._real128,real64)
      error=max(midpoint-lower64,upper64-midpoint)+128*epsilon(1d0)*(abs(midpoint)+abs(upper64))
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      ! The outward lower cut is intentionally below R even when clipped.
      ! Certify full support from a strict all-point amplitude/Darcy gap.
      full_support=Plo>2._real128*R*real(Dcoef,real128)*(real(base,real128)+ &
        real(speed,real128)*real(dt,real128))*(1._real128+pad)+2.e-20_real128
      boxed=.true.
    end subroutine

    subroutine try_all_old_enclosures(enclosed)
      use,intrinsic::iso_fortran_env,only:real128
      logical,intent(out)::enclosed
      real(real128)::eps,time_pad,E,age,initial_bound,Dmin,amount_error
      real(real64)::past_sum,error_sum,extent,base_value,ratio,midpoint,allowance
      integer::sidx,idx
      logical::certified,boxed
      enclosed=.false.;past_sum=0;error_sum=0
      if(.not.global_old_ready.or.alpha<=0.or.alpha>1)return
      if(.not.all(ieee_is_finite([global_old_clock,clock%error_allowance])))return
      if(global_old_clock<0.or.clock%error_allowance<0.or.clock%error_allowance>2d-15)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128);time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      E=8.e-15_real128+2._real128*real(global_old_clock,real128)*time_pad+ &
        256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
      associate(h=>candidate%material_history)
        extent=h%frames(first)%wet_upper_begin_cm(domain)
        if(extent>0)then
          age=real(now-h%activation_begin_day(node),real128)-time_pad
          if(age<=0)return
          initial_bound=real(A,real128)*(real(d,real128)+real(Tcurrent,real128)+E)**real(alpha,real128)/(2._real128*sqrt(age))
          Dmin=real(Dcoef,real128)*(real(macro_head_bottom_cm,real128)-real(matrix_head_cm,real128)-real(extent,real128))- &
            512._real128*eps*real(Dcoef,real128)*(abs(real(macro_head_bottom_cm,real128))+ &
            abs(real(matrix_head_cm,real128))+abs(real(extent,real128)))
          if(.not.all(ieee_is_finite([initial_bound,Dmin])))return
          if(Dmin-initial_bound<=4096._real128*eps*(abs(Dmin)+abs(initial_bound)))return
        endif
        do sidx=1,scan_count
          idx=sidx
          if(present(frame_indices))idx=frame_indices(sidx)
          if(idx==last)exit
          if(h%frames(idx)%node/=node.or.h%frames(idx)%activation_epoch/=h%activation_epoch(node))cycle
          extent=h%frames(idx)%wet_upper_end_cm(domain)-h%frames(idx)%wet_upper_begin_cm(domain)
          if(extent==0)cycle
          if(.not.tick())return
          if(extent<0.or.h%frames(idx)%end_day<=h%frames(idx)%begin_day)return
          old_begin=h%frames(idx)%begin_day;old_end=h%frames(idx)%end_day
          old_wet_end=h%frames(idx)%wet_upper_end_cm(domain)
          old_tau=now-old_end;old_speed=extent/(old_end-old_begin)
          if(old_tau<=0)return
          base_value=(macro_head_bottom_cm-old_wet_end)-matrix_head_cm
          certified=coarse_whole_Darcy(global_old_clock,base_value,ratio)
          if(result%status==2)return
          if(certified)cycle
          call enclose_old_excess(ratio,base_value,extent,midpoint,allowance,boxed)
          if(result%status==2)return
          if(.not.boxed)return
          past_sum=past_sum+midpoint
          error_sum=error_sum+allowance+128*epsilon(1d0)*abs(past_sum)
        enddo
      end associate
      if(.not.all(ieee_is_finite([past_sum,error_sum])))return
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error_sum,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)return
      ! Only a complete supported proof publishes. Failed/unsupported attempts
      ! leave no partial source or error, while all work remains charged.
      result%initial_excess_cm_per_day=0;result%past_excess_cm_per_day=past_sum
      result%rate_cache_error_cm_per_day=result%rate_cache_error_cm_per_day+error_sum
      result%past_support_max_integrated=.true.;enclosed=.true.
    end subroutine

    subroutine certify_old_by_clock(certified)
      use,intrinsic::iso_fortran_env,only:real128
      logical,intent(out)::certified
      integer::id0,s0,i0
      logical::has_past
      real(real128)::eps,time_pad,E,xmin,xmax,earliest,latest,phi,bound,Dmin,age
      certified=.false.
      if(alpha<=0.or.alpha>1)return
      associate(h=>candidate%material_history)
        do id0=1,candidate%num_domains
          if(.not.tick())return
          if(h%frames(first)%wet_upper_begin_cm(id0)/=h%frames(first)%wet_upper_end_cm(id0))return
        enddo
        call coarse_clock_derivative(global_old_clock,global_old_ready)
        if(.not.global_old_ready)return
        eps=real(epsilon(1d0),real128);time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
        E=8.e-15_real128+2._real128*real(global_old_clock,real128)*time_pad+ &
          256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
        bound=0
        if(h%frames(first)%wet_upper_begin_cm(domain)>0)then
          if(.not.tick())return
          age=real(now-h%activation_begin_day(node),real128)-time_pad
          if(age<=0)return
          bound=real(A,real128)*(real(d,real128)+real(Tcurrent,real128)+E)**real(alpha,real128)/(2._real128*sqrt(age))
        endif
        has_past=.false.;earliest=huge(1._real128);latest=0
        do s0=1,scan_count
          i0=s0
          if(present(frame_indices))i0=frame_indices(s0)
          if(i0==last)exit
          if(.not.tick())return
          if(h%frames(i0)%node/=node.or.h%frames(i0)%activation_epoch/=h%activation_epoch(node))cycle
          if(h%frames(i0)%wet_upper_end_cm(domain)==h%frames(i0)%wet_upper_begin_cm(domain))cycle
          has_past=.true.;earliest=min(earliest,real(h%frames(i0)%begin_day,real128))
          latest=max(latest,real(h%frames(i0)%end_day,real128))
        enddo
        if(has_past)then
          xmin=real(now,real128)-latest-time_pad;xmax=real(now,real128)-earliest+time_pad
          if(xmin<=0.or.xmax<xmin)return
          if(.not.tick())return
          phi=real(A,real128)*(real(d,real128)+real(global_old_clock,real128)*xmin+E)**real(alpha,real128)/(2._real128*sqrt(xmin))
          bound=max(bound,phi)
          if(.not.tick())return
          phi=real(A,real128)*(real(d,real128)+real(global_old_clock,real128)*xmax+E)**real(alpha,real128)/(2._real128*sqrt(xmax))
          bound=max(bound,phi)
        endif
        if(.not.tick())return
        bound=bound*(1._real128+4096._real128*eps)
        Dmin=real(Dcoef,real128)*(real(macro_head_bottom_cm,real128)-real(matrix_head_cm,real128)-real(oldwet,real128))- &
          512._real128*eps*real(Dcoef,real128)*(abs(real(macro_head_bottom_cm,real128))+abs(real(matrix_head_cm,real128))+abs(real(oldwet,real128)))
        if(.not.ieee_is_finite(bound).or..not.ieee_is_finite(Dmin).or.bound<0)return
        if(Dmin-bound<=4096._real128*eps*(abs(Dmin)+abs(bound)))return
        result%old_darcy_margin=nearest(real(Dmin-bound,real64),-1d0)
        result%refined_old_support_bound=.true.;certified=.true.
      end associate
    end subroutine

    subroutine source_clock_shape_bounds(def0,def1,moment2,momentb,seed_moment,upper,ok)
      real(real64),intent(in)::def0,def1
      real(real64),intent(out)::moment2,momentb,seed_moment,upper
      logical,intent(out)::ok
      real(real64)::v,q,z,change,weight,positive_term,signed_term,qbegin,qend,scale,allowance
      integer::k
      moment2=0;momentb=0;seed_moment=0;upper=0;qend=0;scale=0;ok=.false.
      if(min(def0,def1)<0.or.alpha<=0.or.alpha>1)return
      change=def1-def0
      do k=1,size(config%source_nodes)
        if(.not.tick())return
        v=(config%source_nodes(k)+1)/2;q=1-v*v
        weight=config%source_weights(k)*v*v
        z=def0+change*q
        moment2=moment2+weight;momentb=momentb+weight*q
        seed_moment=seed_moment+weight*z**alpha
        if(min(def0,def1)==0)cycle
        positive_term=1.5d0*z**alpha
        signed_term=alpha*change*q*z**(alpha-1)
        qend=qend+weight*(positive_term+signed_term)
        scale=scale+weight*(abs(positive_term)+abs(signed_term))
      enddo
      ! Preserve the separate exact fresh-onset power branch. A terminal
      ! zero deficit is not certified by this positive-deficit proof.
      if(min(def0,def1)==0)then
        ok=.true.;return
      endif
      ! For the actual frozen source rule, Tnew(t)=C*t**1.5*sum(w*v²*z**alpha),
      ! z=def0+change*(t/span)*(1-v²). Its derivative is C*sqrt(t)*Q(t/span).
      ! Q'(r)=sum(w*v²*alpha*change*q*z**(alpha-2)*
      !                  (2.5*def0+(alpha+1.5)*change*r*q)).
      ! The bracket is positive for positive endpoints and 0<alpha<=1.
      ! Thus Q is monotone with sign(change); both bounds are endpoints.
      ! Signed endpoint contributions need not individually be positive.
      qbegin=1.5d0*def0**alpha*moment2
      allowance=128*epsilon(1d0)*(abs(qbegin)+scale)
      if(min(qbegin,qend)<=allowance)return
      upper=max(qbegin,qend)+allowance
      ok=ieee_is_finite(upper)
    end subroutine
    subroutine diagnose_young_bound(reason,bound)
      character(*),intent(in)::reason
      real(real64),intent(in)::bound
      character(8)::setting
      integer::env_status,idx,q
      call get_environment_variable('SWAP5_DIAG_YOUNG_BOUND',setting,status=env_status)
      if(env_status/=0.or.trim(setting)/='1')return
      write(error_unit,'(A,A)')'GROWING_YOUNG_REFUSAL ',reason
      write(error_unit,'(A,5I8,*(ES27.17,1X))')'GROWING_YOUNG_INPUT ',node,domain,first,last,result%work_used, &
        matrix_head_cm,macro_head_bottom_cm,begin,now,oldwet,wet,d0,d,alpha,normal,gamma,A,Dcoef,base,Tcurrent, &
        Lold,Lnew,M2,M2b,bound,cell_height,diam,C,candidate%material_history%matrix_reference_volume_cm(node), &
        conductivity_cm_per_day,shape_factor,parallel_factor,smax
      associate(h=>candidate%material_history)
        write(error_unit,'(A,7I20)')'GROWING_YOUNG_IDS ',h%physics_identity,h%source_rule_identity,h%lineage_id, &
          h%revision,h%activation_epoch(node),candidate%num_domains,candidate%num_nodes
        do idx=1,size(h%frames)
          associate(b=>h%frames(idx))
            if(b%node/=node.or.b%activation_epoch/=h%activation_epoch(node))cycle
            write(error_unit,'(A,3I20,*(ES27.17,1X))')'GROWING_YOUNG_FRAME ',b%node,b%activation_epoch,b%frame_id, &
              b%begin_day,b%end_day,b%theta_begin,b%theta_end,b%capacity_begin_cm,b%capacity_end_cm, &
              b%wet_lower_begin_cm,b%wet_lower_end_cm,b%wet_upper_begin_cm,b%wet_upper_end_cm
          end associate
        enddo
      end associate
      do q=1,size(config%source_nodes)
        write(error_unit,'(A,2ES27.17)')'GROWING_YOUNG_SOURCE_RULE ',config%source_nodes(q),config%source_weights(q)
      enddo
      do q=1,size(flux_nodes)
        write(error_unit,'(A,2ES27.17)')'GROWING_YOUNG_FLUX_RULE ',flux_nodes(q),flux_weights(q)
      enddo
    end subroutine
    subroutine integrate_past_support(ok)
      logical,intent(out)::ok
      type(macropore_history_reference_result_t)::at_end
      real(real64)::extent,phi0,edge0,edge1,bound,derivative,lower,upper,glo,ghi,middle,gm,root,quadrature
      real(real64)::radicand,point,gpoint
      real(real64)::source_error,lower_gap,old_base
      integer::sidx,idx,q,it,remain
      logical::bound_ok,coarse_ok,certified,boxed
      real(real64)::enclosed_mid,enclosed_error
      real(real64)::global_clock_bound,ratio
      ok=.false.
      coarse_ok=.false.;global_clock_bound=0
      if(nonzero_seed_static)then
        if(global_old_ready)then
          coarse_ok=.true.;global_clock_bound=global_old_clock
        else
        call coarse_clock_derivative(global_clock_bound,coarse_ok)
        endif
        if(result%status==2)return
        query_clock_bound_valid=coarse_ok;query_clock_bound=global_clock_bound
      endif
      associate(h=>candidate%material_history)
        extent=h%frames(first)%wet_upper_begin_cm(domain)
        if(extent>0)then
          if(.not.tick())return
          phi0=A*(d+Tcurrent)**alpha/(2*sqrt(now-h%activation_begin_day(node)))
          edge1=phi0-Dcoef*((macro_head_bottom_cm-extent)-matrix_head_cm);edge0=edge1-Dcoef*extent
          if(edge0>=0)then
            result%initial_excess_cm_per_day=extent*edge0+Dcoef*extent**2/2
          else if(edge1>0)then
            result%initial_excess_cm_per_day=edge1**2/(2*Dcoef)
          endif
          lower_gap=d+Tcurrent-clock%error_allowance
          if(lower_gap<=0)return
          result%rate_cache_error_cm_per_day=extent*A*alpha*lower_gap**(alpha-1)* &
            clock%error_allowance/(2*sqrt(now-h%activation_begin_day(node)))+ &
            64*epsilon(1d0)*(extent*abs(phi0)+result%initial_excess_cm_per_day)
          result%uniform_initial_max_integrated=.true.
        endif
        do sidx=1,scan_count
          idx=sidx
          if(present(frame_indices))idx=frame_indices(sidx)
          if(idx==last)exit
          if(h%frames(idx)%node/=node.or.h%frames(idx)%activation_epoch/=h%activation_epoch(node))cycle
          associate(b=>h%frames(idx))
            extent=b%wet_upper_end_cm(domain)-b%wet_upper_begin_cm(domain)
            if(extent==0)cycle
            if(.not.tick())return
            old_begin=b%begin_day;old_end=b%end_day;old_wet_end=b%wet_upper_end_cm(domain)
            old_tau=now-old_end;old_speed=extent/(old_end-old_begin)
            if(old_tau<=0)return
            old_base=(macro_head_bottom_cm-old_wet_end)-matrix_head_cm
            if(coarse_ok)then
              certified=coarse_whole_Darcy(global_clock_bound,old_base,ratio)
              if(result%status==2)return
              if(certified)cycle
              call enclose_old_excess(ratio,old_base,extent,enclosed_mid,enclosed_error,boxed)
              if(result%status==2)return
              if(boxed)then
                result%past_excess_cm_per_day=result%past_excess_cm_per_day+enclosed_mid
                result%rate_cache_error_cm_per_day=result%rate_cache_error_cm_per_day+enclosed_error+ &
                  128*epsilon(1d0)*abs(result%past_excess_cm_per_day)
                cycle
              endif
            endif
            bound=A*(d+Tcurrent)**alpha/(2*sqrt(old_tau))
            if(Dcoef*old_base>bound)cycle
            old_power_clock=idx==first
            old_Tend=0;old_Terror=0;old_query_error=0;old_round_scale=0
            if(old_power_clock)then
              remain=limit-result%work_used
              if(remain<=0)then
                result%work_used=limit+1;result%status=2;return
              endif
              call evaluate_history_reference(h,config,node,old_end,2d-15,at_end,remain,frame_indices)
              result%work_used=result%work_used+at_end%work_used
              if(.not.at_end%valid)then
                result%status=at_end%status;return
              endif
              old_Tend=at_end%reference;old_Terror=at_end%error_allowance
              derivative=(alpha+1.5d0)*(old_Tend+old_Terror)/(old_end-old_begin)
            else
              if(coarse_ok)then
                derivative=global_clock_bound
              else
                call interval_clock_bound(idx,derivative,bound_ok)
                if(.not.bound_ok)return
              endif
            endif
            old_clock_lipschitz=derivative
            bound=Dcoef*old_base-A*alpha*sqrt(now-old_begin)*derivative*d**(alpha-1)
            result%old_cut_derivative_margin=min(result%old_cut_derivative_margin,bound)
            if(bound<=0)then
              result%failure_stage='past-cut-derivative-bound';result%status=3;return
            endif
            alive=.true.;lower=sqrt(old_tau);upper=sqrt(now-old_begin)
            glo=old_G(lower);ghi=old_G(upper)
            if(.not.alive)return
            if(glo<=0)cycle
            root=upper
            if(ghi<0)then
              root=0
              do it=1,64
                middle=(lower+upper)/2;gm=old_G(middle)
                if(.not.alive)return
                if(abs(gm)<=2d-20)then
                  root=middle;exit
                endif
                ! Same safeguarded Ridder update as the young-cohort cut.
                ! Keep the actual sign bracket and all work/iteration limits.
                radicand=gm*gm-glo*ghi
                point=middle
                if(radicand>0)point=middle+(middle-lower)*gm/sqrt(radicand)
                if(point<=lower.or.point>=upper.or.point==middle)then
                  if(gm>0)then
                    lower=middle;glo=gm
                  else
                    upper=middle;ghi=gm
                  endif
                else
                  gpoint=old_G(point)
                  if(.not.alive)return
                  if(abs(gpoint)<=2d-20)then
                    root=point;exit
                  endif
                  if(gm*gpoint<0)then
                    if(middle<point)then
                      lower=middle;glo=gm;upper=point;ghi=gpoint
                    else
                      lower=point;glo=gpoint;upper=middle;ghi=gm
                    endif
                  else if(glo*gpoint<0)then
                    upper=point;ghi=gpoint
                  else
                    lower=point;glo=gpoint
                  endif
                endif
                if(upper-lower<=8*spacing((lower+upper)/2))then
                  root=(lower+upper)/2;exit
                endif
              enddo
              if(root==0)then
                result%status=3;result%failure_stage='past-cut-iterations';return
              endif
            endif
            lower=sqrt(old_tau);quadrature=0
            do q=1,nq
              gm=old_G(lower+(root-lower)*(flux_nodes(q)+1)/2)
              if(.not.alive)return
              quadrature=quadrature+(root-lower)*flux_weights(q)/2*max(gm,0d0)
            enddo
            result%past_excess_cm_per_day=result%past_excess_cm_per_day+old_speed*quadrature
            lower_gap=d-clock%error_allowance-old_query_error
            if(lower_gap<=0)then
              result%status=3;return
            endif
            source_error=old_speed*(sqrt(now-old_begin)-sqrt(old_tau))*A*alpha*lower_gap**(alpha-1)* &
              (clock%error_allowance+old_query_error)
            result%rate_cache_error_cm_per_day=result%rate_cache_error_cm_per_day+source_error+ &
              128*epsilon(1d0)*(abs(old_speed*quadrature)+ &
                old_speed*(sqrt(now-old_begin)-sqrt(old_tau))*old_round_scale)
          end associate
        enddo
      end associate
      if(.not.all(ieee_is_finite([result%past_excess_cm_per_day,result%rate_cache_error_cm_per_day])))return
      ok=.true.
    end subroutine

    subroutine enclose_old_excess(ratio,base_value,extent,midpoint,error,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::ratio,base_value,extent
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::boxed
      real(real128)::eps,time_pad,measure,Dmax,Qfac,W,WX,Bmax,amount_error
      real(real64)::Bup
      integer::q
      boxed=.false.;midpoint=0;error=0
      if(.not.ieee_is_finite(ratio).or.ratio<1.or.ratio==huge(1d0))return
      if(extent<=0.or.old_speed<=0)return
      eps=real(epsilon(1d0),real128);time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      W=0;WX=0
      do q=1,nq
        if(.not.tick())return
        W=W+real(flux_weights(q),real128);WX=WX+real(flux_weights(q),real128)*real(flux_nodes(q),real128)
      enddo
      if(.not.tick())return
      ! Positive quadrature of2u at any cut has a support-measure factor
      ! <=(sumw+abs(sumw*x))/2. Include continuous support measure as well.
      Qfac=max(1._real128,(W+abs(WX))/2._real128)*(1._real128+512._real128*eps)
      measure=real(extent,real128)+2._real128*real(old_speed,real128)*time_pad
      Dmax=real(Dcoef,real128)*(real(base_value,real128)+real(extent,real128)+ &
        2._real128*real(old_speed,real128)*time_pad+256._real128*eps* &
        (abs(real(macro_head_bottom_cm,real128))+abs(real(matrix_head_cm,real128))+abs(real(old_wet_end,real128))))
      if(Dmax<=0.or.measure<=0)return
      Bmax=measure*(real(ratio,real128)-1._real128)*Dmax*Qfac*(1._real128+512._real128*eps)
      if(.not.ieee_is_finite(Bmax).or.Bmax<0.or.Bmax>=real(huge(1d0),real128))return
      Bup=nearest(real(Bmax,real64),1d0);midpoint=Bup/2
      error=max(midpoint,Bup-midpoint)+128*epsilon(1d0)*abs(midpoint)
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      boxed=.true.
    end subroutine

    subroutine coarse_clock_derivative(upper,ok)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(out)::upper
      logical,intent(out)::ok
      integer::scan0,idx0,id0,scan_first,cache_remaining
      type(history_prefix_report_t)::cache_bound
      real(real64)::span0,len0,def0,def1,moment0,momentb0,seed0,shape0,earliest
      real(real128)::accum,partial,frozen,factor,gamma0,pad
      logical::shape_valid,found
      upper=0;ok=.false.;accum=0;earliest=huge(1d0);found=.false.
      if(clock%error_allowance<0.or.clock%error_allowance>2d-15)return
      scan_first=1
      if(use_bounded_source.and.present(clock_prefix).and.present(frame_indices))then
        if(clock_prefix%valid)then
          cache_remaining=limit-result%work_used
          if(cache_remaining<=0)then
            result%work_used=limit+1;result%status=2;return
          endif
          call bind_history_reference_prefix(clock_prefix%context,candidate%material_history,config,node, &
            frame_indices,cache_bound,cache_remaining)
          result%work_used=result%work_used+cache_bound%work_used
          if(cache_bound%status==2)then
            result%status=2;return
          endif
          if(cache_bound%valid)then
            if(.not.tick())return
            accum=clock_prefix%past_value;earliest=clock_prefix%earliest;found=clock_prefix%found
            scan_first=clock_prefix%old_count+1
          endif
        endif
      endif
      associate(h=>candidate%material_history)
        do scan0=scan_first,scan_count
          idx0=scan0
          if(present(frame_indices))idx0=frame_indices(scan0)
          if(.not.tick())return
          if(h%frames(idx0)%node/=node.or.h%frames(idx0)%activation_epoch/=h%activation_epoch(node))cycle
          span0=h%frames(idx0)%end_day-h%frames(idx0)%begin_day
          do id0=1,candidate%num_domains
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
              (real(normal,real128)**real(alpha,real128)*real(h%matrix_reference_volume_cm(node),real128)* &
               sqrt(real(span0,real128)))
            partial=factor*real(shape0,real128)
            ! At a cohort's right endpoint every frozen positive atom has
            ! its largest subsequent derivative. Bound its normalized sum
            ! by max(deficit endpoints)^alpha * sum(weights)/2.
            frozen=factor*real(max(def0,def1),real128)**real(alpha,real128)* &
              (1._real128+32._real128*size(config%source_nodes)*epsilon(1d0))
            accum=accum+max(partial,frozen)
          enddo
        enddo
        if(.not.found)return
        do id0=1,candidate%num_domains
          if(.not.tick())return
          len0=h%frames(first)%wet_upper_begin_cm(id0)
          if(len0==0.or.initial_S0==0)cycle
          if(earliest<=h%activation_begin_day(node))return
          gamma0=4._real128*real(config%nominal_wall_fraction(id0,node),real128)/real(diam,real128)* &
            sqrt(1._real128-real(C,real128)/real(cell_height,real128))
          accum=accum+gamma0*real(len0,real128)*real(initial_S0,real128)/ &
            (2._real128*real(h%matrix_reference_volume_cm(node),real128)* &
             sqrt(real(earliest-h%activation_begin_day(node),real128)))
        enddo
      end associate
      pad=256._real128*epsilon(1d0)*(2._real128+real(scan_count,real128)*size(config%source_nodes))
      if(pad>=.25_real128.or..not.ieee_is_finite(accum).or.accum<0)return
      accum=accum/(1._real128-pad)
      if(accum>=real(huge(1d0),real128))return
      upper=nearest(real(accum,real64),1d0);ok=ieee_is_finite(upper)
    end subroutine

    logical function coarse_whole_Darcy(M,base_value,ratio) result(certified)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::M,base_value
      real(real64),intent(out)::ratio
      real(real128)::eps,time_pad,xmin,base0,q0,E,s0,v,a0,b0,c0,bscale,r
      certified=.false.;ratio=huge(1d0)
      if(.not.tick())return
      if(.not.ieee_is_finite(M).or.M<0)return
      eps=real(epsilon(1d0),real128);v=real(old_speed,real128)
      time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      xmin=real(old_tau,real128)-time_pad
      if(xmin<=0.or.v<=0)return
      base0=real(base_value,real128)-2._real128*v*time_pad-256._real128*eps* &
        (abs(real(macro_head_bottom_cm,real128))+abs(real(matrix_head_cm,real128))+abs(real(old_wet_end,real128)))
      q0=base0-v*real(old_tau,real128)
      if(q0<=256._real128*eps*(abs(base0)+abs(v*real(old_tau,real128))))return
      ! Valid raw reference results each satisfy their literal2e-15 budget.
      ! Widen both references and the rounded root-age/birth-time mapping.
      E=8.e-15_real128+2._real128*real(M,real128)*time_pad+256._real128*eps* &
        (abs(real(Tcurrent,real128))+8.e-15_real128)
      s0=real(d,real128)+E
      a0=real(M,real128)*v*(2._real128*real(alpha,real128)-3._real128)
      b0=real(M,real128)*q0*(2._real128*real(alpha,real128)-1._real128)-3._real128*s0*v
      c0=-s0*q0
      bscale=abs(real(M,real128)*q0*(2._real128*real(alpha,real128)-1._real128))+abs(3._real128*s0*v)
      if(a0>=0.or.b0>=-256._real128*eps*bscale.or.c0>=0)return
      if(base0+v*(xmin-real(old_tau,real128))<=0)return
      r=real(A,real128)*(s0+real(M,real128)*xmin)**real(alpha,real128)/ &
        (2._real128*sqrt(xmin)*real(Dcoef,real128)*(base0+v*(xmin-real(old_tau,real128))))
      if(.not.ieee_is_finite(r).or.r<0.or.r>=real(huge(1d0),real128))return
      r=r*(1._real128+512._real128*eps)
      ratio=nearest(real(r,real64),1d0)
      certified=r<1._real128-512._real128*eps
    end function

    function old_G(root_age) result(value)
      real(real64),intent(in)::root_age
      real(real64)::value,birth,fraction,Tbirth,phi_term,darcy_term,query_allowance
      type(macropore_history_reference_result_t)::r
      integer::remaining_old
      value=0
      if(.not.tick())then
        alive=.false.;return
      endif
      birth=max(old_begin,min(old_end,now-root_age*root_age))
      if(old_power_clock)then
        fraction=(birth-old_begin)/(old_end-old_begin)
        Tbirth=old_Tend*fraction**(alpha+1.5d0)
        query_allowance=old_Terror+64*epsilon(1d0)*abs(Tbirth)
      else
        remaining_old=limit-result%work_used
        if(remaining_old<=0)then
          result%work_used=limit+1;result%status=2;alive=.false.;return
        endif
        call evaluate_history_reference(candidate%material_history,config,node,birth,2d-15,r,remaining_old,frame_indices)
        result%work_used=result%work_used+r%work_used;result%birth_queries=result%birth_queries+1
        if(.not.r%valid)then
          result%status=r%status;alive=.false.;return
        endif
        Tbirth=r%reference;query_allowance=r%error_allowance
      endif
      old_query_error=max(old_query_error,query_allowance+old_clock_lipschitz*8*epsilon(1d0)*max(1d0,abs(now)))
      if(d+Tcurrent-Tbirth<=0)then
        result%status=3;alive=.false.;return
      endif
      phi_term=A*(d+Tcurrent-Tbirth)**alpha
      darcy_term=2*root_age*Dcoef* &
        (((macro_head_bottom_cm-old_wet_end)-matrix_head_cm)+old_speed*(root_age*root_age-old_tau))
      old_round_scale=max(old_round_scale,abs(phi_term)+abs(darcy_term));value=phi_term-darcy_term
    end function

    subroutine interval_clock_bound(target,upper,ok)
      integer,intent(in)::target
      real(real64),intent(out)::upper
      logical,intent(out)::ok
      integer::sidx,idx,id,q
      real(real64)::anchor,span,len,v,seed,coef,age0,gamma_id,def0,def1,dlo,moment2,momentb,local_new,shape_max
      logical::shape_valid
      upper=0;ok=.false.
      associate(h=>candidate%material_history)
        anchor=h%frames(target)%begin_day
        if(initial_S0>0)then
          do id=1,candidate%num_domains
            if(.not.tick())return
            len=h%frames(first)%wet_upper_begin_cm(id)
            if(len==0)cycle
            age0=anchor-h%activation_begin_day(node)
            if(age0<=0)then
              result%failure_stage='initial-seed-derivative-bound';result%status=3;return
            endif
            gamma_id=4*config%nominal_wall_fraction(id,node)/diam*sqrt(1-C/cell_height)
            upper=upper+gamma_id*len*initial_S0/(2*h%matrix_reference_volume_cm(node)*sqrt(age0))
          enddo
        endif
        do sidx=1,scan_count
          idx=sidx
          if(present(frame_indices))idx=frame_indices(sidx)
          if(h%frames(idx)%node/=node.or.h%frames(idx)%activation_epoch/=h%activation_epoch(node))cycle
          span=h%frames(idx)%end_day-h%frames(idx)%begin_day
          do id=1,candidate%num_domains
            len=h%frames(idx)%wet_upper_end_cm(id)-h%frames(idx)%wet_upper_begin_cm(id)
            if(len==0)cycle
            gamma_id=4*config%nominal_wall_fraction(id,node)/diam*sqrt(1-C/cell_height)
            def0=config%theta_s(node)-h%frames(idx)%theta_begin
            def1=config%theta_s(node)-h%frames(idx)%theta_end
            if(idx==target)then
              dlo=min(def0,def1)
              call source_clock_shape_bounds(def0,def1,moment2,momentb,local_new,shape_max,shape_valid)
              if(.not.shape_valid)then
                if(result%status/=2)result%status=3
                return
              endif
              if(dlo==0)then
                if(def0/=0)then
                  result%status=3;return
                endif
                upper=upper+(alpha+1.5d0)*gamma_id*len*smax/normal**alpha*sqrt(span)*local_new/ &
                  (h%matrix_reference_volume_cm(node)*span)
              else
                upper=upper+gamma_id/h%matrix_reference_volume_cm(node)*(len/span)*sqrt(span)*smax/normal**alpha* &
                  shape_max
              endif
            else
              do q=1,size(config%source_nodes)
                if(.not.tick())return
                v=(config%source_nodes(q)+1)/2;age0=anchor-h%frames(idx)%end_day+span*v*v
                if(age0<=0)return
                seed=smax*((def0+(def1-def0)*(1-v*v))/normal)**alpha
                coef=gamma_id*len*config%source_weights(q)*v*seed/h%matrix_reference_volume_cm(node)
                upper=upper+coef/(2*sqrt(age0))
              enddo
            endif
          enddo
          if(idx==target)exit
        enddo
      end associate
      ok=ieee_is_finite(upper)
    end subroutine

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
