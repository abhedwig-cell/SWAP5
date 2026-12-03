"""Official source selection/native/rollback routes on qualified current198 ABI."""
import json,sys
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent
def run(opt,case):
    cache=ROOT/'bounded-runtime';b=json.loads((cache/(opt+'-dependency-build.json')).read_text());assert b['complete'] and b['public_module_bytes_exact']
    if case=='reference':
        import run_science03_arrival15_policy_native as driver
        driver.RESUME=True
        driver.RAW=ROOT/'bounded-runtime-reference';driver.RAW.mkdir(exist_ok=True)
        target=driver.RAW/(opt+'-dependency-build.json')
        if target.exists():assert target.read_bytes()==(cache/target.name).read_bytes()
        else:target.write_bytes((cache/target.name).read_bytes())
        driver.run(opt)
    elif case=='128':
        import run_science03_refinement128 as driver
        driver.CACHE=cache;driver.RAW=ROOT/'bounded-runtime-trajectory';driver.RAW.mkdir(exist_ok=True);driver.run(opt)
    elif case in ('recovery','refusal26'):
        import run_science03_refinement128_recovery as driver
        driver.CACHE=cache
        if case=='recovery':driver.PRIOR=ROOT/'old-enclosure-private';driver.BASE_STEP=21;driver.CAP=15401
        else:driver.PRIOR=ROOT/'old-enclosure-refusal26';driver.BASE_STEP=26;driver.CAP=20000;driver.ONLY_RETRY=True
        driver.RAW=ROOT/('bounded-runtime-'+case);driver.RAW.mkdir(exist_ok=True);driver.run(opt)
    else:raise ValueError(case)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
