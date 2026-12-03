"""One read-only trace of the private21 secondhalf reference frontier."""
import json,sys
from pathlib import Path
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_diagnostic as driver
if __name__=='__main__':
    root=PREVIOUS.parent;opt=sys.argv[1]
    private=json.loads((root/'refinement21-private'/(opt+'-result.json')).read_text())
    driver.CACHE=root/'refinement128-runtime';driver.ORIGINAL=root/'refinement128-runtime-trajectory'
    driver.SOURCE_PATH=Path(private['source']);driver.CAPTURE_CONTEXT=True
    driver.RAW=root/'refinement21-half-reference-diagnostic';driver.RAW.mkdir(exist_ok=True);driver.STEP=21;driver.run(opt)
