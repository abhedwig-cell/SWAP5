"""Official opaque-prefix same selected source/native/recovery/reference routes."""
import sys
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent
def run(opt,case):
    cache=ROOT/'clock-prefix-runtime'
    if case=='probe':
        import run_science03_clock_prefix_probe as d
        d.CACHE=cache;d.RAW=ROOT/'clock-prefix-runtime-probe';d.RAW.mkdir(exist_ok=True);d.run(opt)
    elif case=='policy1':
        import run_science03_clock_prefix_policy1 as d
        d.CACHE=cache;d.RAW=ROOT/'clock-prefix-runtime-policy1';d.RAW.mkdir(exist_ok=True);d.run(opt)
    elif case=='reference':
        import run_science03_arrival15_policy_native as d
        d.RAW=ROOT/'clock-prefix-runtime-reference';d.RAW.mkdir(exist_ok=True)
        target=d.RAW/(opt+'-dependency-build.json');assert not target.exists();target.write_bytes((cache/target.name).read_bytes());d.run(opt)
    elif case=='recovery':
        import run_science03_refinement128_recovery as d
        d.CACHE=cache;d.PRIOR=ROOT/'clock-prefix-runtime-probe';d.BASE_STEP=26;d.CAP=16500
        d.RAW=ROOT/'clock-prefix-runtime-recovery';d.RAW.mkdir(exist_ok=True);d.run(opt)
    elif case=='128':
        import run_science03_refinement128 as d
        d.CACHE=cache;d.RAW=ROOT/'clock-prefix-runtime-trajectory';d.RAW.mkdir(exist_ok=True);d.run(opt)
    else:raise ValueError(case)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
