"""Read-only private26 actual full/half work, uncertainty, temporal and stock trace."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_private_diagnostic as driver
if __name__=='__main__':
    root=PREVIOUS.parent;driver.PRIOR=root/'clock-prefix-probe';driver.FRESH_ABI=True
    driver.RAW=root/'clock-prefix-ledgers';driver.RAW.mkdir(exist_ok=True);driver.run(sys.argv[1])
