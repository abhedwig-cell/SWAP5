"""Standalone immutable-prefix core on the full original fifth native owner."""
import json,sys
from pathlib import Path
import run_science03_cold_material as cold
from run_science03 import REPO,sha,command
from run_science03_geometry import RES
ROOT=cold.PREVIOUS.parent;RAW=ROOT/'incremental-context20';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_incremental_context20.f90')
def run(opt):
    k=1
    while (Path(RES[opt]['path'])/f'worker-science03-incremental-context20-{k:03d}').exists():k+=1
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,f'worker-science03-incremental-context20-{k:03d}')
    b=json.loads((RAW/(opt+'-build.json')).read_text());previous=json.loads((ROOT/'prefix-fast20'/(opt+'-result.json')).read_text())
    capsule=Path(previous['folder'])/'write/step006.bin'
    assert sha(capsule)=='d4b980ba5e60e8c2e0b453a2cb4f8299574c9035300714a7342c8954df41f811'
    dest=RAW/f'{opt}-native{k:03d}';dest.mkdir()
    native=command([b['executable'],ROOT/'prefix-fast20'/(opt+'-input.txt'),'extract',capsule,dest],dest)
    r=dict(native=native,folder=str(dest),source_checkpoint_sha256=sha(capsule),build=b,full_macro_goal_achieved=False)
    (dest/'result.json').write_text(json.dumps(r,indent=2)+'\n');(RAW/(opt+'-result.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(opt,native['returncode'],native['stdout']);assert native['returncode']==0,native
    assert (dest/'owner-roundtrip.bin').read_bytes()==capsule.read_bytes()
if __name__=='__main__':run(sys.argv[1])
