"""Private opaque-prefix incumbent references and original25recovery/own26cold27."""
import sys
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent
def run(opt,case):
    cache=ROOT/'clock-prefix-private'
    if case=='reference':
        import run_science03_arrival15_policy_native as driver
        driver.RAW=ROOT/'clock-prefix-reference';driver.RAW.mkdir(exist_ok=True)
        target=driver.RAW/(opt+'-dependency-build.json');assert not target.exists();target.write_bytes((cache/target.name).read_bytes());driver.run(opt)
    elif case=='recovery':
        import run_science03_refinement128_recovery as driver
        driver.CACHE=cache;driver.PRIOR=ROOT/'clock-prefix-probe';driver.BASE_STEP=26;driver.CAP=16500
        driver.RAW=ROOT/'clock-prefix-recovery';driver.RAW.mkdir(exist_ok=True);driver.run(opt)
    else:raise ValueError(case)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
