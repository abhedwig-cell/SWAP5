"""Small real production positive-root staging contract, no hydraulic mock."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'incremental-roots20';RAW.mkdir(exist_ok=True)
def run(opt):
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    worker=Path(RES[opt]['path'])/f'worker-science03-incremental-roots20-{number:03d}';worker.mkdir()
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    records=[]
    for label in ('src/process/macropore/mod_macropore_material_age_cache.f90','tests/macro_complete01/science03_incremental_roots20.f90'):
        source=REPO/label;obj=worker/(source.stem+'.o');digest=sha(source)
        recipe=command([COMPILER,*flags,'-c',source,'-o',obj],worker)
        assert sha(source)==digest
        records.append(dict(source=label,source_sha256=digest,object=str(obj),object_sha256=sha(obj) if obj.exists() else None,recipe=recipe))
        (dest/'build.json').write_text(json.dumps(dict(objects=records,compiler_sha256=sha(COMPILER)),indent=2)+'\n')
        assert recipe['returncode']==0,recipe
    exe=worker/'roots.exe';link=command([COMPILER,*flags,*[e['object'] for e in records],'-o',exe],worker)
    assert link['returncode']==0,link
    native=command([exe],worker)
    result=dict(objects=records,modules={str(p):sha(p) for p in worker.glob('*.mod')},compiler_sha256=sha(COMPILER),flags=flags,
        executable=str(exe),executable_sha256=sha(exe),link=link,native=native,folder=str(dest),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(result,indent=2)+'\n')
    print(opt,native['returncode'],native['stdout']);assert native['returncode']==0,native
if __name__=='__main__':run(sys.argv[1])
