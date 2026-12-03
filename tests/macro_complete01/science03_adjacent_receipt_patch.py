"""Capture the final adjacent negative query itself; exact paid prefix stays bound."""
def patch(text):
    pairs=[
      ('    real(real64)::certified_lower_day','    real(real64)::certified_lower_day,last_receipt_day\n    integer::last_receipt_work'),
      ('    grown=.false.;lower_is_bound=.false.;certified_lower_day=0;upper_sign_proven=.false.',
       '    grown=.false.;lower_is_bound=.false.;certified_lower_day=0;upper_sign_proven=.false.\n    last_receipt_day=0;last_receipt_work=-1'),
      ('          call value(neighbor,rf,nwet,nh,neighbor_source)',
       '          call value(neighbor,rf,nwet,nh,neighbor_source,capture=.true.)'),
      ('    call value(hi,rh,wet,hs,source,capture=.true.)',
       '''    ! If the last actual adjacent query is the final negative endpoint,
    ! its fresh source already owns the exact current paid prefix. No source
    ! or owner operation intervened. Consumption still rebinds every input.
    if(grown.and.final_source_evaluation%ready().and.last_receipt_day==hi.and.last_receipt_work==used)then
      write(0,*)'FINAL_ADJACENT_RECEIPT ',begin,hi,used
    else
      call value(hi,rh,wet,hs,source,capture=.true.)
    endif'''),
      ('      lower_rate=conductance*(lower_head-drop)',
       '''      if(grown.and.mint.and.final_source_evaluation%ready())then
        last_receipt_day=day;last_receipt_work=used
      endif
      lower_rate=conductance*(lower_head-drop)''')]
    for old,new in pairs:
        assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new)
    return text
