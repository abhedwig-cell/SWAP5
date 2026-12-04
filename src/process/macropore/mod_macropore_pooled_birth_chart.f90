submodule(mod_macropore_pooled_reference) pooled_birth_chart
  use mod_macropore_reference_disc
  implicit none
contains
  module procedure prepare_pooled_birth_chart
    type(pooled_birth_chart_t)::local
    type(pooled_contact_report_t)::part
    type(reference_disc_t)::A,B,C,D,K,entry,age,root,F0,F1
    real(real128)::raw(4),guard,span,w0,w1,c0,c1
    integer::g
    chart=pooled_birth_chart_t();result=pooled_reference_report_t()
    if(work_limit<1.or.work_limit>20000.or..not.context%valid)return
    if(domain<1.or.domain>context%domains.or..not.allocated(context%front_supported))return
    result%work_used=1;g=context%groups
    w0=real(context%front_water(domain,1,g),real128);w1=real(context%front_water(domain,2,g),real128)
    c0=real(context%front_capacity(domain,1,g),real128);c1=real(context%front_capacity(domain,2,g),real128)
    if(min(c0,c1)<=0.or.w1<=0.or..not.context%front_supported(domain,2,g))then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    if(result%work_used==work_limit)then
      result%work_used=work_limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT;return
    endif
    call pooled_contact_affine_point_coefficients(context%paths(domain,g),context%node,raw,guard,part,work_limit-result%work_used)
    result%work_used=result%work_used+part%work_used
    if(.not.part%valid)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    A=reference_disc(raw(1),guard);B=reference_disc(raw(2),guard);C=reference_disc(raw(3))
    D=reference_disc(raw(4),128*epsilon(1._real128)*max(abs(raw(3)),abs(raw(4))))
    K=B*C-A*D
    if(.not.K%valid)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    if(K%c<=K%r)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    local%begin_day=context%day0(g);local%end_day=context%day1(g);local%height=context%height
    span=local%end_day-local%begin_day
    local%entry_at_start=w0>0.or.context%front_supported(domain,1,g)
    local%end_full=w1==c1
    if(local%entry_at_start)then
      entry=reference_disc(local%begin_day)
      ! A growing end-bounded front cannot start above the full cell. For
      ! partial support the original stock/capacity identity is authoritative.
      if(.not.context%front_supported(domain,1,g))then
        result%status=POOLED_REFERENCE_UNSUPPORTED;return
      endif
      F0=reference_disc(w0)/reference_disc(c0);local%start_zero=w0==0
    else
      entry=local%begin_day-span*A/B;F0=reference_disc(0._real128);local%start_zero=.true.
    endif
    if(.not.entry%valid.or..not.F0%valid)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    if(entry%c-entry%r<local%begin_day.or.entry%c+entry%r>=local%end_day)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    F1=reference_disc(w1)/reference_disc(c1)
    if(local%end_full)F1=reference_disc(1._real128)
    if(local%start_zero)F0=reference_disc(0._real128)
    age=local%end_day-entry;root=reference_disc_power(age,.5_real128)
    if(.not.F1%valid.or..not.root%valid)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    local%coefficients=raw;local%coefficient_errors=[guard,guard,0._real128,D%r]
    local%entry_day=entry%c;local%entry_error=entry%r;local%root_max=root%c;local%root_error=root%r
    local%end_fraction=F1%c;local%end_error=F1%r;local%start_fraction=F0%c;local%start_error=F0%r
    local%valid=.true.;chart=local;result%available=.true.;result%status=POOLED_REFERENCE_AVAILABLE
  end procedure
  module procedure map_pooled_birth_chart
    type(reference_disc_t)::U,R,birth,A,B,C,D,capacity,Fd,X,K,scale
    real(real128)::span,left,right
    result=pooled_birth_coordinate_t()
    if(work_limit<0.or.work_limit>20000.or..not.chart%valid)return
    result%work_used=1
    if(work_limit==0)then
      result%status=POOLED_REFERENCE_WORK_LIMIT;return
    endif
    if(.not.all(ieee_is_finite([coordinate,coordinate_error])))return
    if(coordinate_error<0.or.coordinate<coordinate_error.or.coordinate+coordinate_error>1)return
    U=reference_disc(coordinate,coordinate_error);scale=reference_disc(chart%root_max,chart%root_error)
    R=scale*U;birth=chart%end_day-R*R
    A=reference_disc(chart%coefficients(1),chart%coefficient_errors(1))
    B=reference_disc(chart%coefficients(2),chart%coefficient_errors(2))
    C=reference_disc(chart%coefficients(3),chart%coefficient_errors(3))
    D=reference_disc(chart%coefficients(4),chart%coefficient_errors(4))
    span=chart%end_day-chart%begin_day
    if(coordinate==0.and.coordinate_error==0)birth=reference_disc(chart%end_day)
    if(coordinate==1.and.coordinate_error==0)birth=reference_disc(chart%entry_day,chart%entry_error)
    capacity=C+(birth-chart%begin_day)/span*D
    X=(A+(birth-chart%begin_day)/span*B)/capacity
    K=B*C-A*D;Fd=K/(span*capacity*capacity)
    if(coordinate==0.and.coordinate_error==0)X=reference_disc(chart%end_fraction,chart%end_error)
    if(coordinate==1.and.coordinate_error==0)X=reference_disc(chart%start_fraction,chart%start_error)
    if(.not.R%valid.or..not.birth%valid.or..not.X%valid.or..not.Fd%valid)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    if(Fd%c<=Fd%r.or.R%c<R%r)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    ! Actual real support is proved [0,1]; intersect only the numerical real
    ! interval. No mean material state or complex-contour assertion is made.
    left=max(0._real128,X%c-X%r);right=min(1._real128,X%c+X%r)
    if(left>right)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    X=reference_disc((left+right)/2,(right-left)/2+512*epsilon(1._real128)*max(abs(left),abs(right)))
    if(coordinate==0.and.coordinate_error==0.and.chart%end_full)X=reference_disc(1._real128)
    if(coordinate==1.and.coordinate_error==0.and.chart%start_zero)X=reference_disc(0._real128)
    X=X*chart%height
    result%height=X%c;result%height_error=X%r;result%birth_day=birth%c;result%birth_error=birth%r
    result%root_age=R%c;result%root_error=R%r;result%front_derivative=Fd%c;result%derivative_error=Fd%r
    result%root_scale=scale%c;result%scale_error=scale%r
    result%available=.true.;result%status=POOLED_REFERENCE_AVAILABLE
  end procedure
end submodule
