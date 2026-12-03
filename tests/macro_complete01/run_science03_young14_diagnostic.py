"""One actual own64step14 from the literal native owner; built-in diagnostics only."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-diagnostic';RAW.mkdir(exist_ok=True)

def run(opt):
    b=json.loads((PREVIOUS.parent/'sat-fd-runtime'/(opt+'-dependency-build.json')).read_text());entries=b['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young14-diagnostic-{number:03d}';worker.mkdir()
    compiler_hash=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and compiler_hash==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    e=entries[-1];flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    src=REPO/'tests/macro_complete01/science03_young14_diagnostic.f90';obj=worker/'probe.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    exe=worker/'diagnostic.exe';rsp=worker/'link.rsp'
    args=[*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(build=b,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest))
    (dest/'build.json').write_text(json.dumps(r,indent=2)+'\n')
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt')
    native=PREVIOUS.parent/'sat-fd-runtime64'/f'{opt}-native001/64-policy2/write/step013.bin'
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    trial=command([exe,inp,'audit',native,dest],dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    assert trial['returncode']==0,dict(stdout=trial['stdout'][-2000:],stderr=trial['stderr'][-1500:])
    for label in ('step014-before.bin','step014-after.bin','refusal-owner.bin','result-owner.bin'):assert (dest/label).read_bytes()==native.read_bytes()
    r['input_sha256']=sha(inp);r['native_owner_sha256']=sha(native)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'YOUNG14_REFUSAL_NATIVE_EXACT', '\n'.join(l for l in trial['stderr'].splitlines() if l.lstrip().startswith(('GROWING_YOUNG_REFUSAL','GROWING_YOUNG_INPUT'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
