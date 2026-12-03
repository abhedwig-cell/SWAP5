"""Integrate exactly the qualified fixed arrival body; official198 unchanged ABI."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-runtime';LABEL='src/process/macropore/mod_macropore_arrival_source.f90'
def load(p):return json.loads(Path(p).read_text())
def prepare():
    a=load(ROOT/'arrival-group-fixed/audit.json');assert a['status']=='PRIVATE_FIXED_GROUP_NATIVE_BOUNDS_NEGATIVES_LEDGERS_RECOVERY_FULL128_AND_ALL_ORIGINAL_REFERENCES_PASS'
    prior=load(ROOT/'arrival-group-fixed/O0-dependency-build.json');other=load(ROOT/'arrival-group-fixed/O2-dependency-build.json')
    original=load(ROOT/'clock-prefix-runtime/O0-dependency-build.json')
    e=next(e for e in prior['objects'] if e['original_source']==LABEL);o=next(e for e in other['objects'] if e['original_source']==LABEL)
    old=next(e for e in original['objects'] if e['original_source']==LABEL)
    assert sha(e['source'])==e['source_sha256']==o['source_sha256'] and sha(REPO/LABEL)==old['source_sha256']
    RAW.mkdir(exist_ok=False);before=RAW/('before-'+Path(LABEL).name);before.write_bytes((REPO/LABEL).read_bytes());shutil.copyfile(e['source'],REPO/LABEL)
    r=dict(source=LABEL,before_sha256=sha(before),qualified_sha256=e['source_sha256'],integrated_sha256=sha(REPO/LABEL),
        source_body_byteexact_to_fixed_private=True,selection='Existing explicit policy2 exact-prefix completion only',
        physics_defaults_caps_tolerances_native_layout_changed=False,full_macro_goal_achieved=False)
    (RAW/'integration.json').write_text(json.dumps(r,indent=2)+'\n');print('FIXED_QUALIFIED_ARRIVAL_BODY_INTEGRATED')
def run(opt):
    prior=load(ROOT/'arrival-group-fixed'/(opt+'-dependency-build.json'));entries=prior['objects'];assert len(entries)==198 and prior['public_module_bytes_exact']
    worker=Path(RES[opt]['path'])/'worker-science03-arrival-group-runtime';worker.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        assert sha(REPO/e['original_source'])==e['source_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    old=next(e for e in entries if e['original_source']==LABEL);src=REPO/LABEL;obj=worker/(src.stem+'.o')
    flags=[f for f in old['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    (RAW/(opt+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0 and cr['seconds']<20,cr
    modules={str(worker/Path(p).name):h for p,h in old['modules'].items()}
    for p,h in modules.items():assert sha(p)==h
    new=dict(old,source=LABEL,object=str(obj),object_sha256=sha(obj),modules=modules,flags=flags,recipe=cr)
    r=dict(objects=[new if e['original_source']==LABEL else dict(e,source=e['original_source']) for e in entries],worker=str(worker),complete=True,
        public_module_bytes_exact=True,inherited_fresh_source_closure=198,newly_compiled_bodies=1,prior=prior,
        scope='1 official body compilation+197 verified actual unchanged current-interface objects; not198newcompilations.',full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'OFFICIAL_GROUP198_ABI_EXACT')
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
