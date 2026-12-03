"""Fresh current198 ABI after the owned-history layout change; no old ABI objects reused."""
import json,re,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'pooled-stock-host';RAW.mkdir(exist_ok=True)
CHANGED={'src/runtime/mod_macropore_continuation_state.f90','src/adapter/mod_macropore_material_codec.f90',
 'src/process/macropore/mod_macropore_history_reference.f90','src/process/macropore/mod_macropore_growing_history_exchange.f90',
 'src/process/macropore/mod_macropore_arrival_source.f90','src/runtime/mod_fmr_macropore_configuration.f90'}

def run(opt):
    original=json.loads((PREVIOUS.parent/'arrival-group-runtime'/(opt+'-dependency-build.json')).read_text())
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-stock-host-{number:03d}';worker.mkdir()
    r=dict(worker=str(worker),folder=str(dest),objects=[],scope='All198 existing closure units freshly compiled for the changed owned-history type ABI. New pooled-contact helper remains an explicitly compiled additional component.',compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-build.json').write_text(json.dumps(r,indent=2)+'\n')
    for i,e in enumerate(original['objects']):
        label=e.get('original_source',e['source']);src=REPO/label
        if label not in CHANGED:assert sha(src)==e['source_sha256'],label
        snapshot=RAW/f'before-host-{i:03d}-{src.name}'
        if snapshot.exists():assert snapshot.read_bytes()==src.read_bytes()
        else:snapshot.write_bytes(src.read_bytes())
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        timeout=60 if label=='src/runtime/mod_fmr_serialized_reference_backend.f90' else 20
        obj=worker/f'{i:03d}-{src.stem}.o';cr=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker,timeout=timeout)
        entry=dict(source=label,original_source=label,source_sha256=sha(src),compiled_snapshot=str(snapshot),compiled_snapshot_sha256=sha(snapshot),
            compiler_sha256=sha(COMPILER),flags=flags,recipe=cr,compiler_preparation_timeout_seconds=timeout,fresh_current_abi=True)
        r['objects'].append(entry);persist();assert cr['returncode']==0,cr
        modules={}
        for name in re.findall(r'^\s*module\s+(?!procedure\b)([a-z][a-z0-9_]*)',src.read_text(),re.I|re.M):
            p=worker/(name.lower()+'.mod');assert p.exists();modules[str(p)]=sha(p)
        entry.update(object=str(obj),object_sha256=sha(obj),modules=modules);persist()
        if (i+1)%25==0:print(opt,'FRESH_CURRENT_ABI_COMPILED',i+1,flush=True)
    assert len(r['objects'])==198
    r.update(all198_fresh=True,model_period_invocations=0,full_macro_goal_achieved=False)
    for p in (dest/'build.json',RAW/(opt+'-dependency-build.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'FRESH_CURRENT198_ABI_BUILD_PASS',flush=True)

if __name__=='__main__':run(sys.argv[1])
