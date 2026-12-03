"""Current complete198source ABI: one private body replacement, exact .mod gates."""
import json,shutil,sys,importlib.util,re
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'sat-fd-runtime'

def run(opt):
    prior=json.loads((PREVIOUS.parent/'two-sided-fmr20'/(opt+'-dependency-build.json')).read_text());entries=prior['objects']
    worker=Path(RES[opt]['path'])/'worker-science03-sat-fd-runtime';worker.mkdir()
    changed='src/runtime/mod_macropore_pooled_material_provider.f90'
    spec=importlib.util.spec_from_file_location('current_deps',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    seed='tests/macro_complete01/science03_two_sided_fmr20.f90';stub='tests/macro_complete01/science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[seed],[stub,seed]);sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',REPO/seed]
    assert len(sources)==len(entries)==198 and set(str(p.relative_to(REPO)).replace('\\','/') for p in sources)==set(e['source'] for e in entries)
    for e in entries:
        source=RAW/'before-provider-runtime.f90' if e['source']==changed else REPO/e['source']
        assert sha(source)==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and sha(COMPILER)==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    e=next(e for e in entries if e['source']==changed);src=REPO/changed;obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest,'Public ABI changed; cached dependents are not admitted'
    replacement=dict(source=changed,source_sha256=sha(src),compiler_sha256=sha(COMPILER),flags=flags,
        object=str(obj),object_sha256=sha(obj),recipe=cr,compiler_preparation_timeout_seconds=20,
        modules={str(worker/Path(p).name):h for p,h in e['modules'].items()},private_body_replacement_public_mod_bytes_exact=True)
    updated=[replacement if q['source']==changed else dict(q,unchanged_source_object_module_compiler_hashes_verified=True) for q in entries]
    result=dict(objects=updated,complete=True,public_module_bytes_exact=True,all198source_object_module_compiler_hashes_verified=True,
        prior=prior,dependency_closure_source_order=[p.relative_to(REPO).as_posix() for p in sources],
        scope='Complete current198source ABI, one newly compiled private provider body plus197actual verified unchanged objects; not a claim of198new compilations. All dependency source bytes/compiler/object/public module hashes validated. No test hooks in production.')
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'CURRENT198_SOURCE_ABI_EXACT_PRIVATE_BODY_REPLACEMENT',flush=True)

if __name__=='__main__':run(sys.argv[1])
