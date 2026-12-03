"""Fresh native locator/receipt closure; no stale FMR cache is reused."""
import json,sys
from pathlib import Path
from run_science03 import REPO,sha,command
from run_science03_cold_material import PREVIOUS
from run_science03_saturated_material import build
RAW=PREVIOUS.parent/'two-sided-location20';RAW.mkdir(exist_ok=True)

def run(opt):
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    build(opt,'science03_two_sided_location20.f90',f'worker-science03-two-sided-location20-{number:03d}',dest)
    b=json.loads((dest/(opt+'-build.json')).read_text())
    anchor=json.loads((PREVIOUS.parent/'bounded-owner20'/(opt+'-result.json')).read_text())
    assert anchor['source_checkpoint_sha256']=='7cd473420b437d35a402bb39a531846f3f33566d095961634954e64ce886042d'
    owner=Path(anchor['folder']);macro=owner/'prefix-macro.bin';matrix=owner/'prefix-matrix.bin'
    assert sha(macro)=='2e88dc1d276df39dfc0103bf48009f35db5b442b49a4b988942793411d76b310'
    input_path=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt')
    runs={}
    for mode in ('original','bounded','two-sided'):
        for which in (1,2):
            native=command([b['executable'],input_path,macro,matrix,str(which),mode],dest)
            runs[f'{mode}{which}']=native
            (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs),indent=2)+'\n')
            assert native['returncode']==0,native
    r=dict(build=b,anchor=anchor,macro_sha256=sha(macro),matrix_sha256=sha(matrix),input_sha256=sha(input_path),
        runs=runs,folder=str(dest),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    for mode,native in runs.items():print(opt,mode,native['stdout'],native['stderr'],flush=True)

if __name__=='__main__':run(sys.argv[1])
