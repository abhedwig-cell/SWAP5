"""Describe the actual private198source ABI: one body +197verified objects."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-cache';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'
def run(opt):
    prior=json.loads((ROOT/'refinement128-private'/(opt+'-result.json')).read_text());b=prior['build'];ch=sha(COMPILER)
    assert sha(prior['source'])==prior['source_sha256'] and sha(prior['object'])==prior['object_sha256']
    entries=[]
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
        if e['source']==LABEL:
            q=dict(e,source=prior['source'],source_sha256=prior['source_sha256'],object=prior['object'],object_sha256=prior['object_sha256'],
                flags=prior['compile']['argv'][1:-4],recipe=prior['compile'],modules=prior['modules'])
        else:q=dict(e,unchanged_source_object_module_compiler_hashes_verified=True)
        entries.append(q)
    r=dict(objects=entries,complete=True,worker=str(Path(prior['source']).parent),public_module_bytes_exact=True,
        scope='Actual private198ABI: one changed growing body,197actual source/object/module/compiler-verified officialcurrent-interface objects. Not198freshcompilations.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'PRIVATE198_ABI_VERIFIED')
if __name__=='__main__':run(sys.argv[1])
