"""One actual two-cell reference query budget, using the qualified native objects."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-enclosure-column';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-native-enclosure'/f'{opt}-result.json').read_text())
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-enclosure-column-{number:03d}';worker.mkdir()
    for e in build['fresh_objects']:assert sha(e['source'])==e['source_sha256']==sha(REPO/e['original_source']) and sha(e['object'])==e['object_sha256']
    parent=Path(build['executable']).parent;flags=build['build']['objects'][-1]['flags']
    flags=[f for f in flags if not f.startswith(('-I','-J'))]+['-I'+build['build']['worker'],'-I'+str(parent),'-I'+str(worker),'-J'+str(worker)]
    p=REPO/'tests/macro_complete01/science03_pooled_enclosure_column_probe.f90';s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/'column.o';exe=worker/'column.exe'
    r=dict(folder=str(dest),source=str(s),source_sha256=sha(s),native_build=build,compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    r['compile']=command([COMPILER,*flags,'-c',s,'-o',obj],worker);persist();assert r['compile']['returncode']==0,r['compile']
    r.update(object=str(obj),object_sha256=sha(obj));rsp=worker/'link.rsp'
    objects=[e['object'] for e in build['build']['objects'][:-1]]+[e['object'] for e in build['fresh_objects'][:-1]]+[obj]
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    capsule=Path(build['runs']['calibrated']['input']);r.update(input=str(capsule),input_sha256=sha(capsule))
    r['trial']=command([exe,capsule],dest);persist();assert r['trial']['returncode']==0 and r['trial']['seconds']<20,r['trial']
    cold=dest/'cold';cold.mkdir();r['cold']=command([exe,dest/'own-component.bin'],cold);persist()
    assert r['cold']['returncode']==0 and r['cold']['stdout']==r['trial']['stdout'] and sha(cold/'own-component.bin')==sha(capsule)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,r['trial']['stdout'])
if __name__=='__main__':run(sys.argv[1])
