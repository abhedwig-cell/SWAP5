"""Official-body recovery/reference/128 trajectories, exact private comparison."""
import json,sys
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent

def compare(now,prior):
    files=list(Path(prior).rglob('*.bin'));assert files
    assert {p.relative_to(prior) for p in files}=={p.relative_to(now) for p in Path(now).rglob('*.bin')}
    for p in files:assert p.read_bytes()==(Path(now)/p.relative_to(prior)).read_bytes(),str(p)
    return len(files)

def run(opt,case):
    if case=='recovery':
        import run_science03_refinement128_recovery as driver
        driver.CACHE=ROOT/'refinement128-runtime';driver.RAW=ROOT/'refinement128-runtime-recovery';driver.RAW.mkdir(exist_ok=True)
        driver.run(opt)
        old=json.loads((ROOT/'refinement128-recovery'/(opt+'-result.json')).read_text())
        new=json.loads((driver.RAW/(opt+'-result.json')).read_text())
    elif case=='reference':
        import run_science03_arrival15_policy_native as driver
        driver.RAW=ROOT/'refinement128-runtime-reference';driver.RAW.mkdir(exist_ok=True)
        source=ROOT/'refinement128-runtime'/(opt+'-dependency-build.json');target=driver.RAW/source.name
        assert not target.exists();target.write_bytes(source.read_bytes());driver.run(opt)
        old=json.loads((ROOT/'refinement128-reference'/(opt+'-result.json')).read_text())
        new=json.loads((driver.RAW/(opt+'-result.json')).read_text())
    elif case=='trajectory':
        import run_science03_refinement128 as driver
        driver.CACHE=ROOT/'refinement128-runtime';driver.RAW=ROOT/'refinement128-runtime-trajectory';driver.RAW.mkdir(exist_ok=True)
        driver.run(opt)
        old=json.loads((ROOT/'refinement128-private-trajectory'/(opt+'-result.json')).read_text())
        new=json.loads((driver.RAW/(opt+'-result.json')).read_text())
    else:raise ValueError(case)
    count=compare(Path(new['folder']),Path(old['folder']))
    r=dict(case=case,variant=opt,native_files=count,all_private_native_bytes_exact=True,full_macro_goal_achieved=False)
    (driver.RAW/(opt+'-equivalence.json')).write_text(json.dumps(r,indent=2)+'\n');print(r,flush=True)

if __name__=='__main__':run(sys.argv[1],sys.argv[2])
