"""Read-only full/half work, uncertainty, temporal and stock trace for accepted21."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_private_diagnostic as driver
if __name__=='__main__':
    root=PREVIOUS.parent;driver.PRIOR=root/'old-enclosure-private'
    driver.RAW=root/'old-enclosure-diagnostic';driver.RAW.mkdir(exist_ok=True);driver.run(sys.argv[1])
