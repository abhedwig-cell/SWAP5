"""Wire the explicitly qualified arithmetic helper only in a native unit.

Existing production arrival module/default/FMR remain unchanged. The new
helper is compiled in the complete fresh small source closure.
"""
import sys
from pathlib import Path
import run_science03_past_enclosure20 as base
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'guarded-past-enclosure20'
PROBE=Path(__file__).with_name('science03_guarded_past_enclosure20.f90')
ORIGINAL_GENERATOR=base.generated_source

def generated_source():
    text=ORIGINAL_GENERATOR()
    marker='  use mod_macropore_history_reference,only:'
    text=text.replace(marker,'  use mod_macropore_excess_enclosure,only:excess_enclosure_result_t,enclose_positive_past_excess\n'+marker,1)
    marker='    real(real64)::enclosure_a,enclosure_b,enclosure_upper,enclosure_pad'
    text=text.replace(marker,marker+'\n    type(excess_enclosure_result_t)::enclosure\n    logical::ratio_ready')
    a=text.index('              ! TEST ONLY. Nonzero interval, never a zero/Darcy decision.')
    b=text.index("              result%stage='grown-past-clock-bound'",a)
    text=text[:a]+'''              ! TEST ONLY: finite arithmetic helper, no runtime selection.
              if(ratio_ready.and.domination_ratio>=1)then
                if(.not.room())return
                call enclose_positive_past_excess(domination_ratio,ratio_ready,past_speed,past_tau,span,past_base, &
                  Dcoef,flux_weights,dt,size(h%frames),result%work_used,enclosure,limit-result%work_used)
                result%work_used=result%work_used+enclosure%work_used
                if(enclosure%status==2)then
                  result%status=2;return
                endif
                if(enclosure%valid.and.enclosure%selected)then
                  past_extra=past_extra+enclosure%midpoint
                  rate_error=rate_error+enclosure%error
                  write(0,*)'PAST_ENCLOSURE_SUPPORT ',end_day,idx,domination_ratio,enclosure%upper,result%work_used
                  cycle
                endif
              endif
'''+text[b:]
    text=text.replace('      certified=.false.;ratio_upper=huge(1d0)','      certified=.false.;ratio_upper=huge(1d0);ratio_ready=.false.')
    marker='      M=max(context%birth_slope_upper(frame),pending_clock_upper)'
    text=text.replace(marker,'      if(.not.allocated(context%birth_amplitude))return\n      if(1+size(context%birth_amplitude)>20000)return\n'+marker)
    text=text.replace('      certified=ratio_upper<1-fp','      ratio_ready=.true.\n      certified=ratio_upper<1-fp')
    return text

def run(opt):
    expected=Path(__file__).with_name('science03_past_enclosure20.f90').read_text().replace(
        '  use mod_macropore_arrival_source','  use mod_macropore_excess_enclosure\n  use mod_macropore_arrival_source',1)
    expected=expected.replace('program science03_past_enclosure20','program science03_guarded_past_enclosure20')
    assert PROBE.read_text()==expected
    base.RAW=RAW;RAW.mkdir(exist_ok=True);base.PROBE=PROBE;base.generated_source=generated_source
    base.WORKER_LABEL='worker-science03-guarded-past-enclosure20'
    base.PRELUDE_SOURCES=('src/process/macropore/mod_macropore_excess_enclosure.f90',)
    base.run(opt)

if __name__=='__main__':run(sys.argv[1])
