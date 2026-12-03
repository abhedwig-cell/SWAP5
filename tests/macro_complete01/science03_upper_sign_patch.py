"""Private body candidate: necessary upper-bracket sign via existing typed source bound."""
def patch(text):
    replacements=[
      ('    logical::lower_is_bound,bounded','    logical::lower_is_bound,bounded,upper_sign_proven'),
      ('    grown=.false.;lower_is_bound=.false.;certified_lower_day=0','    grown=.false.;lower_is_bound=.false.;certified_lower_day=0;upper_sign_proven=.false.'),
      ('    call value(hi,rh,wet,hs,upper)','    call value(hi,rh,wet,hs,upper,try_upper_bound=.true.)'),
      ('    if(rh>=0)then','    if(upper_sign_proven.or.rh>=0)then'),
      ('    subroutine value(day,res,z,lower_head,s,capture)','    subroutine value(day,res,z,lower_head,s,capture,try_upper_bound)'),
      ('      logical,intent(in),optional::capture','      logical,intent(in),optional::capture,try_upper_bound'),
      ('      logical::valid,mint','      logical::valid,mint,try_bound,positive'),
      ('      mint=.false.','      try_bound=.false.\n      if(present(try_upper_bound))try_bound=try_upper_bound\n      mint=.false.'),
      ('''        call grown_family_binding()
        if(.not.grown)then
          alive=.false.;return
        endif
        remaining=limit-used''','''        call grown_family_binding()
        if(.not.grown)then
          alive=.false.;return
        endif
        ! A conservative residual lower bound may disprove the necessary
        ! strict negative upper-bracket sign. It is not a measured source or
        ! a root-absence proof. Final/neighbor source queries never use it.
        if(try_bound)then
          call lower_sign_bound(day,res,z,lower_head,positive)
          write(0,*)'UPPER_SIGN_CERTIFICATE ',begin,day,positive,res,used
          if(.not.alive)return
          if(positive)then
            upper_sign_proven=.true.;s=arrival_source_result_t();return
          endif
        endif
        remaining=limit-used''')]
    for old,new in replacements:
        assert text.count(old)==1,(old,text.count(old))
        text=text.replace(old,new)
    return text
