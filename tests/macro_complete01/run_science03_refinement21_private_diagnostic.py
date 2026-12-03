"""Read-only private21 full/half work, uncertainty and native rollback."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_private_diagnostic as driver
if __name__=='__main__':
    root=PREVIOUS.parent;driver.PRIOR=root/'refinement21-private'
    driver.RAW=root/'refinement21-private-diagnostic';driver.RAW.mkdir(exist_ok=True);driver.run(sys.argv[1])
