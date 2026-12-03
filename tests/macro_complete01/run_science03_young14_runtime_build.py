"""Complete current198 closure; only the private growing body is recompiled."""
import json,shutil,sys,importlib.util,re
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from prepare_science03_young14_runtime import RAW,LABEL

def run(opt):
    prior=json.loads((PREVIOUS.parent/'sat-fd-runtime'/(opt+'-dependency-build.json')).read_text())
    entries=prior['objects'];compiler_sha=sha(COMPILER)
    worker=Path(RES[opt]['path'])/'worker-science03-young14-runtime';worker.mkdir()
    spec=importlib.util.spec_from_file_location('current_deps',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    seed='tests/macro_complete01/science03_two_sided_fmr20.f90';stub='tests/macro_complete01/science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[seed],[stub,seed])
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',REPO/seed]
    assert len(entries)==len(sources)==198
    assert set(p.relative_to(REPO).as_posix() for p in sources)==set(e['source'] for e in entries)
    for e in entries:
        source=RAW/'before-growing-runtime.f90' if e['source']==LABEL else REPO/e['source']
        assert sha(source)==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and compiler_sha==e['compiler_sha256']
        for path,digest in e['modules'].items():
            assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    e=next(e for e in entries if e['source']==LABEL);src=REPO/LABEL;obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    (RAW/(opt+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0,cr
    for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest,'Public ABI changed'
    replacement=dict(source=LABEL,source_sha256=sha(src),compiler_sha256=compiler_sha,flags=flags,
        object=str(obj),object_sha256=sha(obj),recipe=cr,compiler_preparation_timeout_seconds=20,
        modules={str(worker/Path(p).name):h for p,h in e['modules'].items()},private_body_replacement_public_mod_bytes_exact=True)
    updated=[replacement if q['source']==LABEL else dict(q,unchanged_source_object_module_compiler_hashes_verified=True) for q in entries]
    r=dict(objects=updated,complete=True,public_module_bytes_exact=True,all198source_object_module_compiler_hashes_verified=True,
        prior=prior,dependency_closure_source_order=[p.relative_to(REPO).as_posix() for p in sources],
        scope='Complete current198source closure; one newly compiled growing body and197actual source/object/module/compiler-verified unchanged objects. Not198freshcompilations.',
        worker=str(worker),full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'CURRENT198_SOURCE_ABI_EXACT_GROWING_BODY_INTEGRATED',flush=True)

if __name__=='__main__':run(sys.argv[1])
