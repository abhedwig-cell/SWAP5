"""Only selected default16 and candidate16/32 trajectories, same physical end."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'sat-fd-runtime-trajectory';RAW.mkdir(exist_ok=True)

def run(opt):
    b=json.loads((PREVIOUS.parent/'sat-fd-runtime'/(opt+'-dependency-build.json')).read_text());assert b['complete']
    entries=b['objects'];number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-sat-fd-runtime-trajectory-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        assert sha(COMPILER)==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    src=REPO/'tests/macro_complete01/science03_two_sided_trajectory20.f90';obj=worker/'probe.o'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    assert cr['returncode']==0,cr
    exe=worker/'trajectory.exe';response=worker/'link.rsp'
    arguments=[*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe]
    response.write_text('\n'.join(chr(34)+str(a).replace('\\','/')+chr(34) for a in arguments)+'\n')
    link=command([COMPILER,'@'+str(response)],worker)
    assert link['returncode']==0,link
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt');runs={};cases={}
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    for steps,source_policy in ((16,0),(16,2),(32,2)):
        key=f'{steps}-policy{source_policy}';folder=dest/key;folder.mkdir();checkpoint=folder/'checkpoint.bin';native=[]
        for mode in ('write','read'):
            out=folder/mode;out.mkdir()
            trial=command([exe,inp,mode,checkpoint,out,str(source_policy),str(steps)],out)
            native.append(trial);runs[key]=native
            (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs),indent=2)+'\n')
            assert trial['returncode']==0,trial
            for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        for step in range(2,steps+1):assert (folder/'write'/f'step{step:03d}.bin').read_bytes()==(folder/'read'/f'step{step:03d}.bin').read_bytes()
        assert (folder/'write/final.bin').read_bytes()==(folder/'read/final.bin').read_bytes()
        final=sha(folder/'write/final.bin')
        if source_policy==0:assert final=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        cases[key]=dict(steps=steps,source_policy=source_policy,folder=str(folder),runs=native,final_sha256=final)
    r=dict(build=b,source=str(src),source_sha256=sha(src),link_response=str(response),link_response_sha256=sha(response),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(inp),cases=cases,folder=str(dest),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    for key,c in cases.items():print(opt,key,'TWO_SIDED_OWN_TRAJECTORY_NATIVE_EXACT',c['final_sha256'],flush=True)

if __name__=='__main__':run(sys.argv[1])
