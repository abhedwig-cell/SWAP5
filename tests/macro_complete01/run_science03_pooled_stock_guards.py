"""Explicit unsupported-schema guards through the fresh full native closure."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-stock-host-preservation'

def run(opt):
    b=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=b['objects']
    number=1
    while (Path(b['worker'])/f'schema3-guards-{number:03d}').exists():number+=1
    worker=Path(b['worker'])/f'schema3-guards-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    source=REPO/'tests/macro_complete01/science03_pooled_stock_guard_probe.f90';snapshot=worker/source.name;snapshot.write_bytes(source.read_bytes())
    obj=worker/'guards.o';exe=worker/'guards.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker)
    r=dict(build=b,source=str(snapshot),source_sha256=sha(snapshot),compile=cr)
    def persist():(RAW/f'{opt}-guard-partial-{number:03d}.json').write_text(json.dumps(r,indent=2)+'\n')
    persist();assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    native=json.loads((ROOT/'pooled-stock-native'/f'{opt}-result.json').read_text());capsule=Path(native['folder'])/'schema3.bin'
    r.update(object=str(obj),object_sha256=sha(obj),link=lr,executable=str(exe),executable_sha256=sha(exe),input=str(capsule),input_sha256=sha(capsule),link_response=str(rsp),link_response_sha256=sha(rsp))
    r['trial']=command([exe,capsule],worker);persist();assert r['trial']['returncode']==0,r['trial']
    (RAW/f'{opt}-guard-result.json').write_text(json.dumps(r,indent=2)+'\n');print(opt,r['trial']['stdout'].strip())

if __name__=='__main__':run(sys.argv[1])
