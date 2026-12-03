"""Refresh one private-body-only production module with exact verified public ABI."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_fmr_material import RAW as FMR
RAW=FMR.parent/'locator-integrated19';RAW.mkdir(exist_ok=True)
def run(opt):
    p=FMR/(opt+'-dependency-build.json');b=json.loads(p.read_text());assert b['complete'];label='src/runtime/mod_macropore_arrival_location.f90'
    old=RAW/(opt+'-prior-dependencies.json')
    if old.exists():assert old.read_bytes()==p.read_bytes()
    else:old.write_bytes(p.read_bytes())
    for e in b['objects']:
        assert sha(e['object'])==e['object_sha256']
        if e['source']!=label:assert sha(REPO/e['source'])==e['source_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest
    e=next(e for e in b['objects'] if e['source']==label);assert sha(COMPILER)==e['compiler_sha256']
    previous=dict(e);source=REPO/label;folder=Path(e['object']).parent
    recipe=command([COMPILER,*e['flags'],'-c',source,'-o',e['object']],folder)
    report=dict(previous=previous,source=label,source_sha256=sha(source),compile=recipe,public_modules_exact=False)
    (RAW/(opt+'-refresh-progress.json')).write_text(json.dumps(report,indent=2)+'\n');assert recipe['returncode']==0,recipe
    for path,digest in e['modules'].items():assert sha(path)==digest
    e.update(source_sha256=sha(source),object_sha256=sha(e['object']),recipe=recipe,public_body_refresh_exact=True)
    for other in b['objects']:
        assert sha(REPO/other['source'])==other['source_sha256'] and sha(other['object'])==other['object_sha256']
        for path,digest in other['modules'].items():assert sha(path)==digest
    report.update(public_modules_exact=True,current=e,unchanged_other_objects=len(b['objects'])-1)
    (RAW/(opt+'-refresh.json')).write_text(json.dumps(report,indent=2)+'\n')
    p.write_text(json.dumps(b,indent=2)+'\n');print(opt,'LOCATOR_BODY_REFRESH_EXACT_ABI',len(b['objects'])-1)
if __name__=='__main__':run(sys.argv[1])
