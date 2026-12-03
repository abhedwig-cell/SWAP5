"""Integrate the sealed sufficient old-support proof; verify the current198 ABI."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-runtime'
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'

def load(p):return json.loads(Path(p).read_text())
def prepare():
    RAW.mkdir(exist_ok=False)
    entries=load(ROOT/'refinement128-cache/O0-dependency-build.json')['objects']
    e=next(e for e in entries if e['original_source']==LABEL)
    other=next(e for e in load(ROOT/'refinement128-cache/O2-dependency-build.json')['objects'] if e['original_source']==LABEL)
    old=next(e for e in load(ROOT/'arrival15-runtime/O0-dependency-build.json')['objects'] if e['source']==LABEL)
    assert sha(REPO/LABEL)==old['source_sha256']
    assert sha(e['source'])==e['source_sha256']==other['source_sha256']
    before=RAW/'before-growing-runtime.f90';before.write_bytes((REPO/LABEL).read_bytes())
    private=RAW/'qualified-growing-runtime.f90';private.write_bytes(Path(e['source']).read_bytes())
    lines=private.read_text(encoding='utf-8').splitlines(keepends=True)
    removed=[l for l in lines if "write(error_unit,*)'REFINE128_OLD_CERT '" in l];assert len(removed)==1
    text=''.join(l for l in lines if l not in removed);assert 'REFINE128_' not in text
    (REPO/LABEL).write_text(text,encoding='utf-8')
    receipt=dict(source=LABEL,before_sha256=sha(before),qualified_sha256=sha(private),integrated_sha256=sha(REPO/LABEL),
        removed_diagnostic_statements=removed,only_change_from_qualified_body='Remove one diagnostic write.',
        physics_defaults_caps_tolerances_native_layout_changed=False,full_macro_goal_achieved=False)
    (RAW/'integration.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

def run(opt):
    prior=load(ROOT/'refinement128-cache'/(opt+'-dependency-build.json'));entries=prior['objects'];assert prior['complete'] and len(entries)==198
    worker=Path(RES[opt]['path'])/'worker-science03-refinement128-runtime';worker.mkdir()
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        if e['original_source']!=LABEL:assert sha(REPO/e['original_source'])==e['source_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    updated=[]
    for e in entries:
        label=e['original_source']
        if label==LABEL:
            src=REPO/label;obj=worker/(src.stem+'.o')
            flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
            cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
            (RAW/(opt+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0,cr
            for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Official body changed qualified public ABI'
            q=dict(source=label,original_source=label,source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),flags=flags,
                compiler_sha256=ch,recipe=cr,compiler_preparation_timeout_seconds=20,modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
        else:q=dict(e,source=label,unchanged_source_object_module_compiler_hashes_verified=True)
        updated.append(q)
    result=dict(objects=updated,complete=True,worker=str(worker),compiler_sha256=ch,prior=prior,public_module_bytes_exact=True,
        scope='Complete official198ABI:1new official body+197actual verified unchanged current-interface objects. Not198freshcompilations.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'OFFICIAL198_ABI_EXACT_TO_PRIVATE')

if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
