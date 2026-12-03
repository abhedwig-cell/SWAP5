"""Private complete oldcohort enclosure before cold perbirth refinement."""
import json,sys
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
import run_science03_refinement21_private as driver
ROOT=PREVIOUS.parent
def source():
    prior=json.loads((ROOT/'refinement21-private/O0-result.json').read_text());assert sha(prior['source'])==prior['source_sha256']
    x=Path(prior['source']).read_text(encoding='utf-8')
    marker='    logical::global_old_ready,old_certified';assert x.count(marker)==1
    x=x.replace(marker,marker+',old_enclosed')
    marker='            ! The cheap bound combines the youngest age with birth reference';assert x.count(marker)==1
    start='          if(result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then\n'+marker
    assert x.count(start)==1
    x=x.replace(start,'''          if(global_old_ready.and.result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then
            call try_all_old_enclosures(old_enclosed)
            if(result%status==2)return
            if(old_enclosed)old_support_done=.true.
            write(error_unit,*)'OLD_ENCLOSURE ',old_enclosed,result%work_used,result%past_excess_cm_per_day,result%rate_cache_error_cm_per_day
          endif
          if(result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated.and..not.old_support_done)then
'''+marker)
    marker='    subroutine certify_old_by_clock';assert x.count(marker)==1
    return x.replace(marker,(REPO/'tests/macro_complete01/science03_old_enclosure.inc').read_text()+'\n'+marker,1)
if __name__=='__main__':
    driver.RAW=ROOT/'old-enclosure-private';driver.RAW.mkdir(exist_ok=True);driver.source=source;driver.run(sys.argv[1])
