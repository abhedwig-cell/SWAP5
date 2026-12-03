"""One original128and existing16/32/64reference routes on private combined body."""
import sys
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent
def run(opt,case):
    if case=='128':
        import run_science03_refinement128 as driver
        driver.CACHE=ROOT/'old-enclosure-cache';driver.RAW=ROOT/'old-enclosure-trajectory';driver.RAW.mkdir(exist_ok=True);driver.run(opt)
    elif case=='reference':
        import run_science03_arrival15_policy_native as driver
        driver.RAW=ROOT/'old-enclosure-reference';driver.RAW.mkdir(exist_ok=True)
        source=ROOT/'old-enclosure-cache'/(opt+'-dependency-build.json');target=driver.RAW/source.name
        assert not target.exists();target.write_bytes(source.read_bytes());driver.run(opt)
    else:raise ValueError(case)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
