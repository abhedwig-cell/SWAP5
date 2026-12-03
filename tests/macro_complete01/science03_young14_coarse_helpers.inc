    subroutine coarse_clock_derivative(upper,ok)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(out)::upper
      logical,intent(out)::ok
      integer::scan0,idx0,id0
      real(real64)::span0,len0,def0,def1,moment0,momentb0,seed0,shape0,earliest
      real(real128)::accum,partial,frozen,factor,gamma0,pad
      logical::shape_valid,found
      upper=0;ok=.false.;accum=0;earliest=huge(1d0);found=.false.
      if(clock%error_allowance<0.or.clock%error_allowance>2d-15)return
      associate(h=>candidate%material_history)
        do scan0=1,scan_count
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
