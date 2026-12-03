"""One fixed finite-guard private body, current198 unchanged-interface closure."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_group_private import sources
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-fixed';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_arrival_source.f90'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    prior=load(ROOT/'arrival-group-private'/(opt+'-dependency-build.json'));entries=prior['objects'];worker=Path(RES[opt]['path'])/'worker-science03-arrival-group-fixed';worker.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    old=next(e for e in entries if e['original_source']==LABEL);src=worker/Path(LABEL).name;src.write_text(sources(),encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in old['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    (RAW/(opt+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0 and cr['seconds']<20,cr
    modules={str(worker/Path(p).name):h for p,h in old['modules'].items()}
    for p,h in modules.items():assert sha(p)==h
    new=dict(old,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),modules=modules,flags=flags,recipe=cr)
    r=dict(objects=[new if e['original_source']==LABEL else e for e in entries],worker=str(worker),complete=True,public_module_bytes_exact=True,
        inherited_fresh_source_closure=198,newly_compiled_bodies=1,prior=prior,full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'FIXED_FINITE_GUARD_PRIVATE198_ABI_EXACT')
if __name__=='__main__':run(sys.argv[1])
