"""Private locator body candidate; same public ABI and final actual point gates."""
def patch(text):
    marker='    logical::ok,alive,grown,closed'
    assert text.count(marker)==1
    text=text.replace(marker,marker+"\n    type(arrival_source_bound_t)::lower_source_bound\n    real(real64)::certified_lower_day\n    logical::lower_is_bound,bounded")
    marker='    grown=.false.'
    text=text.replace(marker,marker+';lower_is_bound=.false.;certified_lower_day=0',1)
    marker="    report%stage='lower-bound'\n    call value(lo,rl,wet,hs,source)\n    if(.not.alive)return"
    replacement="""    report%stage='lower-bound'
    bounded=.false.
    if(grown)call lower_sign_bound(lo,rl,wet,hs,bounded)
    if(.not.alive)return
    if(bounded)then
      lower_is_bound=.true.;certified_lower_day=lo
    else
      call value(lo,rl,wet,hs,source)
      if(.not.alive)return
    endif"""
    assert text.count(marker)==1;text=text.replace(marker,replacement)
    marker='      if(intercept-at_one<=0.or.source%p1_end<=0.or.upper%p1_end<=0)return'
    assert marker in text
    text=text.replace(marker,"""      if(intercept-at_one<=0.or.upper%p1_end<=0)return
      if(lower_is_bound)then
        if(lower_source_bound%p1_end<=0)return
      else
        if(source%p1_end<=0)return
      endif""")
    marker='    call value(hi,rh,wet,hs,source,capture=.true.)'
    assert text.count(marker)==1
    text=text.replace(marker,"""    if(lower_is_bound.and.lo==certified_lower_day)then
      call value(lo,rl,wet,hs,source)
      if(.not.alive)return
      lower_is_bound=.false.
      if(rl<=0)then
        report%stage='lower-bound-not-confirmed';return
      endif
    endif
"""+marker)
    marker='        if(neighbor==lo)then\n          rf=rl'
    assert text.count(marker)==1
    text=text.replace(marker,"""        if(neighbor==lo)then
          if(lower_is_bound.and.lo==certified_lower_day)then
            call value(lo,rl,nwet,nh,neighbor_source)
            if(.not.alive)return
            lower_is_bound=.false.
            if(rl<=0)then
              alive=.false.;report%stage='lower-bound-not-confirmed';return
            endif
          endif
          rf=rl""")
    marker='  contains\n    subroutine adjacent_bracket('
    assert text.count(marker)==1
    helper="""  contains
    subroutine lower_sign_bound(day,res,z,lower_head,certified)
      real(real64),intent(in)::day
      real(real64),intent(out)::res,z,lower_head
      logical,intent(out)::certified
      real(real64)::dt,a0,a1,bound_face_rate,fp,padding
      integer::remaining
      logical::valid
      certified=.false.;res=0;z=0;lower_head=0
      if(.not.charge(4))return
      dt=day-begin
      z=(accepted%water_domain_cp(1,1)+(dt*inflow-dmass))/capacity*height
      if(z<oldwet.or.z>=height)return
      call evaluate_signed_saturated_exchange(0d0,drop+z,height,height,config%diameter_cm(2),shape(2), &
        saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,a0,valid)
      if(.not.valid)return
      call evaluate_signed_saturated_exchange(1d0,drop+z,height,height,config%diameter_cm(2),shape(2), &
        saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,a1,valid)
      if(.not.valid)return
      lower_head=(conductance*drop+a0)/(conductance+(a0-a1))
      report%pressure_solves=report%pressure_solves+1;remaining=limit-used
      if(remaining<=0)then
        valid=charge(1);return
      endif
      call bound_grown_arrival_front_source(accepted,config,1,day,z,saturated%horizontal_conductivity(1), &
        shape(1),x,w,grown_context,lower_source_bound,remaining)
      used=used+lower_source_bound%work_used;report%work_used=used
      if(.not.lower_source_bound%valid)then
        if(lower_source_bound%status==2)then
          alive=.false.;report%status=2;report%stage=lower_source_bound%stage
        endif
        return
      endif
      bound_face_rate=conductance*(lower_head-drop)
      fp=(1024+64*real(size(x),real64)+16*real(size(config%source_nodes),real64)+ &
        4*real(size(accepted%material_history%frames),real64))*epsilon(1d0)
      padding=fp*(abs(dmass)+dt*(abs(bound_face_rate)+lower_source_bound%rate_upper))
      res=dmass-dt*(max(bound_face_rate,0d0)+lower_source_bound%rate_upper)-padding
      certified=ieee_is_finite(res).and.res>0
      write(0,*)'LOWER_SIGN_BOUND ',begin,day,certified,used,lower_source_bound%work_used,res,lower_source_bound%rate_upper
    end subroutine
    subroutine adjacent_bracket("""
    return text.replace(marker,helper)
