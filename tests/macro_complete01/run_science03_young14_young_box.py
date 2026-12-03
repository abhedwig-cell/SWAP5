"""Private current-born source integral interval with the unchanged row-error gate."""
import sys
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_young14_private as driver
from run_science03_young14_enclosure import source as old_enclosure_source
RAW=PREVIOUS.parent/'young14-young-box';RAW.mkdir(exist_ok=True)

def source():
    x=old_enclosure_source()
    marker='    logical::nonzero_seed_static';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n    logical::query_clock_bound_valid,young_boxed,young_full\n    real(real64)::query_clock_bound,young_midpoint,young_allowance')
    marker='    result=macropore_growing_exchange_result_t();limit=20000;old_support_done=.false.';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n    query_clock_bound_valid=.false.;query_clock_bound=0;reference_error=0')
    marker="        write(error_unit,*)'COARSE_SEED_CLOCK ',coarse_ok,global_clock_bound,result%work_used";assert x.count(marker)==1
    x=x.replace(marker,marker+'\n        query_clock_bound_valid=coarse_ok;query_clock_bound=global_clock_bound')
    marker="        result%failure_stage='young-cut'";assert x.count(marker)==1
    x=x.replace(marker,'''        if(query_clock_bound_valid)then
          call enclose_current_young(query_clock_bound,reference_error,young_midpoint,young_allowance,young_full,young_boxed)
          if(result%status==2)return
          write(error_unit,*)'CURRENT_YOUNG_BOX ',young_boxed,young_full,young_midpoint,young_allowance, &
            dt*(result%rate_cache_error_cm_per_day+young_allowance),result%work_used
          if(young_boxed)then
            result%young_excess_cm_per_day=young_midpoint
            result%rate_cache_error_cm_per_day=result%rate_cache_error_cm_per_day+young_allowance
            result%darcy_rate_cm_per_day=Dcoef*wet*(macro_head_bottom_cm-matrix_head_cm-wet/2)
            result%rate_cm_per_day=result%darcy_rate_cm_per_day+result%initial_excess_cm_per_day+ &
              result%past_excess_cm_per_day+result%young_excess_cm_per_day
            result%reference=Tcurrent;result%cut_root_age=0
            if(young_full)result%cut_root_age=sqrt(dt)
            if(.not.all(ieee_is_finite([result%rate_cm_per_day,result%rate_cache_error_cm_per_day])))return
            result%failure_stage='young-range-enclosed';result%valid=.true.;result%status=1;return
          endif
        endif
'''+marker)
    helper=(REPO/'tests/macro_complete01/science03_young14_young_box_helper.inc').read_text()
    marker='    subroutine source_clock_shape_bounds';assert x.count(marker)==1
    return x.replace(marker,helper+'\n'+marker,1)

if __name__=='__main__':
    driver.RAW=RAW;driver.source=source
    driver.run(sys.argv[1])
