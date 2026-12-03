"""Private opaque immutable derivative prefix, fresh current198dependent ABI."""
import json,sys
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_bounded_policy_build as driver
ROOT=PREVIOUS.parent;GROW=driver.GROW;PROVIDER=driver.PROVIDER
def sources():
    x=(REPO/GROW).read_text(encoding='utf-8')
    x=x.replace('only:real64,error_unit','only:real64,real128,error_unit',1)
    marker='    macropore_history_reference_result_t,evaluate_history_reference';assert x.count(marker)==1
    x=x.replace(marker,marker+',history_reference_prefix_t,history_prefix_report_t, &\n    prepare_history_reference_prefix,bind_history_reference_prefix')
    marker='  public::evaluate_growing_history_exchange';assert x.count(marker)==1
    x=x.replace(marker,'''  type,public::growing_clock_prefix_t
    private
    logical::valid=.false.,found=.false.
    integer::old_count=0
    real(real128)::past_value=0
    real(real64)::earliest=huge(1d0)
    type(history_reference_prefix_t)::context
  end type
  public::prepare_growing_clock_prefix
'''+marker)
    marker='paid_prefix,bounded_source_enclosures)';assert x.count(marker)==1
    x=x.replace(marker,'paid_prefix,bounded_source_enclosures,clock_prefix)')
    marker='    logical,intent(in),optional::bounded_source_enclosures';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n    type(growing_clock_prefix_t),intent(in),optional::clock_prefix')
    a=x.index('    subroutine source_clock_shape_bounds(');z=x.index('    subroutine diagnose_young_bound',a);shape=x[a:z]
    constructor=(REPO/'tests/macro_complete01/science03_clock_prefix_prepare.inc').read_text().replace('    ! SHAPE_INSERT',shape)
    marker='contains\n  subroutine evaluate_growing_history_exchange';assert x.count(marker)==1
    x=x.replace(marker,'contains\n'+constructor+'\n  subroutine evaluate_growing_history_exchange')
    a=x.index('    subroutine coarse_clock_derivative(');z=x.index('    logical function coarse_whole_Darcy',a)
    head,body,tail=x[:a],x[a:z],x[z:]
    marker='      integer::scan0,idx0,id0';assert body.count(marker)==1
    body=body.replace(marker,marker+',scan_first,cache_remaining\n      type(history_prefix_report_t)::cache_bound')
    marker='      associate(h=>candidate%material_history)\n        do scan0=1,scan_count';assert body.count(marker)==1
    body=body.replace(marker,'''      scan_first=1
      if(use_bounded_source.and.present(clock_prefix).and.present(frame_indices))then
        if(clock_prefix%valid)then
          cache_remaining=limit-result%work_used
          if(cache_remaining<=0)then
            result%work_used=limit+1;result%status=2;return
          endif
          call bind_history_reference_prefix(clock_prefix%context,candidate%material_history,config,node, &
            frame_indices,cache_bound,cache_remaining)
          result%work_used=result%work_used+cache_bound%work_used
          if(cache_bound%status==2)then
            result%status=2;return
          endif
          if(cache_bound%valid)then
            if(.not.tick())return
            accum=clock_prefix%past_value;earliest=clock_prefix%earliest;found=clock_prefix%found
            scan_first=clock_prefix%old_count+1
          endif
        endif
      endif
      associate(h=>candidate%material_history)
        do scan0=scan_first,scan_count''')
    x=head+body+tail
    y=(REPO/PROVIDER).read_text(encoding='utf-8')
    marker='    type(past_begin_cache_t),allocatable::past_begin(:)';assert y.count(marker)==1
    y=y.replace(marker,marker+'\n    type(growing_clock_prefix_t),allocatable::clock_prefix(:)')
    marker='    type(history_prefix_report_t)::immutable_built';assert y.count(marker)==1
    y=y.replace(marker,marker+',clock_built')
    marker='    counts=0;position=0;past_needed=.false.';assert y.count(marker)==1
    y=y.replace(marker,'    if(self%bounded_source_enclosures)allocate(workspace%clock_prefix(n))\n'+marker)
    marker="    enddo\n    self%configured=.true.;workspace%status=1;workspace%failure_stage='none';ok=.true.\n  end subroutine";assert y.count(marker)==1
    y=y.replace(marker,'''      if(self%bounded_source_enclosures)then
        remaining=workspace%limit-workspace%work_used
        if(remaining<=0)then
          workspace%work_used=workspace%limit+1;call fail(self,2,'clock-prefix-work-limit');return
        endif
        call prepare_growing_clock_prefix(accepted,config,node,self%end_day,indices(node)%accepted, &
          workspace%clock_prefix(node),clock_built,remaining)
        workspace%work_used=workspace%work_used+clock_built%work_used
        if(clock_built%status==2)then
          call fail(self,2,'clock-prefix-work-limit');return
        endif
      endif
'''+marker)
    start=y.index('      call evaluate_growing_history_exchange(');end=y.index('\n      self%work%work_used=self%work%work_used+exchange%work_used',start)
    call=y[start:end];assert call.count('bounded_source_enclosures=self%bounded_source_enclosures)')==1
    selected=call.replace('bounded_source_enclosures=self%bounded_source_enclosures)',
        'bounded_source_enclosures=self%bounded_source_enclosures,clock_prefix=self%work%clock_prefix(i))')
    y=y[:start]+'      if(self%bounded_source_enclosures)then\n'+selected+'\n      else\n'+call+'\n      endif'+y[end:]
    return {GROW:x,PROVIDER:y}
if __name__=='__main__':
    driver.BASE_CACHE=ROOT/'bounded-runtime';driver.RAW=ROOT/'clock-prefix-private';driver.RAW.mkdir(exist_ok=True);driver.sources=sources
    driver.run(sys.argv[1])
    path=driver.RAW/(sys.argv[1]+'-dependency-build.json');r=json.loads(path.read_text())
    r.update(new_optional_argument_default='clock_prefix absent/invalid: original charged coarse-clock scan',
        policy_dispatch='Only existing explicit policy2 prepares opaque oldderivativeprefix; original scalar bound/currentcohort/seed/pad and every finalsource remain fresh and paid.',
        scope='Fresh complete198sourceprivate closure after opaque growing-clock type and optional argument change; no cached dependent objects reused.')
    path.write_text(json.dumps(r,indent=2)+'\n')
