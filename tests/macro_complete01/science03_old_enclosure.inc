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
