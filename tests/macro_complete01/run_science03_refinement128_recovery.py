"""Same original17owner: real caprefusal/half retry and own18cold19."""
import json,re,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-recovery';RAW.mkdir(exist_ok=True)
CACHE=ROOT/'refinement128-cache'
PRIOR=ROOT/'refinement128-private'
BASE_STEP=18
CAP=18212
ONLY_RETRY=False
def program(label):
    x=(REPO/f'tests/macro_complete01/science03_young14_box_{label}.f90').read_text()
    x=x.replace('dt=2d0**(-21)','dt=2d0**(-22)').replace('time==1d0+13*dt',f'time==1d0+{BASE_STEP-1}*dt')
    if label=='native':
        x=x.replace('accepted_day==1d0+14*dt',f'accepted_day==1d0+{BASE_STEP}*dt').replace("time==1d0+14*dt,'own14native time'",f"time==1d0+{BASE_STEP}*dt,'own{BASE_STEP}native time'")
    if label=='retry':x=x.replace('budget==17688',f'budget=={CAP}')
    return re.sub(r'j=(14|15)\b',lambda m:'j='+str(int(m[1])+BASE_STEP-14),x)
def run(opt):
    b=json.loads((CACHE/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    prior=json.loads((PRIOR/(opt+'-result.json')).read_text())
    dest=RAW/(opt+'-001');dest.mkdir();worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name);worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    r=dict(build=b,folder=str(dest),cap=CAP,programs={},runs={},full_macro_goal_achieved=False)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    executables={}
    for label in (('retry',) if ONLY_RETRY else ('retry','native')):
        src=worker/(label+'.f90');src.write_text(program(label));obj=worker/(label+'.o');exe=worker/(label+'.exe');rsp=worker/(label+'.rsp')
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        r['programs'][label]=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
            link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe));executables[label]=exe;persist()
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');initial=Path(prior['trial']['argv'][3])
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    cases=(('retry','reject-retry'),('retry','direct'),('retry','cold'),('native','write'),('native','read'))
    for label,mode in (cases[:3] if ONLY_RETRY else cases):
        key=label+'-'+mode;out=dest/key;out.mkdir()
        owner=dest/f'retry-reject-retry/refusal{BASE_STEP:03d}-owner.bin' if key=='retry-cold' else dest/'native-write/checkpoint.bin' if key=='native-read' else initial
        trial=command([executables[label],inp,mode,owner,out]+([str(CAP)] if label=='retry' else []),out)
        r['runs'][key]=trial;persist();assert trial['returncode']==0,trial
        for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        print(opt,key,'\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE'))),flush=True)
    assert (dest/f'retry-reject-retry/refusal{BASE_STEP:03d}-owner.bin').read_bytes()==initial.read_bytes()
    for mode in ('direct','cold'):assert (dest/f'retry-{mode}/result-owner.bin').read_bytes()==(dest/'retry-reject-retry/result-owner.bin').read_bytes()
    r.update(retry_owner_sha256=sha(dest/'retry-direct/result-owner.bin'))
    if not ONLY_RETRY:
        assert sha(dest/'native-write/checkpoint.bin')==prior['result_owner_sha256']
        for p in (dest/'native-read').glob('*.bin'):assert p.read_bytes()==(dest/'native-write'/p.name).read_bytes()
        r.update(own18_sha256=sha(dest/'native-write/checkpoint.bin'),own19_sha256=sha(dest/'native-read/result-owner.bin'))
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
