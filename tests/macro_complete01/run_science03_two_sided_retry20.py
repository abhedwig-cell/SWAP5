"""Fresh receipt program against verified current43source component ABI."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'two-sided-retry20';RAW.mkdir(exist_ok=True)

def run(opt):
    original=json.loads((PREVIOUS.parent/'two-sided-location20'/(opt+'-result.json')).read_text());b=original['build']
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-two-sided-retry20-{number:03d}';worker.mkdir()
    for e in b['objects'][:-1]:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    for name,digest in b['modules'].items():
        path=Path(b['executable']).parent/name;assert sha(path)==digest;shutil.copyfile(path,worker/name)
    src=REPO/'tests/macro_complete01/science03_two_sided_retry20.f90';obj=worker/'probe.o'
    flags=[f for f in b['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    assert cr['returncode']==0,cr
    exe=worker/'receipt.exe';link=command([COMPILER,*flags,*[e['object'] for e in b['objects'][:-1]],obj,'-o',exe],worker)
    assert link['returncode']==0,link
    runs={}
    for key in ('two-sided1','two-sided2'):
        args=original['runs'][key]['argv'][1:];native=command([exe,*args],dest)
        runs[key]=native
        filtered='\n'.join(l for l in native['stdout'].splitlines() if not l.lstrip().startswith('TWO_SIDED_RETRY_AFTER_LATE_REFUSAL'))+'\n'
        assert native['returncode']==0 and filtered==original['runs'][key]['stdout'],native
    r=dict(original=original,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,
        link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,folder=str(dest),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'TWO_SIDED_NATIVE_INVENTORY_SNAPSHOTS_EXACT')

if __name__=='__main__':run(sys.argv[1])
