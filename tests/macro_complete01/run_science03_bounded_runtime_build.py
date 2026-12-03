"""Integrate qualified explicit bounded source dispatch and verify official198 ABI."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-runtime'
CHANGED=('src/process/macropore/mod_macropore_growing_history_exchange.f90',
    'src/runtime/mod_macropore_pooled_material_provider.f90','src/runtime/mod_macropore_single_column_runtime.f90')
def load(p):return json.loads(Path(p).read_text())
def prepare():
    RAW.mkdir(exist_ok=False);prior=load(ROOT/'young-cut-fixed/O0-dependency-build.json');other=load(ROOT/'young-cut-fixed/O2-dependency-build.json')
    baseline=load(ROOT/'refinement128-runtime/O0-dependency-build.json');rows=[]
    for label in CHANGED:
        e=next(e for e in prior['objects'] if e['original_source']==label);o=next(e for e in other['objects'] if e['original_source']==label)
        b=next(e for e in baseline['objects'] if e['source']==label)
        assert sha(e['source'])==e['source_sha256']==o['source_sha256'] and sha(REPO/label)==b['source_sha256']
        before=RAW/('before-'+Path(label).name);before.write_bytes((REPO/label).read_bytes());shutil.copyfile(e['source'],REPO/label)
        rows.append(dict(source=label,before_sha256=sha(before),qualified_sha256=e['source_sha256'],integrated_sha256=sha(REPO/label)))
    receipt=dict(sources=rows,only_change_from_qualified_bodies='None; three official source bodies byteexact to qualified private explicit-policy2/fixed-diagnostic bodies.',
        public_optional_argument='bounded_source_enclosures, defaultfalse',selection='Only existing explicit policy2 enables new bounds',
        physics_defaults_caps_tolerances_native_layout_changed=False,full_macro_goal_achieved=False)
    (RAW/'integration.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
def run(opt):
    prior=load(ROOT/'young-cut-fixed'/(opt+'-dependency-build.json'));entries=prior['objects'];assert prior['complete'] and len(entries)==198
    worker=Path(RES[opt]['path'])/'worker-science03-bounded-runtime';worker.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        if e['original_source'] not in CHANGED:assert sha(REPO/e['original_source'])==e['source_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    updated=[]
    for e in entries:
        label=e['original_source']
        if label in CHANGED:
            src=REPO/label;obj=worker/(src.stem+'.o');flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
            cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
            (RAW/(opt+'-'+src.stem+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0,cr
            for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Official body changed qualified public ABI'
            q=dict(source=label,original_source=label,source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),flags=flags,
                compiler_sha256=ch,recipe=cr,compiler_preparation_timeout_seconds=20,modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
        else:q=dict(e,source=label,unchanged_source_object_module_compiler_hashes_verified=True)
        updated.append(q)
    result=dict(objects=updated,complete=True,worker=str(worker),compiler_sha256=ch,prior=prior,public_module_bytes_exact=True,
        inherited_fresh_source_closure=198,newly_compiled_bodies=3,
        scope='Complete official198ABI:3new official bodies+195actual verified unchanged objects from qualified fresh198private closure; public modules byteexact. Not198newcompilations.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'OFFICIAL198_ABI_EXACT_TO_QUALIFIED_INTERFACE')
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
