"""Active reduced-cap refusal, same workspace retry, direct and own cold retry."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'sat-fd-retry';RAW.mkdir(exist_ok=True)

def run(opt):
    prior=json.loads((PREVIOUS.parent/'sat-fd-private'/(opt+'-result.json')).read_text());entries=prior['build']['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-sat-fd-retry-{number:03d}';worker.mkdir()
    objects={}
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and sha(COMPILER)==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    for e in prior['replacements']:
        assert sha(e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        objects[Path(e['source']).stem]=e['object']
    e=entries[-1];flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    src=REPO/'tests/macro_complete01/science03_sat_fd_retry.f90';obj=worker/'probe.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    exe=worker/'retry.exe';rsp=worker/'link.rsp'
    args=[*flags,*[objects.get(Path(e['source']).stem,e['object']) for e in entries[:-1]],obj,'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(prior=prior,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest),runs={})
    (dest/'build.json').write_text(json.dumps(r,indent=2)+'\n')
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt')
    native=PREVIOUS.parent/'two-sided-refine64'/f'{opt}-native001/64-policy2/write/step011.bin'
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_SAT_FD_MODE']='candidate'
    for mode in ('reject-retry','direct','cold'):
        out=dest/mode;out.mkdir();initial=dest/'reject-retry/refusal012-owner.bin' if mode=='cold' else native
        trial=command([exe,inp,mode,initial,out,'17019'],out);r['runs'][mode]=trial
        (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
        assert trial['returncode']==0,dict(mode=mode,stdout_tail=trial['stdout'][-1500:],stderr_tail=trial['stderr'][-1500:])
        for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()==native.read_bytes()
    assert (dest/'reject-retry/refusal012-owner.bin').read_bytes()==native.read_bytes()
    finals=[(dest/m/'result-owner.bin').read_bytes() for m in r['runs']];assert all(x==finals[0] for x in finals)
    r['final_sha256']=sha(dest/'direct/result-owner.bin');r['initial_sha256']=sha(native)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'ACTIVE_SAT_FD_REFUSAL_DIRTY_RETRY_DIRECT_OWN_COLD_EXACT',r['final_sha256'],flush=True)

if __name__=='__main__':run(sys.argv[1])
