"""Independent standalone source budget; never accepts the rejected host proposal."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-young-box-unit';RAW.mkdir(exist_ok=True)

def run(opt):
    prior=json.loads((PREVIOUS.parent/'young14-young-box'/(opt+'-result.json')).read_text());entries=prior['build']['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young14-young-box-unit-{number:03d}';worker.mkdir()
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    replacement=prior['replacement'];assert sha(replacement['source'])==replacement['source_sha256'] and sha(replacement['object'])==replacement['object_sha256']
    e=entries[-1];flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    src=REPO/'tests/macro_complete01/science03_young14_source_unit.f90';obj=worker/'probe.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    exe=worker/'unit.exe';rsp=worker/'link.rsp'
    objects=[replacement['object'] if Path(e['source']).name==Path(replacement['source']).name else e['object'] for e in entries[:-1]]
    args=[*flags,*objects,obj,'-o',exe];rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(prior=prior,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest))
    native=Path(prior['folder'])/'captured.macro.bin';inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt')
    # Actual captured parameter file is separate; copy bytes to the component's
    # declared sidecar filename, preserving the original itself.
    sidecar=native.with_name(native.name+'.parameters.txt')
    if sidecar.exists():assert sidecar.read_bytes()==(native.parent/'captured.parameters.txt').read_bytes()
    else:sidecar.write_bytes((native.parent/'captured.parameters.txt').read_bytes())
    os.environ.pop('SWAP5_YOUNG14_CAPTURE',None)
    trial=command([exe,inp,'source',native,dest],dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    assert trial['returncode']==0,dict(stdout=trial['stdout'][-2000:],stderr=trial['stderr'][-1500:])
    assert native.read_bytes()==(dest/'source-owner.bin').read_bytes()
    r['component_owner_sha256']=sha(native)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,trial['stdout'],flush=True)

if __name__=='__main__':run(sys.argv[1])
