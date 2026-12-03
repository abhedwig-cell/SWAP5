"""Private representation-capability experiment, not production/default admission.

Keep the already valid exact roots while constructing all physical birth plans.
No cache object, error allowance, source identity or work counter is invented.
Policy dispatch/public interface integration requires a separate qualification.
"""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_arrival15_young_box as driver
base_source=driver.source

def source():
    x=base_source()
    marker='    call complete_material_age_cache(local%prefix,report,limit)';assert x.count(marker)==1
    x=x.replace(marker,"""    if(local%prefix%ready())then
      report%valid=.true.;report%status=1
      write(*,*)'ARRIVAL15_EXACT_ROOT_PHYSICAL_PREFIX ',report%work_used
    else
      call complete_material_age_cache(local%prefix,report,limit)
    endif""")
    return x

if __name__=='__main__':
    driver.RAW=PREVIOUS.parent/'arrival15-exact-prefix';driver.RAW.mkdir(exist_ok=True)
    driver.source=source;driver.run(sys.argv[1])
