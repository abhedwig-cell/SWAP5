submodule(mod_macropore_pooled_reference) pooled_reference_time
  use mod_macropore_reference_disc
  implicit none
contains
  module procedure evaluate_pooled_point_clock
    type(reference_disc_t)::X,Fd,A,B,C,D,g0,g1,change,start,stop,birth
    type(pooled_contact_report_t)::part
    real(real128)::raw(4),guard,span,end_day,height_radius
    integer::g,events
    logical::connected,active
    result=pooled_point_clock_report_t();connected=.false.;active=.false.;events=0;birth=reference_disc(0._real128)
    if(work_limit<1.or.work_limit>20000.or..not.context%valid)return
    if(domain<1.or.domain>context%domains)return
    if(.not.all(ieee_is_finite([height,query_day])))return
    if(height<0.or.height>=context%height.or.query_day<context%begin_day.or.query_day>context%end_day)return
    height_radius=0;if(present(height_error))height_radius=height_error
    if(.not.ieee_is_finite(height_radius).or.height_radius<0)return
    if(height-height_radius<0.or.height+height_radius>=context%height)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    if(query_day==context%begin_day)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    X=reference_disc(height,height_radius)/context%height
    do g=1,context%groups
      if(context%day0(g)>=query_day)exit
      if(.not.pay())return
      if(g>1)then
        if(context%day0(g)/=context%day1(g-1))then
          result%status=POOLED_REFERENCE_UNSUPPORTED;return
        endif
      endif
      if(.not.room())return
      call pooled_contact_affine_point_coefficients(context%paths(domain,g),context%node,raw,guard,part, &
        work_limit-result%work_used)
      result%work_used=result%work_used+part%work_used
      if(.not.part%valid)then
        result%status=POOLED_REFERENCE_UNSUPPORTED;return
      endif
      if(raw(3)==0)then
        connected=.false.;active=.false.;cycle
      endif
      A=reference_disc(raw(1),guard);B=reference_disc(raw(2),guard);C=reference_disc(raw(3))
      D=reference_disc(raw(4),128*epsilon(1._real128)*max(abs(raw(3)),abs(raw(4))))
      span=context%day1(g)-context%day0(g);end_day=min(query_day,context%day1(g))
      Fd=(reference_disc(end_day)-context%day0(g))/span
      g0=A-X*C;change=B-X*D;g1=g0+Fd*change
      if(.not.g0%valid.or..not.g1%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(abs(g0%c)<=g0%r.or.abs(g1%c)<=g1%r)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(max(g0%c,g1%c)<0)then
        connected=.false.;active=.false.;cycle
      endif
      start=reference_disc(context%day0(g));if(g0%c<0)start=context%day0(g)+span*(-g0/change)
      stop=reference_disc(end_day);if(g1%c<0)stop=context%day0(g)+span*(-g0/change)
      if(.not.start%valid.or..not.stop%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(stop%c-stop%r<=start%c+start%r)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      ! Only a proven positive raw endpoint can connect across the exact
      ! contiguous group seam; rounded inverse times are never compared.
      if(.not.connected.or.g0%c<0)then
        birth=start;events=events+1
      endif
      active=g1%c>0.and.end_day==query_day
      connected=g1%c>0.and.end_day==context%day1(g)
    enddo
    result%available=.true.;result%active=active;result%events=events;result%status=POOLED_REFERENCE_AVAILABLE
    if(active)then
      result%birth_day=birth%c;result%birth_error=birth%r
    endif
  contains
    logical function pay()
      result%work_used=result%work_used+1;pay=result%work_used<=work_limit
      if(.not.pay)result%status=POOLED_REFERENCE_WORK_LIMIT
    end function
    logical function room()
      room=result%work_used<work_limit
      if(.not.room)then
        result%work_used=work_limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
  end procedure
  module procedure bound_pooled_reference_query_time
    type(reference_disc_t)::Q,age,Fd,C,K,older,newborn,total,term
    type(pooled_contact_report_t)::part
    real(real128)::raw(4),guard,span,numerator,radius
    integer::g,d,selected
    result=pooled_reference_time_bound_t()
    if(work_limit<1.or.work_limit>20000.or..not.context%valid)return
    if(.not.all(ieee_is_finite([query_day,time_radius])))return
    if(time_radius<0.or.query_day<context%begin_day.or.query_day>context%end_day)return
    if(time_radius==0)then
      if(.not.pay())return
      result%available=.true.;result%status=POOLED_REFERENCE_AVAILABLE;return
    endif
    if(min(minval(context%volume0),minval(context%volume1))<0.or. &
      max(maxval(context%volume0),maxval(context%volume1))>=context%height)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    radius=time_radius+128*epsilon(1._real128)*max(abs(query_day),time_radius)
    Q=reference_disc(query_day,radius);selected=0
    if(.not.Q%valid)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    do g=1,context%groups
      if(.not.pay())return
      if(Q%c-Q%r>context%day0(g).and.Q%c+Q%r<context%day1(g))then
        selected=g;exit
      endif
    enddo
    if(selected==0)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    g=selected;span=context%day1(g)-context%day0(g);age=Q-context%day0(g)
    older=1._real128/(2._real128*reference_disc_power(age,.5_real128))
    Fd=(Q-context%day0(g))/span;total=reference_disc(0._real128)
    do d=1,context%domains
      if(context%wall(d)==0)cycle
      if(.not.room())return
      call pooled_contact_affine_point_coefficients(context%paths(d,g),context%node,raw,guard,part, &
        work_limit-result%work_used)
      result%work_used=result%work_used+part%work_used
      if(.not.part%valid)then
        result%status=POOLED_REFERENCE_UNSUPPORTED;return
      endif
      if(raw(3)==0)cycle
      C=reference_disc(raw(3))+Fd*reference_disc(raw(4),128*epsilon(1._real128)*max(abs(raw(3)),abs(raw(4))))
      if(.not.C%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(C%c<=C%r)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      numerator=(abs(raw(2))+guard+abs(raw(4))+128*epsilon(1._real128)*max(abs(raw(3)),abs(raw(4))))* &
        (1+8192*epsilon(1._real128))
      newborn=reference_disc_power(reference_disc(numerator)/(span*C),.5_real128)
      K=reference_disc(4._real128)*context%wall(d)*context%smax*context%height/context%diameter/context%matrix_volume
      term=K*(older+newborn);total=total+term
      if(.not.total%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
    enddo
    result%slope_bound=reference_disc_upper(total)
    term=reference_disc(result%slope_bound)*radius
    if(.not.term%valid)then
      result%slope_bound=0;result%status=POOLED_REFERENCE_PRECISION;return
    endif
    result%error_allowance=reference_disc_upper(term)
    result%available=.true.;result%status=POOLED_REFERENCE_AVAILABLE
  contains
    logical function pay()
      result%work_used=result%work_used+1;pay=result%work_used<=work_limit
      if(.not.pay)result%status=POOLED_REFERENCE_WORK_LIMIT
    end function
    logical function room()
      room=result%work_used<work_limit
      if(.not.room)then
        result%work_used=work_limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
  end procedure
end submodule
