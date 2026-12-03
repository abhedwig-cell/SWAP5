"""Incumbent S7, own15and selected16/32/64native references on private body."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_arrival15_policy_native as native
if __name__=='__main__':
    root=PREVIOUS.parent;opt=sys.argv[1];native.RAW=root/'refinement128-reference';native.RAW.mkdir(exist_ok=True)
    source=root/'refinement128-cache'/(opt+'-dependency-build.json');target=native.RAW/source.name
    if target.exists():assert target.read_bytes()==source.read_bytes()
    else:target.write_bytes(source.read_bytes())
    native.run(opt)
