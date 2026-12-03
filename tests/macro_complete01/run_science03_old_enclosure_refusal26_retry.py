"""Actual active old-enclosure26refusal, same/direct/native smallerretry at20000."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_recovery as driver
if __name__=='__main__':
    root=PREVIOUS.parent;driver.CACHE=root/'old-enclosure-cache';driver.PRIOR=root/'old-enclosure-refusal26'
    driver.BASE_STEP=26;driver.CAP=20000;driver.ONLY_RETRY=True
    driver.RAW=root/'old-enclosure-refusal26-retry';driver.RAW.mkdir(exist_ok=True);driver.run(sys.argv[1])
