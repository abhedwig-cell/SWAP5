"""Private positive old excess midpoint with explicit outward rate uncertainty."""
import sys
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_young14_private as driver
from run_science03_young14_coarse import source as coarse_source
RAW=PREVIOUS.parent/'young14-enclosure';RAW.mkdir(exist_ok=True)

def source():
    x=coarse_source()
    a=x.index('    subroutine integrate_past_support(');z=x.index('    subroutine coarse_clock_derivative',a)
    head,body,tail=x[:a],x[a:z],x[z:]
    body=body.replace('      logical::bound_ok,coarse_ok,certified','      logical::bound_ok,coarse_ok,certified,boxed\n      real(real64)::enclosed_mid,enclosed_error')
    marker='              if(certified)cycle'
    assert body.count(marker)==1
    body=body.replace(marker,marker+'''
              call enclose_old_excess(ratio,old_base,extent,enclosed_mid,enclosed_error,boxed)
              if(result%status==2)return
              if(boxed)then
                result%past_excess_cm_per_day=result%past_excess_cm_per_day+enclosed_mid
                result%rate_cache_error_cm_per_day=result%rate_cache_error_cm_per_day+enclosed_error+ &
                  128*epsilon(1d0)*abs(result%past_excess_cm_per_day)
                write(error_unit,*)'OLD_EXCESS_ENCLOSED ',idx,enclosed_mid,enclosed_error, &
                  result%rate_cache_error_cm_per_day,dt*result%rate_cache_error_cm_per_day,result%work_used
                cycle
              endif''')
    helper=(REPO/'tests/macro_complete01/science03_young14_enclosure_helper.inc').read_text()
    return head+body+helper+'\n'+tail

if __name__=='__main__':
    driver.RAW=RAW;driver.source=source
    driver.run(sys.argv[1])
