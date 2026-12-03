  subroutine try_group_birth_derivative_plan(context,report,limit,supported)
    use,intrinsic::iso_fortran_env,only:real128
    type(grown_arrival_context_t),intent(inout)::context
    type(material_age_cache_build_t),intent(inout)::report
    integer,intent(in)::limit
    logical,intent(out)::supported
    real(real64),allocatable::upper(:)
    real(real128),allocatable::mass(:),moment(:),amin(:),amax(:),ends(:)
    real(real64)::normal64,Cbase64
    real(real128)::alpha,eps,pad,seed,span,width,left,finish,previous_end,epoch
    real(real128)::d0,d1,delta,u,q,w,z,qa,qb,scale,post,term,variation,margin,own,value,amp,age,suffix
    real(real128)::older,latest,elapsed,mean,rho,bound,cmass,cmoment,cmin,cmax,shift
    integer::node,n,k,i,j,idx,first
    supported=.false.;node=context%owner_node;n=size(context%birth_frames)
    context%past_slope_ready=.false.
    if(.not.tick())return
    alpha=real(context%config%sorptivity_alpha(node),real128)
    if(.not.ieee_is_finite(alpha))return
    if(alpha<=.5_real128.or.alpha>=1._real128)return
    associate(h=>context%origin%material_history,cfg=>context%config)
      normal64=cfg%theta_s(node)-cfg%theta_r(node)
      Cbase64=context%birth_geometry*cfg%sorptivity_max(node)/normal64**cfg%sorptivity_alpha(node)/ &
        h%matrix_reference_volume_cm(node)
      if(.not.ieee_is_finite(Cbase64))return
      if(Cbase64<0)return
      seed=real(context%initial_birth_amplitude,real128);epoch=real(h%activation_begin_day(node),real128)
      if(.not.ieee_is_finite(seed))return
      if(seed<0)return
      allocate(upper(size(h%frames)));upper=0
      allocate(mass(n),moment(n),amin(n),amax(n),ends(n))
      eps=real(epsilon(1d0),real128);pad=(4096._real128+8._real128*20000._real128)*eps
      previous_end=-huge(1._real128);latest=0
      do k=1,n
        if(.not.tick())return
        i=context%birth_frames(k)
        associate(f=>h%frames(i))
          left=real(f%begin_day,real128);finish=real(f%end_day,real128)
          span=finish-left;width=real(f%wet_upper_end_cm(1),real128)-real(f%wet_upper_begin_cm(1),real128)
          if(span<=0.or.width<0.or.left<previous_end)return
          if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
          previous_end=finish
          older=latest;idx=k-2
          do while(idx>0)
            if(.not.tick())return
            if(mass(idx)>0)then
              elapsed=left-ends(idx);mean=moment(idx)/mass(idx)
              if(mean<amin(idx).or.mean>amax(idx).or.elapsed+amin(idx)<=0)return
              if(amax(idx)>amin(idx))then
                if(.not.tick())return
                rho=(mean-amin(idx))/(amax(idx)-amin(idx))
                ! x^(-1/2) is convex. The endpoint secant majorizes every
                ! positive frozen root in this chronological dyadic group.
                bound=mass(idx)*((1-rho)/(2*sqrt(elapsed+amin(idx)))+rho/(2*sqrt(elapsed+amax(idx))))
              else
                bound=mass(idx)/(2*sqrt(elapsed+amin(idx)))
              endif
              older=older+bound
            endif
            idx=idx-iand(idx,-idx)
          enddo
          if(width>0)then
            if(left<=epoch)return
            d0=real(cfg%theta_s(node)-f%theta_begin,real128)
            d1=real(cfg%theta_s(node)-f%theta_end,real128);delta=d1-d0
            if(d0<=0.or.d1<0)return
            qa=0;qb=0;scale=0;post=0
            do j=1,size(cfg%source_nodes)
              if(.not.tick())return
              u=real((cfg%source_nodes(j)+1d0)/2,real128);q=1-u*u;w=real(cfg%source_weights(j),real128)
              z=d0+delta*q
              if(z<=0.or.w<=0.or.u<=0.or.u>=1)return
              qa=qa+w*u*u*1.5_real128*d0**alpha
              term=1.5_real128*z**alpha;variation=alpha*delta*q*z**(alpha-1)
              qb=qb+w*u*u*(term+variation);scale=scale+w*u*u*(abs(term)+abs(variation))
              post=post+w*z**alpha/2
            enddo
            margin=128*eps*(abs(qa)+scale)
            if(min(qa,qb)<=margin)return
            own=real(Cbase64,real128)*width/sqrt(span)*max(max(qa,qb)+margin,post)
            if(.not.tick())return
            value=(seed/(2*sqrt(left-epoch))+own+older)*(1+pad)
            if(.not.ieee_is_finite(value).or.value<0.or.value>=real(huge(1d0),real128))return
            upper(i)=nearest(real(value,real64),1d0)
          endif
          cmass=0;cmoment=0;cmin=huge(1._real128);cmax=0;latest=0
          do j=1,size(cfg%source_nodes)
            if(.not.tick())return
            amp=real(context%birth_amplitude(j,k),real128);age=real(context%birth_age(j,k),real128)
            if(.not.ieee_is_finite(amp).or..not.ieee_is_finite(age))return
            if(amp<0)return
            if(amp==0)cycle
            if(age<=0)return
            cmass=cmass+amp;cmoment=cmoment+amp*age;cmin=min(cmin,age);cmax=max(cmax,age)
            latest=latest+amp/(2*sqrt(age))
          enddo
          first=k-iand(k,-k)+1;idx=k-1
          do while(idx>=first)
            if(.not.tick())return
            shift=finish-ends(idx)
            if(shift<0)return
            if(mass(idx)>0)then
              cmass=cmass+mass(idx);cmoment=cmoment+moment(idx)+mass(idx)*shift
              cmin=min(cmin,amin(idx)+shift);cmax=max(cmax,amax(idx)+shift)
            endif
            idx=idx-iand(idx,-idx)
          enddo
          if(.not.all(ieee_is_finite([cmass,cmoment,cmin,cmax,latest])))return
          mass(k)=cmass;moment(k)=cmoment;amin(k)=cmin;amax(k)=cmax;ends(k)=finish
        end associate
      enddo
      suffix=0
      do k=n,1,-1
        if(.not.tick())return
        i=context%birth_frames(k);suffix=max(suffix,real(upper(i),real128));upper(i)=real(suffix,real64)
      enddo
    end associate
    call move_alloc(upper,context%birth_slope_upper)
    context%past_slope_ready=.true.;supported=.true.
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)then
        report%valid=.false.;report%status=2
      endif
    end function
  end subroutine
