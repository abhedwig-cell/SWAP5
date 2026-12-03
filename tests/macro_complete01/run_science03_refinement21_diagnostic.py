"""One actual refused21 from its accepted20 native owner, read-only shadow."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_diagnostic as driver
if __name__=='__main__':
    root=PREVIOUS.parent
    driver.CACHE=root/'refinement128-runtime';driver.ORIGINAL=root/'refinement128-runtime-trajectory'
    driver.RAW=root/'refinement21-diagnostic';driver.RAW.mkdir(exist_ok=True);driver.STEP=21
    driver.run(sys.argv[1])
