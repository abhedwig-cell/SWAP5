"""Integrate two qualified opaque-prefix bodies; verify official fresh198 ABI."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'clock-prefix-runtime'
CHANGED=('src/process/macropore/mod_macropore_growing_history_exchange.f90','src/runtime/mod_macropore_pooled_material_provider.f90')
def load(p):return json.loads(Path(p).read_text())
def prepare():
    guard=load(ROOT/'clock-prefix-binding/audit.json');assert guard['status']=='18_LITERAL_BINARY128_PAIRS_AND14_PAID_CACHE_GUARDS_PASS'
    RAW.mkdir(exist_ok=False);prior=load(ROOT/'clock-prefix-private/O0-dependency-build.json');other=load(ROOT/'clock-prefix-private/O2-dependency-build.json')
    baseline=load(ROOT/'bounded-runtime/O0-dependency-build.json');rows=[]
    for label in CHANGED:
        e=next(e for e in prior['objects'] if e['original_source']==label);o=next(e for e in other['objects'] if e['original_source']==label)
        b=next(e for e in baseline['objects'] if e['source']==label)
        assert sha(e['source'])==e['source_sha256']==o['source_sha256'] and sha(REPO/label)==b['source_sha256']
        before=RAW/('before-'+Path(label).name);before.write_bytes((REPO/label).read_bytes());shutil.copyfile(e['source'],REPO/label)
        rows.append(dict(source=label,before_sha256=sha(before),qualified_sha256=e['source_sha256'],integrated_sha256=sha(REPO/label)))
    r=dict(sources=rows,selection='Existing explicit policy2 only; absent/invalid cache uses original charged scan.',
        source_bodies_byteexact_to_qualified_private=True,physics_defaults_caps_tolerances_native_layout_changed=False,full_macro_goal_achieved=False)
    (RAW/'integration.json').write_text(json.dumps(r,indent=2)+'\n');print('TWO_QUALIFIED_BODIES_INTEGRATED')
def run(opt):
    prior=load(ROOT/'clock-prefix-private'/(opt+'-dependency-build.json'));entries=prior['objects'];assert prior['complete'] and prior['fresh_compilations']==198
    worker=Path(RES[opt]['path'])/'worker-science03-clock-prefix-runtime';worker.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        assert sha(REPO/e['original_source'])==e['source_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    updated=[]
    for e in entries:
        label=e['original_source']
        if label in CHANGED:
            src=REPO/label;obj=worker/(src.stem+'.o');flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
            cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
            (RAW/(opt+'-'+src.stem+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0 and cr['seconds']<20,cr
            for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'official public ABI mismatch'
            q=dict(e,source=label,object=str(obj),object_sha256=sha(obj),flags=flags,recipe=cr,modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
        else:q=dict(e,source=label,unchanged_source_object_module_compiler_hashes_verified=True)
        updated.append(q)
    result=dict(objects=updated,complete=True,worker=str(worker),compiler_sha256=ch,prior=prior,public_module_bytes_exact=True,
        inherited_fresh_source_closure=198,newly_compiled_bodies=2,
        scope='2 official bodies plus196 verified actual unchanged objects from qualified fresh198private ABI; not198newcompilations.',full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'OFFICIAL198_OPAQUE_ABI_EXACT')
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
