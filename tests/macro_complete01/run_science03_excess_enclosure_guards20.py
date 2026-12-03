"""Two-source actual O0/O2 arithmetic qualification; no model run."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'excess-enclosure-guards20';RAW.mkdir(exist_ok=True)

def run(opt):
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-excess-enclosure-guards20-{number:03d}';worker.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    objects=[]
    for label in ('src/process/macropore/mod_macropore_excess_enclosure.f90','tests/macro_complete01/science03_excess_enclosure_guards20.f90'):
        src=REPO/label;obj=worker/(src.stem+'.o');digest=sha(src)
        recipe=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        objects.append(dict(source=label,source_sha256=digest,object=str(obj),object_sha256=sha(obj) if obj.exists() else None,recipe=recipe))
        (dest/'build.json').write_text(json.dumps(dict(objects=objects,compiler_sha256=sha(COMPILER)),indent=2)+'\n')
        assert recipe['returncode']==0 and sha(src)==digest,recipe
    exe=worker/'probe.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],'-o',exe],worker)
    assert link['returncode']==0,link
    native=command([exe],worker)
    r=dict(objects=objects,modules={str(p):sha(p) for p in worker.glob('*.mod')},compiler_sha256=sha(COMPILER),flags=flags,
        link=link,executable=str(exe),executable_sha256=sha(exe),native=native,folder=str(dest),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,native['returncode'],native['stdout'],native['stderr']);assert native['returncode']==0,native

if __name__=='__main__':run(sys.argv[1])
