"""One actual26 refusal from the private original128accepted25owner."""
import json,sys
from pathlib import Path
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_diagnostic as driver
if __name__=='__main__':
    root=PREVIOUS.parent;opt=sys.argv[1];r=json.loads((root/'old-enclosure-private'/(opt+'-result.json')).read_text())
    driver.CACHE=root/'refinement128-runtime';driver.ORIGINAL=root/'old-enclosure-trajectory'
    driver.SOURCE_PATH=Path(r['source']);driver.CAPTURE_CONTEXT=True;driver.STEP=26
    driver.RAW=root/'old-enclosure-refusal26';driver.RAW.mkdir(exist_ok=True);driver.run(opt)
