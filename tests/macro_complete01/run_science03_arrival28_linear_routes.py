"""Fresh private body on byteexact public ABI; fixed original routes only."""
import json,sys
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;CACHE=ROOT/'arrival28-linear-private'
def load(p):return json.loads(Path(p).read_text())
def prepare(opt):
    r=load(CACHE/(opt+'-result.json'));b=r['build'];replacement=r['replacements'][0]
    label='src/process/macropore/mod_macropore_arrival_source.f90';assert Path(replacement['source']).name==Path(label).name
    old=next(e for e in b['objects'] if e['source']==label);worker=Path(replacement['source']).parent
    modules={str(worker/Path(p).name):h for p,h in old['modules'].items()}
    for p,h in modules.items():assert sha(p)==h
    entry=dict(old,source=replacement['source'],source_sha256=replacement['source_sha256'],object=replacement['object'],
        object_sha256=replacement['object_sha256'],recipe=replacement['compile'],modules=modules)
    out=dict(objects=[entry if e['source']==label else e for e in b['objects']],worker=str(worker),complete=True,
        inherited_fresh_source_closure=198,newly_compiled_bodies=1,public_module_bytes_exact=True,prior=b,
        scope='Private1body compilation+197verified unchanged actual current fresh-interface objects; no public ABI change.',full_macro_goal_achieved=False)
    for e in out['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    (CACHE/(opt+'-dependency-build.json')).write_text(json.dumps(out,indent=2)+'\n')
    probe=ROOT/'arrival28-linear-probe';probe.mkdir(exist_ok=True)
    r['result_owner_sha256']=sha(Path(r['folder'])/'result-owner.bin')
    (probe/(opt+'-result.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'PRIVATE198_BODY_ABI_VERIFIED',r['result_owner_sha256'])
def run(opt,case):
    if case=='prepare':return prepare(opt)
    if case=='reference':
        import run_science03_arrival15_policy_native as d
        d.RAW=ROOT/'arrival28-linear-reference';d.RAW.mkdir(exist_ok=True)
        target=d.RAW/(opt+'-dependency-build.json');assert not target.exists();target.write_bytes((CACHE/target.name).read_bytes());d.run(opt)
    elif case=='recovery':
        import run_science03_refinement128_recovery as d
        d.CACHE=CACHE;d.PRIOR=ROOT/'arrival28-linear-probe';d.BASE_STEP=28;d.CAP=19957
        d.RAW=ROOT/'arrival28-linear-recovery';d.RAW.mkdir(exist_ok=True);d.run(opt)
    elif case=='128':
        import run_science03_refinement128 as d
        d.CACHE=CACHE;d.RAW=ROOT/'arrival28-linear-trajectory';d.RAW.mkdir(exist_ok=True);d.run(opt)
    else:raise ValueError(case)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
