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
