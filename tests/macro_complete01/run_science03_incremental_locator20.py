"""Refresh one private-body incremental staging only after exact public ABI comparison."""
import copy,json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'incremental-integrated20';RAW.mkdir(exist_ok=True)
def run(opt):
    cache=PREVIOUS/(opt+'-dependency-build.json');b=json.loads(cache.read_text())
    assert b['complete'] and len(b['objects'])==194
    label='src/runtime/mod_macropore_arrival_location.f90'
    entry=next(e for e in b['objects'] if e['source']==label)
    assert sha(REPO/label)!=entry['source_sha256'],'not the expected incremental staging'
    for e in b['objects']:
        if e['source']!=label:assert sha(REPO/e['source'])==e['source_sha256']
        assert sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest
    worker=Path(RES[opt]['path'])/'worker-science03-incremental-integrated20';worker.mkdir()
    (RAW/(opt+'-before-cache.json')).write_text(json.dumps(b,indent=2)+'\n')
    for e in b['objects']:
        for path in e['modules']:shutil.copyfile(path,worker/Path(path).name)
    source=REPO/label;obj=worker/(source.stem+'.o')
    flags=[f for f in entry['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    recipe=command([COMPILER,*flags,'-c',source,'-o',obj],worker)
    assert recipe['returncode']==0,recipe
    modules={str(worker/Path(path).name):digest for path,digest in entry['modules'].items()}
    for path,digest in modules.items():assert sha(path)==digest,'incremental locator private body changed public ABI'
    new=copy.deepcopy(entry)
    new.update(source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),flags=flags,recipe=recipe,modules=modules)
    b['objects']=[new if e['source']==label else e for e in b['objects']]
    result=dict(original=entry,restored=new,source_parent='5df1e1ea2a',public_module_bytes_exact=True,
        reuse_basis='Only private locator body selects qualified explicit incremental preparation. All194 source/object/module/compiler identities verified; target public module bytes exact. No LTO; dependents retain identical public call/type ABI. Physical source/state/codec and runtime default selection unchanged.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-refresh.json')).write_text(json.dumps(result,indent=2)+'\n')
    b['verified_body_restoration']=result
    cache.write_text(json.dumps(b,indent=2)+'\n')
    (RAW/(opt+'-after-cache.json')).write_text(json.dumps(b,indent=2)+'\n')
    print(opt,'INCREMENTAL_LOCATOR_PUBLIC_ABI_EXACT')
if __name__=='__main__':run(sys.argv[1])
