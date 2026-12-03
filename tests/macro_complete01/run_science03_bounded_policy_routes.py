"""Selected reference, original128and original20 recovery on fresh private ABI."""
import json,sys
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent
def run(opt,case):
    cache=ROOT/'bounded-policy';b=json.loads((cache/(opt+'-dependency-build.json')).read_text());assert b['complete'] and b['fresh_compilations']==198
    if case=='reference':
        import run_science03_arrival15_policy_native as driver
        driver.RAW=ROOT/'bounded-policy-reference';driver.RAW.mkdir(exist_ok=True)
        target=driver.RAW/(opt+'-dependency-build.json');assert not target.exists();target.write_bytes((cache/target.name).read_bytes());driver.run(opt)
    elif case=='128':
        import run_science03_refinement128 as driver
        driver.CACHE=cache;driver.RAW=ROOT/'bounded-policy-trajectory';driver.RAW.mkdir(exist_ok=True);driver.run(opt)
    elif case=='recovery':
        import run_science03_refinement128_recovery as driver
        driver.CACHE=cache;driver.PRIOR=ROOT/'old-enclosure-private';driver.BASE_STEP=21;driver.CAP=15401
        driver.RAW=ROOT/'bounded-policy-recovery';driver.RAW.mkdir(exist_ok=True);driver.run(opt)
    else:raise ValueError(case)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
