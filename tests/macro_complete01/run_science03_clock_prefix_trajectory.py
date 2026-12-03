"""One original128 refinement with private paid prefix, same native cold route."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128 as driver
if __name__=='__main__':
    root=PREVIOUS.parent;driver.CACHE=root/'clock-prefix-private'
    driver.RAW=root/'clock-prefix-trajectory';driver.RAW.mkdir(exist_ok=True);driver.run(sys.argv[1])
