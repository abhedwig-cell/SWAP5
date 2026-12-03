"""Private cohort-sum Darcy proof, retaining original integration for uncertain supports."""
import sys
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_young14_private as base
RAW=PREVIOUS.parent/'young14-coarse';RAW.mkdir(exist_ok=True)
original=base.source

def source():
    x=original();a=x.index('    subroutine integrate_past_support(');z=x.index('    function old_G',a)
    head,body,tail=x[:a],x[a:z],x[z:]
    body=body.replace('      logical::bound_ok','      logical::bound_ok,coarse_ok,certified\n      real(real64)::global_clock_bound,ratio')
    marker='      associate(h=>candidate%material_history)'
    assert body.count(marker)==1
    body=body.replace(marker,'''      coarse_ok=.false.;global_clock_bound=0
      if(nonzero_seed_static)then
        call coarse_clock_derivative(global_clock_bound,coarse_ok)
        if(result%status==2)return
        write(error_unit,*)'COARSE_SEED_CLOCK ',coarse_ok,global_clock_bound,result%work_used
      endif
'''+marker)
    marker='            old_base=(macro_head_bottom_cm-old_wet_end)-matrix_head_cm'
    assert body.count(marker)==1
    body=body.replace(marker,marker+'''
            if(coarse_ok)then
              certified=coarse_whole_Darcy(global_clock_bound,old_base,ratio)
              if(result%status==2)return
              write(error_unit,*)'COARSE_SEED_DARCY ',idx,old_begin,old_end,ratio,certified,result%work_used
              if(certified)cycle
            endif''')
    marker='              call interval_clock_bound(idx,derivative,bound_ok)\n              if(.not.bound_ok)return'
    assert body.count(marker)==1
    body=body.replace(marker,'''              if(coarse_ok)then
                derivative=global_clock_bound
              else
                call interval_clock_bound(idx,derivative,bound_ok)
                if(.not.bound_ok)return
              endif''')
    helpers=(REPO/'tests/macro_complete01/science03_young14_coarse_helpers.inc').read_text()
    return head+body+helpers+'\n'+tail

if __name__=='__main__':
    base.RAW=RAW;base.source=source
    base.run(sys.argv[1])
