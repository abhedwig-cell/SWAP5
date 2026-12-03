"""Private26 exact derivative split and literal state trace on the fresh opaque ABI."""
import json,sys
from pathlib import Path
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_diagnostic as driver
from run_science03_clock26_diagnostic import growing
if __name__=='__main__':
    root=PREVIOUS.parent;opt=sys.argv[1];b=json.loads((root/'clock-prefix-private'/(opt+'-dependency-build.json')).read_text())
    e=next(e for e in b['objects'] if e['original_source']==driver.GROW)
    driver.CACHE=root/'clock-prefix-private';driver.ORIGINAL=root/'bounded-runtime-trajectory'
    driver.SOURCE_PATH=Path(e['source']);driver.STEP=26;driver.CAPTURE_CONTEXT=True;driver.TRACE_PROVIDER=True;driver.CAPTURE_BUILDER=True
    driver.EXPECT_REJECT=False;driver.RAW=root/'clock-prefix-diagnostic';driver.RAW.mkdir(exist_ok=True);driver.growing=growing;driver.run(opt)
