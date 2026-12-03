"""Actual unchanged numeric helper, positive source point and eight negative cases."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-box-guards';RAW.mkdir(exist_ok=True)

def run(opt):
    prior=json.loads((PREVIOUS.parent/'young14-young-box'/(opt+'-result.json')).read_text());entries=prior['build']['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young14-box-guards-{number:03d}';worker.mkdir()
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    old=json.loads((PREVIOUS.parent/'young14-old-guard'/(opt+'-result.json')).read_text());ls=[x.split() for x in old['trial']['stderr'].splitlines()]
    v=list(map(float,next(x[6:] for x in ls if x and x[0]=='GROWING_YOUNG_INPUT')))
    M=float(next(l.split()[2] for l in prior['trial']['stderr'].splitlines() if l.lstrip().startswith('COARSE_SEED_CLOCK')))
    rate=9.94890552807255716e-11
    vals=[v[3]-v[2],(v[5]-v[4])/(v[3]-v[2]),v[13],v[12],v[11],v[7],v[14],M,rate,v[8],v[3]]
    weights=[float(x[2]) for x in ls if x and x[0]=='GROWING_YOUNG_FLUX_RULE'];assert len(weights)==24
    inp=dest/'input.txt';inp.write_text(' '.join(format(x,'.17e') for x in vals)+'\n24\n'+' '.join(format(x,'.17e') for x in weights)+'\n')
    e=entries[-1];flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    src=REPO/'tests/macro_complete01/science03_young14_box_guards.f90';helper=REPO/'tests/macro_complete01/science03_young14_young_box_helper.inc'
    assert helper.read_text().strip() in src.read_text()
    obj=worker/'probe.o';cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    exe=worker/'guards.exe';link=command([COMPILER,'-'+opt,obj,'-o',exe],worker);assert link['returncode']==0,link
    trial=command([exe,inp],dest)
    r=dict(prior=prior,source=str(src),source_sha256=sha(src),helper_sha256=sha(helper),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        executable=str(exe),executable_sha256=sha(exe),trial=trial,input_sha256=sha(inp),folder=str(dest))
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,trial['stdout'],flush=True)

if __name__=='__main__':run(sys.argv[1])
