module mod_macropore_reversal_history
  use,intrinsic::iso_fortran_env,only:int64,real128
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference,only:pooled_reference_context_t,pooled_reference_report_t,prepare_pooled_reference
  use mod_macropore_reference_disc
  use mod_macropore_reversal_kernel
  implicit none
  private
  ! Read-only selected original history binding, not a native reference
  ! publication. R parametrizes birth=2-R**2, stop=2+R**2. No domain
  ! support, wall measure or water amount is inferred from this coordinate.
  type,public::reversal_history_t
    private
    logical::valid=.false.
    type(reversal_kernel_t)::kernel
    type(reference_disc_t)::theta_peak,theta_slope,theta_s,theta_range,smax
    real(real128)::alpha=0
  end type
  public::prepare_reversal_history,evaluate_reversal_cohort,validate_reversal_source_family
contains
  subroutine prepare_reversal_history(state,config,node,history,result,work_limit)
    type(macropore_continuation_state_t),intent(in)::state
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,work_limit
    type(reversal_history_t),intent(out)::history
    type(reversal_kernel_report_t),intent(out)::result
    call prepare_history_impl(state,config,node,history,result,work_limit,.true.)
  end subroutine
  subroutine validate_reversal_source_family(state,config,node,result,work_limit)
    type(macropore_continuation_state_t),intent(in)::state
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,work_limit
    type(reversal_kernel_report_t),intent(out)::result
    type(reversal_history_t)::unused
    call prepare_history_impl(state,config,node,unused,result,work_limit,.false.)
  end subroutine
  subroutine prepare_history_impl(state,config,node,history,result,work_limit,build_kernel)
    type(macropore_continuation_state_t),intent(in)::state
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,work_limit
    type(reversal_history_t),intent(out)::history
    type(reversal_kernel_report_t),intent(out)::result
    logical,intent(in)::build_kernel
    type(reversal_history_t)::local
    type(pooled_reference_context_t)::context
    type(pooled_reference_report_t)::prepared
    type(reversal_kernel_report_t)::part
    type(reference_disc_t)::c0,c1,gamma,beta,height
    integer::i,d,g,n,a,b
    history=reversal_history_t();result=reversal_kernel_report_t()
    if(work_limit<0.or.work_limit>20000)return
    call prepare_pooled_reference(state,config,node,context,prepared,work_limit,.false.)
    result%work_used=prepared%work_used;result%status=prepared%status
    if(.not.prepared%available)return
    result%status=3
    if(.not.pay(6))return
    associate(h=>state%material_history)
      ! Selected family only. Other families require their own support proof.
      if(node<1.or.node>2.or.h%schema/=3.or.h%num_nodes/=2.or.h%num_domains/=2)return
      if(size(h%patches)/=0.or.size(h%closed_epochs)/=0.or.size(h%frames)/=8)return
      if(h%accepted_day/=4.or.any(h%activation_begin_day/=0))return
      n=h%num_nodes
      do g=0,3
        do i=1,n
          if(.not.pay(1))return
          a=g*n+i
          if(h%frames(a)%node/=i.or.h%frames(a)%begin_day/=g.or.h%frames(a)%end_day/=g+1)return
          if(h%frames(a)%activation_epoch/=h%activation_epoch(i))return
        enddo
      enddo
      do i=1,n
        a=n+i;b=2*n+i
        do d=1,2
          ! Compare original binary64 representations before any arithmetic.
          if(.not.pay(8))return
          if(transfer(h%frames(a)%capacity_begin_cm(d),0_int64)/=transfer(h%frames(b)%capacity_end_cm(d),0_int64))return
          if(transfer(h%frames(a)%capacity_end_cm(d),0_int64)/=transfer(h%frames(b)%capacity_begin_cm(d),0_int64))return
          if(transfer(h%frames(a)%water_begin_cm(d),0_int64)/=transfer(h%frames(b)%water_end_cm(d),0_int64))return
          if(transfer(h%frames(a)%water_end_cm(d),0_int64)/=transfer(h%frames(b)%water_begin_cm(d),0_int64))return
          if(.not.pay(4))return
          if(transfer(h%frames(i)%capacity_begin_cm(d),0_int64)/=transfer(h%frames(i)%capacity_end_cm(d),0_int64))return
          if(transfer(h%frames(i)%water_begin_cm(d),0_int64)/=transfer(h%frames(i)%water_end_cm(d),0_int64))return
        enddo
      enddo
      c0=reference_disc(0._real128);c1=c0
      do d=1,2
        if(.not.pay(2))return
        c0=c0+real(h%frames(n+node)%capacity_begin_cm(d),real128)
        c1=c1+real(h%frames(n+node)%capacity_end_cm(d),real128)
      enddo
      height=reference_disc(real(config%height_cm(node),real128))
      gamma=1._real128-c1/height;beta=(c0-c1)/height
      if(.not.gamma%valid.or..not.beta%valid)return
      if(.not.pay(6))return
      local%theta_peak=reference_disc(real(h%frames(n+node)%theta_end,real128))
      local%theta_slope=local%theta_peak-real(h%frames(n+node)%theta_begin,real128)
      local%theta_s=reference_disc(real(config%theta_s(node),real128))
      local%theta_range=local%theta_s-real(config%theta_r(node),real128)
      local%smax=reference_disc(real(config%sorptivity_max(node),real128))
      local%alpha=real(config%sorptivity_alpha(node),real128)
    end associate
    if(.not.build_kernel)then
      result%status=reversal_geometry_status(gamma%c,beta%c,1._real128,gamma%r,beta%r)
      result%available=result%status==1
      ! A source-family validation never creates an evaluable cohort kernel.
      return
    endif
    call prepare_reversal_kernel(gamma%c,beta%c,1._real128,local%kernel,part,work_limit-result%work_used,gamma%r,beta%r)
    result%work_used=result%work_used+part%work_used;result%status=part%status
    if(.not.part%available)return
    local%valid=.true.;history=local;result%available=.true.;result%status=1
  contains
    logical function pay(fee)
      integer,intent(in)::fee
      pay=.false.
      if(result%work_used+fee>work_limit)then
        result%work_used=work_limit+1;result%status=2
      else
        result%work_used=result%work_used+fee;pay=.true.
      endif
    end function
  end subroutine

  subroutine evaluate_reversal_cohort(history,root,root_error,result,work_limit)
    type(reversal_history_t),intent(in)::history
    real(real128),intent(in)::root,root_error
    type(reversal_kernel_report_t),intent(out)::result
    integer,intent(in)::work_limit
    type(reversal_kernel_report_t)::part
    type(reference_disc_t)::r,deficit,s0,value
    result=reversal_kernel_report_t()
    if(work_limit<0.or.work_limit>20000.or..not.history%valid)return
    ! All parameter/source reads and final products are priced in the same
    ! caller-owned proposal budget. Failed calls expose no partial value.
    if(work_limit<8)then
      result%status=2;result%work_used=work_limit+1;return
    endif
    result%work_used=8
    call evaluate_reversal_kernel(history%kernel,root,root_error,part,work_limit-result%work_used)
    result%work_used=result%work_used+part%work_used;result%status=part%status
    if(.not.part%available)return
    r=reference_disc(root,root_error)
    ! The actual growth-birth theta, never the receding stop theta. This
    ! arrangement also preserves R**2 when 2-R**2 would round to 2.
    deficit=history%theta_s-history%theta_peak+history%theta_slope*r*r
    s0=history%smax*reference_disc_power(deficit/history%theta_range,history%alpha)
    value=s0*reference_disc(part%value,part%error_allowance)
    if(.not.value%valid)then
      result%status=4;return
    endif
    result%value=value%c;result%error_allowance=value%r
    result%available=.true.;result%status=1
  end subroutine
end module
