"""One own128trajectory/cold with the qualified private sufficient proof."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128 as driver
if __name__=='__main__':
    root=PREVIOUS.parent;driver.CACHE=root/'refinement128-cache'
    driver.RAW=root/'refinement128-private-trajectory';driver.RAW.mkdir(exist_ok=True);driver.run(sys.argv[1])
