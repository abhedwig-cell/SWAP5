"""Whole original S7interval and one native component cold continuation."""
import json,sys
from pathlib import Path
from run_science03 import sha,command
from run_science03_cold_material import PREVIOUS
from run_science03_saturated_material import build
RAW=PREVIOUS.parent/'two-sided-interval20';RAW.mkdir(exist_ok=True)

def run(opt):
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    build(opt,'science03_two_sided_interval20.f90',f'worker-science03-two-sided-interval20-{number:03d}',dest)
    b=json.loads((dest/(opt+'-build.json')).read_text())
    anchor=json.loads((PREVIOUS.parent/'bounded-owner20'/(opt+'-result.json')).read_text());owner=Path(anchor['folder'])
    macro=owner/'prefix-macro.bin';matrix=owner/'prefix-matrix.bin'
    assert sha(macro)=='2e88dc1d276df39dfc0103bf48009f35db5b442b49a4b988942793411d76b310'
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt');runs={}
    for mode in ('original','bounded','two-sided'):
        for which in (1,2):
            key=mode+str(which);out=dest/key;out.mkdir()
            native=command([b['executable'],inp,macro,matrix,str(which),mode,'write',out],out)
            runs[key]=native
            (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs),indent=2)+'\n')
            assert native['returncode']==0,native
            if mode=='two-sided':
                cold=dest/(key+'-cold');cold.mkdir()
                reader=command([b['executable'],inp,out/'final-macro.bin',out/'final-matrix.bin',str(which),mode,'read',cold],cold)
                runs[key+'-cold']=reader
                (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs),indent=2)+'\n')
                assert reader['returncode']==0,reader
                for kind in ('macro','matrix'):assert (out/f'direct-{kind}.bin').read_bytes()==(cold/f'cold-{kind}.bin').read_bytes()
    r=dict(build=b,anchor=anchor,macro_sha256=sha(macro),matrix_sha256=sha(matrix),input_sha256=sha(inp),runs=runs,
        folder=str(dest),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    for k,rn in runs.items():print(opt,k,rn['stdout'],rn['stderr'],flush=True)

if __name__=='__main__':run(sys.argv[1])
